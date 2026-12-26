# Thiết Kế Database

Tài liệu này mô tả database runtime thực tế của ứng dụng theo code hiện tại trong `qltpchay/store.py`.

## 1. Mục tiêu thiết kế

- giữ runtime đơn giản, chạy bằng SQLite file local/server share
- tách rõ dữ liệu danh mục, giao dịch kho, state đồng bộ SPA và audit
- hỗ trợ tương thích ngược khi thêm cột mới mà không phá DB cũ

## 2. Công nghệ và file dữ liệu

- Engine: SQLite
- Runtime DB mặc định: `data/inventory.db`
- Bootstrap schema + migration: `qltpchay/store.py`, hàm `initialize_schema()`

## 3. Mô hình dữ liệu tổng quan

```text
products (danh mục sản phẩm)
  1 --- n transactions (giao dịch nhập/xuất kho)

customers
suppliers
  1 --- n carts / purchases (tham chiếu mềm theo id hoặc tên tại thời điểm lưu)

carts
  1 --- n cart_items

purchases
  1 --- n purchase_items

document_cancel_requests
  gói workflow `Yêu cầu hủy` cho order/purchase đã khóa

inventory_receipts
  1 --- n inventory_receipt_items
  gói receipt chuẩn hóa cho:
  - purchase receipt
  - inventory adjustment
  - customer return
  - supplier return

app_state
  giữ version + legacy cache cho customers / suppliers / carts / purchases

audit_logs
  lưu audit cho product price, direct adjustment, trạng thái cart/purchase,
  và chứng từ adjustment / return

workflow_locks
procurement_assignments
  giữ khóa kỳ gom nhập và rule một sản phẩm thiếu chỉ được gán vào một phiếu nhập batch mở
```

## 4. Bảng `products`

Nguồn: `CREATE TABLE IF NOT EXISTS products` trong `qltpchay/store.py`.

### Cột

- `id`: INTEGER PK AUTOINCREMENT
- `name`: TEXT, unique, không phân biệt hoa thường
- `category`: TEXT, loại thực phẩm
- `unit`: TEXT, đơn vị tính
- `price`: REAL, giá nhập mặc định
- `sale_price`: REAL, giá bán mặc định
- `low_stock_threshold`: REAL, ngưỡng cảnh báo sắp hết
- `shelf_life_days`: REAL nullable, hạn dùng chuẩn theo số ngày
- `storage_life_days`: REAL nullable, thời gian bảo quản ước tính theo số ngày
- `images`: TEXT nullable, JSON array các URL ảnh sản phẩm
- `details`: TEXT nullable, chuỗi HTML hướng dẫn/thông tin chi tiết sản phẩm
- `recipe`: TEXT nullable, chuỗi HTML hướng dẫn chế biến / công thức món ăn
- `note`: TEXT nullable, chuỗi ghi chú sản phẩm hiển thị khi đặt hàng
- `default_purchase_unit`: TEXT nullable, đơn vị nhập hàng mặc định (fallback về `unit`)
- `default_sale_unit`: TEXT nullable, đơn vị bán hàng mặc định (fallback về `unit`)
- `is_deleted`: INTEGER, soft delete flag
- `deleted_at`: TEXT, thời điểm xóa mềm
- `created_at`: TEXT, timestamp ISO
- `updated_at`: TEXT, timestamp ISO

### Vai trò nghiệp vụ

- là nguồn sự thật cho danh mục sản phẩm
- không lưu tồn kho tĩnh; tồn hiện tại được tính từ `transactions`
- hỗ trợ ngừng bán bằng `is_deleted = 1` thay vì xóa cứng
- `shelf_life_days` và `storage_life_days` là metadata fallback ở cấp sản phẩm khi lô chưa có HSD thật, không thay thế dữ liệu tồn theo lô

### Bổ sung Issue 133: snapshot đơn vị khi đồng bộ

- Không đổi schema. Luồng đọc `cart_items`/`purchase_items` phải SELECT đủ `input_quantity`, `input_unit`, `conversion_factor`; luồng ghi sync phiếu nhập cũng lưu đủ ba cột như giỏ xuất.
- API state dùng `inputQuantity`, `inputUnit`, `conversionFactor`; frontend giữ các trường này khi chuẩn hóa dòng và vẫn đọc được tên snake_case của dữ liệu cũ.
- `quantity` của dòng giỏ xuất và `inputQuantity` trả về tối đa 4 chữ số thập phân để khớp editor.
- API `POST /api/carts/item` không đổi schema: dùng `BEGIN IMMEDIATE`, đọc đúng đơn và kiểm tra phiên bản `carts.updated_at`, cập nhật `cart_items WHERE cart_id = ? AND id = ?`, rồi cập nhật timestamp của đúng đơn với độ chính xác microsecond. Audit và cache `app_state.carts` cùng transaction; không DELETE/INSERT lại toàn bộ các đơn. Cache có thể đọc toàn collection, nhưng các bản ghi nghiệp vụ của đơn khác không bị ghi lại.
- Server chỉ trả đơn đã cập nhật. Client tải lại state/version bằng GET sau khi lưu, không nâng version collection trên một bản sao dữ liệu chưa được refresh. Lượng cơ sở `quantity` được giữ độc lập với số hiển thị làm tròn khi đổi đơn vị.

## 4A. Bảng `product_unit_conversion`

Nguồn: `CREATE TABLE IF NOT EXISTS product_unit_conversion` trong `qltpchay/store.py`.

### Cột

- `id`: INTEGER PK AUTOINCREMENT
- `product_id`: INTEGER FK tới `products.id`
- `from_unit`: TEXT NOT NULL, tên đơn vị quy đổi (vd: thùng, hộp, lốc)
- `conversion_factor`: REAL NOT NULL, hệ số quy đổi ra đơn vị gốc (vd: 24)
- `price`: REAL NOT NULL DEFAULT 0, giá nhập riêng theo đơn vị này
- `sale_price`: REAL NOT NULL DEFAULT 0, giá bán riêng theo đơn vị này
- `is_active`: INTEGER NOT NULL DEFAULT 1, cờ trạng thái kích hoạt
- `created_at`: TEXT, timestamp ISO
- `updated_at`: TEXT, timestamp ISO

### Vai trò nghiệp vụ

- lưu cấu hình đơn vị phụ/quy đổi cho từng sản phẩm
- cung cấp giá nhập và giá bán tự động khi người dùng chọn đơn vị quy đổi lúc tạo đơn bán hoặc phiếu nhập hàng
- `cart_items`/`purchase_items` giữ `quantity` theo đơn vị cơ sở và `input_quantity` theo đơn vị được chọn. Thành tiền chứng từ dùng `input_quantity × unit_price/unit_cost`; giá vốn lô nhập được quy về cơ sở bằng `unit_cost / conversion_factor`.
- tồn kho thực tế luôn được quy đổi và quản lý theo đơn vị gốc (`base_unit`)

## 5. Bảng `transactions`

Nguồn: `CREATE TABLE IF NOT EXISTS transactions` trong `qltpchay/store.py`.

### Cột

- `id`: INTEGER PK AUTOINCREMENT
- `product_id`: INTEGER FK tới `products.id`
- `transaction_type`: TEXT, chỉ nhận `in` hoặc `out`
- `quantity`: REAL, > 0
- `note`: TEXT
- `created_at`: TEXT, timestamp ISO

### Index

- `idx_transactions_product_id` trên `product_id`
- `idx_transactions_created_at` trên `created_at DESC`

### Vai trò nghiệp vụ

- là ledger kho
- mọi thay đổi tồn kho đều phải quy đổi thành dòng `in` hoặc `out`
- mọi chi tiết lô và phân bổ FEFO bám theo transaction nhưng được lưu riêng ở bảng lô để không làm phình ledger chính
- Phase B vẫn tái sử dụng bảng này cho:
  - phiếu điều chỉnh tồn
  - phiếu trả hàng khách
  - phiếu trả NCC

## 5A. Bảng tồn theo lô

### `inventory_batches`

- lưu từng lô tồn của một sản phẩm
- cột chính:
  - `product_id`
  - `batch_code`
  - `expiry_date`
  - `received_at`
  - `source_receipt_code`, `source_receipt_type`, `source_transaction_id`
  - `unit_cost`
  - `initial_quantity`, `remaining_quantity`
  - `note`, `created_at`, `updated_at`

### `inventory_batch_allocations`

- lưu việc một transaction đã cộng/trừ vào lô nào
- cột chính:
  - `batch_id`
  - `transaction_id`
  - `product_id`
  - `quantity`
  - `direction`
  - `created_at`

### Vai trò nghiệp vụ

- `inventory_batches` là nguồn sự thật cho tồn theo lô
- lô có `expiry_date` sẽ được ưu tiên trong FEFO trước lô chưa có HSD
- nếu người dùng không nhập `batch_code`, hệ thống có thể tự sinh mã lô khi ghi nhận nhập kho
- `inventory_batch_allocations` giúp truy vết ngược từ một giao dịch sang đúng các lô đã bị cộng/trừ

## 6. Bảng `app_state`

Nguồn: `CREATE TABLE IF NOT EXISTS app_state` trong `qltpchay/store.py`.

### Cột

- `state_key`: TEXT PK
- `state_value`: TEXT, JSON string
- `updated_at`: TEXT, version timestamp

### Các key đang dùng

- `customers`
- `suppliers`
- `carts`
- `purchases`

### Vai trò nghiệp vụ

- sau chuẩn hóa DB, bảng này giữ:
  - `updated_at` làm version cho optimistic concurrency
  - `state_value` làm legacy cache tương thích ngược
- nguồn sự thật chính cho `customers/suppliers/carts/purchases` đã chuyển sang bảng quan hệ riêng

## 7. Các bảng quan hệ cho sync collections

### `customers`

- `id`, `name`, `phone`, `address`, `zalo_url`, `avatar_url`, `zalo_id`, `zalo_group_id`
- Unique index: `idx_customers_zalo_id` trên `zalo_id` khi `zalo_id` không rỗng và chưa bị xóa (`deleted_at IS NULL`)
- `created_at`, `updated_at`, `deleted_at`

### `suppliers`

- `id`, `name`, `phone`, `address`, `note`
- `created_at`, `updated_at`, `deleted_at`

### `carts`

- header đơn hàng nháp / đã chốt / đã xuất
- cột chính:
  - `id`, `customer_id`, `customer_name`
  - `created_mode`: `normal` hoặc `quick_export`
  - `status`, `payment_status`, `payment_method`, `payment_note`, `note`, `discount_amount`
  - `ship_address`
  - `created_at`, `updated_at`, `committed_at`, `completed_at`, `cancelled_at`, `paid_at`
  - `order_code`

### Vai trò nghiệp vụ bổ sung

- `discount_amount` là giảm giá khuyến mại ở cấp toàn đơn
- không đổi số lượng tồn kho hay line item, chỉ ảnh hưởng số tiền cần thu và báo cáo doanh thu net
- `note` là ghi chú cấp toàn phiếu xuất; phục vụ yêu cầu giao/chốt riêng của đơn và không tác động tới tồn kho hay trạng thái
- `ship_address` là snapshot địa chỉ giao ở cấp đơn; không phụ thuộc động vào hồ sơ khách hàng
- `committed_at` là mốc đơn được chốt để giữ hàng logic trước khi xuất thật
- `payment_status` vẫn chỉ là cờ đơn giản `unpaid/paid` cho mỗi đơn; phase này chưa tách bảng transaction thanh toán riêng
- `payment_method`, `payment_note`, `paid_at` lưu metadata thanh toán một lần để màn `payments` và detail đơn hàng dùng chung
- `created_mode` dùng để phân biệt đơn đi theo flow chuẩn hay được tạo từ card `Xử lý nhanh xuất hàng`; không tạo thêm trạng thái mới
- nếu đơn `completed/paid` bị nhập nhầm, app không sửa ngược trực tiếp mà tạo `document_cancel_request`; khi request được duyệt, backend sinh receipt bù trừ `inventory_adjustment` với `source_type = sale_cancellation`, chuyển đơn sang `cancelled` và loại trừ doanh thu/giá vốn của đơn khỏi báo cáo
- khả dụng để `commit` được suy ra từ `tồn hiện tại + số lượng của phiếu nhập ordered - phần đã giữ cho các đơn committed khác`; bước `ship` vẫn chỉ dựa trên tồn vật lý đã nhập kho
- `status` hiện dùng theo workflow:
  - `draft`: đơn nháp
  - `committed`: đã chốt, khóa khách hàng nhưng chưa trừ kho
  - `completed`: đã xuất hàng, đã trừ kho
  - `cancelled`: đơn đã hủy

### `cart_items`

- detail của `carts`
- cột chính:
  - `id`, `cart_id`
  - `product_id`, `product_name`
  - `quantity`, `unit_price`, `note`, `sort_order`
  - `input_quantity`: REAL, số lượng theo đơn vị người dùng nhập khi chọn mua
  - `input_unit`: TEXT, đơn vị tính người dùng chọn khi đặt hàng
  - `conversion_factor`: REAL, hệ số quy đổi ra đơn vị cơ bản
  - `discount_amount`: REAL NOT NULL DEFAULT 0, tiền khuyến mại / giảm giá riêng cho từng dòng sản phẩm

### `bulk_order_batches`

- log request batch cho màn `Tạo nhiều đơn`
- cột chính:
  - `id`
  - `request_id`: unique idempotency key để chống bấm lặp tạo trùng
  - `mode`: `draft` hoặc `commit_valid`
  - `actor`
  - `total_orders`, `success_count`, `failed_count`
  - `request_payload`, `response_payload`
  - `created_at`

### Vai trò nghiệp vụ bổ sung

- bảng này không tạo workflow trạng thái mới cho đơn; trạng thái chuẩn của từng cart vẫn giữ nguyên `draft -> committed -> completed`
- `response_payload` lưu kết quả theo từng khách để nếu request bị gửi lặp cùng `request_id`, backend trả lại đúng batch cũ thay vì tạo đơn trùng
- audit tổng quan của batch vẫn đi thêm vào `audit_logs` với `entity_type = bulk_order_batch`

### `bulk_order_requests`

- lưu request phê duyệt cho màn `Tạo nhiều đơn` khi user thường gửi batch cần quản lý duyệt trước
- cột chính:
  - `id`
  - `request_id`: unique idempotency key cho request approval
  - `request_code`: mã hiển thị ngắn cho UI/mobile
  - `mode`: `draft` hoặc `commit_valid`
  - `status`: `pending_approval`, `approved`, `rejected`, `processed`
  - `requested_by`, `approved_by`, `approved_at`
  - `rejected_by`, `rejected_at`, `reject_reason`
  - `processed_by`, `processed_at`
  - `total_orders`
  - `request_payload`, `process_response_payload`
  - `created_at`, `updated_at`

### Vai trò nghiệp vụ bổ sung cho request approval

- bảng này không thay thế trạng thái chuẩn của `carts`; trước khi request được `processed`, hệ thống chưa tạo cart chính thức mới
- duplicate check của màn `Xuất nhanh` phải so theo request đang `pending_approval` hoặc `approved` nhưng chưa `processed`, để tránh nhiều user tạo trùng cùng một đơn
- `process_response_payload` lưu kết quả batch thực tế sau khi request đã được xử lý, giúp UI hiển thị lại số đơn thành công/lỗi mà không phải chạy lại
- quyền `order_batch_manage` chỉ mở luồng duyệt/từ chối/xóa request `pending_approval`/xử lý request; không kéo theo quyền chỉnh tồn hay quyền admin khác

### `entity_change_logs`

- audit timeline nhẹ cho từng chứng từ hoặc request, hiện dùng trước cho `cart` và `bulk_order_request`
- cột chính:
  - `id`
  - `entity_type`, `entity_id`, `entity_code`
  - `action`, `actor`
  - `before_status`, `after_status`
  - `note`
  - `metadata_json`
  - `created_at`

### Vai trò nghiệp vụ bổ sung cho audit timeline

- endpoint history chỉ nạp khi user mở popup `Lịch sử`, nên không làm nặng list đơn hiện tại
- log phải đủ để truy ra các mốc chính như `tạo request`, `approve`, `reject`, `process`, `đổi trạng thái đơn`, `đổi trạng thái phiếu nhập`, `cập nhật thanh toán`, `sửa địa chỉ giao`, `sửa giảm giá`, `sửa dòng hàng`
- request hủy chứng từ dùng cùng bảng này với `entity_type = document_cancel_request`, giúp popup `Lịch sử` hiện được đầy đủ các mốc `tạo yêu cầu hủy`, `duyệt`, `từ chối`, `xử lý hủy`
- với chứng từ tạo bằng card `Xử lý nhanh`, note history phải ghi rõ `Tạo bằng Xử lý nhanh ...` và từng bước tự động như `draft -> committed -> completed` hoặc `draft -> ordered -> received -> paid`
- `metadata_json` giữ chỗ cho các domain khác tái dùng sau này mà không cần thay schema ngay

### `document_cancel_requests`

- lưu yêu cầu hủy cho chứng từ đã khóa
- cột chính:
  - `id`, `request_id`, `request_code`
  - `document_type`: `order` hoặc `purchase`
  - `document_id`, `document_code`
  - `status`: `pending_approval | processed | rejected`
  - `cancel_reason`
  - `requested_by`, `approved_by`, `approved_at`
  - `rejected_by`, `rejected_at`, `reject_reason`
  - `processed_by`, `processed_at`
  - `created_at`, `updated_at`

### Vai trò nghiệp vụ bổ sung cho request hủy

- bảng này không mở thêm trạng thái chứng từ mới; nó chỉ giữ workflow approval bên ngoài `carts/purchases`
- tạo request bắt buộc có lý do và chỉ thành công khi chứng từ nguồn đang ở trạng thái cho phép hủy gián tiếp
- approval hợp lệ sẽ chạy hủy thật ngay trong backend, không để request `approved` treo riêng
- route create request có thể gửi mail thông báo phê duyệt, nhưng nếu mail lỗi thì request vẫn phải được lưu để không mất dấu audit

### `purchases`

- header phiếu nhập
- cột chính:
- `id`, `supplier_id`, `supplier_name`
- `created_mode`: `normal` hoặc `quick_import`
- `note`, `source_type`, `source_code`, `source_name`, `status`, `payment_method`, `payment_note`, `discount_amount`
- `created_at`, `updated_at`, `ordered_at`, `received_at`, `cancelled_at`, `paid_at`
- `receipt_code`

### Vai trò nghiệp vụ bổ sung

- `discount_amount` là giảm giá khuyến mại ở cấp toàn phiếu nhập
- không đổi tồn kho đã nhận hay từng dòng nhập, chỉ ảnh hưởng số tiền thực trả NCC và báo cáo chi nhập net
- `status = paid` vẫn là cờ thanh toán đơn giản ở cấp phiếu; chưa có bảng lịch sử nhiều lần trả tiền
- `payment_method`, `payment_note`, `paid_at` lưu metadata thanh toán một lần để màn `payments` và detail phiếu nhập dùng chung
- `created_mode` dùng để phân biệt phiếu đi theo flow chuẩn hay được tạo từ card `Xử lý nhanh nhập hàng`; không tạo thêm trạng thái mới
- nếu phiếu `received/paid` bị nhập nhầm, app tạo `document_cancel_request`; khi request được duyệt, backend sinh receipt bù trừ `inventory_adjustment` với `source_type = purchase_cancellation`, trừ lại đúng lô gốc nếu còn đủ hàng và loại chi phí mua của phiếu ra khỏi báo cáo
- `ordered_at` giữ mốc phiếu chuyển sang `ordered` lần đầu để các rule batch mode vẫn nhận diện đúng phiếu đã đặt từ trước, kể cả khi owner/admin sửa phiếu sau đó làm `updated_at` thay đổi
- với DB cũ chưa có `ordered_at`, migration sẽ ưu tiên backfill từ audit status-change; nếu vẫn không có dấu vết đặt hàng thì chỉ fallback về `created_at` cho các phiếu còn dấu hiệu đã đi vào nhánh `ordered/received/paid`
- phiếu `draft -> cancelled` chưa từng qua `ordered` không được tự sinh `ordered_at` chỉ vì đang ở trạng thái `cancelled`
- khi load sync state, backend phải suy ra thêm cờ repair cho phiếu nhập legacy lỗi dữ liệu, tối thiểu gồm:
  - phiếu `paid` nhưng không tìm được receipt nhập kho hợp lệ
  - phiếu `draft/ordered` còn marker `received_at` / `paid_at` / `receipt_code` không khớp workflow mở
  - phiếu `ordered` nhưng thiếu `supplier_name` hoặc không còn item hợp lệ
- cờ repair này chỉ dùng để mở đường sửa/xóa/hủy dữ liệu cũ đang lệch, không đổi workflow chuẩn của phiếu nhập mới
- ngoài cờ repair, backend còn có `legacy audit` để quét:
  - `carts.completed + payment_status=paid` nhưng thiếu `paid_at`
  - `purchases.received/paid` nhưng thiếu `received_at` hoặc `paid_at` ở raw DB
  - `purchases.source_type='cart'` nhưng thiếu `source_code`
- `legacy audit` phải tách rõ:
  - `safe fixes`: chỉ backfill timestamp chắc chắn
  - `manual review`: cần admin đối chiếu rồi gắn `receipt_code` hoặc `cart_id`

### `purchase_items`

- detail của `purchases`
- cột chính:
  - `id`, `purchase_id`
  - `product_id`, `product_name`
  - `source_kind`: `shortage` hoặc `extra`
  - `source_note`: ghi chú nhẹ cho dòng `extra`, mặc định có thể là `Ngoài nhu cầu đơn`
  - `quantity`, `unit_cost`
  - `input_quantity`: REAL, số lượng theo đơn vị người dùng nhập khi lập phiếu nhập
  - `input_unit`: TEXT, đơn vị tính người dùng chọn khi nhập hàng
  - `conversion_factor`: REAL, hệ số quy đổi ra đơn vị cơ bản
  - `discount_amount`: REAL NOT NULL DEFAULT 0, tiền khuyến mại / giảm giá riêng cho từng dòng sản phẩm
  - `batch_code`
  - `expiry_input_mode`: `direct`, `manufacture`, hoặc `received_fallback`
  - `manufacture_date`
  - `expiry_date`: HSD hiệu lực đã resolve để dùng cho FEFO/lô
  - `sort_order`

## 8. Bảng receipt chuẩn hóa

### `inventory_receipts`

- header receipt chuẩn hóa cho nhiều loại chứng từ
- `receipt_type` hiện hỗ trợ:
  - `purchase`
  - `inventory_adjustment`
  - `customer_return`
  - `supplier_return`
- cột chính:
  - `receipt_code`
  - `source_type`, `source_code`
  - `customer_id`, `customer_name`
  - `supplier_id`, `supplier_name`
  - `actor`, `reason`, `note`, `discount_amount`
  - `created_at`

### Vai trò nghiệp vụ bổ sung cho receipt chuẩn hóa

- `inventory_adjustment` được tái dùng cho cả chỉnh tồn trực tiếp lẫn bút toán đảo khi duyệt hủy chứng từ
- với hủy đơn đã xuất, `source_type = sale_cancellation` và `source_code = order_code`
- với hủy phiếu nhập đã nhận, `source_type = purchase_cancellation` và `source_code = receipt_code` của phiếu nguồn
- với Master Admin sửa đơn đã xuất, `source_type = admin_edit_reversal` và `source_code = order_code`; với phiếu nhập đã nhận, `source_type = admin_edit_purchase` và `source_code = receipt_code` nguồn
- các điều chỉnh do Admin Edit vẫn ghi trong `transactions`, `inventory_batch_allocations` và `inventory_receipts`; liên kết chứng từ trên lịch sử biến động trỏ về đơn/phiếu nguồn. Thêm dòng nhập tạo lô và receipt line gắn với phiếu gốc để việc hủy phiếu sau này còn đối soát được

### `inventory_receipt_items`

- detail line của receipt
- cột chính:
  - `receipt_id`
  - `product_id`, `product_name`, `unit`
  - `transaction_type`
  - `quantity`
  - `input_quantity`: REAL, số lượng theo đơn vị người dùng nhập
  - `input_unit`: TEXT, đơn vị tính người dùng chọn
  - `conversion_factor`: REAL, hệ số quy đổi ra đơn vị cơ bản
  - `unit_amount`, `line_total`
  - `stock_after`
  - `transaction_id`, `purchase_item_id`
  - `batch_id`, `batch_code`, `expiry_date`

## 9. Bảng `audit_logs`

Nguồn: `CREATE TABLE IF NOT EXISTS audit_logs` trong `qltpchay/store.py`.

### Cột

- `id`: INTEGER PK AUTOINCREMENT
- `entity_type`: TEXT
- `entity_id`: TEXT
- `entity_name`: TEXT
- `action`: TEXT
- `actor`: TEXT
- `message`: TEXT
- `created_at`: TEXT, timestamp ISO

### Index

- `idx_audit_logs_entity` trên `(entity_type, created_at DESC)`

### Vai trò nghiệp vụ

- audit thay đổi giá nhập/giá bán mặc định
- audit create/update/delete/restore sản phẩm với actor thực hiện; riêng update sản phẩm ghi rõ field cũ/mới thay vì chỉ ghi tên
- audit direct adjustment bởi `Master Admin` hoặc user có quyền `inventory_adjust_manage`
- audit chuyển trạng thái cart và purchase
- audit tạo chứng từ điều chỉnh/trả hàng và giữ đúng actor khi tạo/import từ các luồng quản trị

## 10. Bảng workflow lock và procurement assignment

### `workflow_locks`

- dùng để khóa các flow không được xử lý song song
- cột chính:
  - `lock_key`: khóa nghiệp vụ, hiện dùng `procurement_batch`
  - `owner_username`
  - `owner_role`
  - `metadata`: JSON mở rộng
  - `created_at`, `updated_at`, `expires_at`, `released_at`

### `procurement_assignments`

- gán một sản phẩm đang thiếu vào một phiếu nhập batch mở
- cột chính:
  - `product_id`
  - `purchase_id`
  - `mode`: hiện dùng `batch`
  - `source_scope_type`, `source_scope_code`
  - `created_by`
  - `created_at`, `released_at`

### Ràng buộc

- unique partial index trên `(product_id, mode)` khi `released_at IS NULL`, nên một sản phẩm thiếu chỉ có một assignment active trong batch mode
- khi tạo purchase từ planner, backend gom các dòng cùng NCC vào cùng purchase `draft`, tạo assignment trong cùng transaction và reuse purchase batch `draft` đang mở của NCC đó nếu có
- assignment active sẽ được release khi phiếu batch chuyển `received`, bị `cancelled`, bị xóa, hoặc dòng sản phẩm bị gỡ khỏi phiếu batch
- assignment chỉ đại diện cho logistics gom nhập; tồn kho thật vẫn chỉ tăng khi purchase đi qua bước `Nhập kho`

## 11. Cách tính tồn kho

App không có cột `current_stock` trong bảng `products`.

Tồn kho hiện tại được suy ra:

- cộng toàn bộ `transactions.transaction_type = 'in'`
- trừ toàn bộ `transactions.transaction_type = 'out'`

Hệ quả thiết kế:

- tránh lệch tồn do cập nhật kép
- giúp truy vết theo lịch sử giao dịch
- buộc workflow điều chỉnh phải đi qua chứng từ hoặc transaction hợp lệ
- tồn theo lô được suy ra song song qua `inventory_batches.remaining_quantity`; nếu lệch thì phải sửa bằng chứng từ mới thay vì sửa tay số dư lô

### Service tra cứu lịch sử biến động sản phẩm

- endpoint: `GET /api/product-movements`
- nguồn dữ liệu chính:
  - `transactions`
  - `inventory_receipt_items`
  - `inventory_receipts`
  - sync collections `carts` và `purchases` để bổ sung metadata chứng từ
- chỉ lấy các dòng đã thực sự ghi vào `transactions`, nên mặc định không tính phiếu `draft`, `cancelled` hoặc trạng thái chưa cộng/trừ tồn
- sort chi tiết theo `date ASC, created_at ASC, id ASC` để `running balance` ổn định
- công thức summary:
  - `opening_stock = tổng ledger trước from_date`
  - `total_in = tổng quantity của transaction_type = 'in' trong kỳ`
  - `total_out = tổng quantity của transaction_type = 'out' trong kỳ`
  - `calculated_ending_stock = opening_stock + total_in - total_out`
- nếu `to_date` là hôm nay, backend trả thêm `current_stock`, `difference`, `is_match`, `status_message` để UI báo `OK/Cảnh báo`
- nếu `to_date` là ngày quá khứ, backend chỉ trả tồn cuối kỳ tính toán của mốc đó và bỏ so sánh với tồn hiện tại

## 12. Chiến lược migration

Schema được migrate inline trong `initialize_schema()` bằng:

- `CREATE TABLE IF NOT EXISTS`
- `PRAGMA table_info(...)`
- `ALTER TABLE ... ADD COLUMN ...`
- backfill mềm cho dữ liệu cũ

### Migration đã thấy trong code

- thêm `price` vào `products`
- thêm `sale_price` vào `products` rồi backfill từ `price`
- thêm `is_deleted`
- thêm `deleted_at`
- thêm `shelf_life_days` và `storage_life_days` vào `products`
- thêm `images` và `details` vào `products`
- thêm `actor` vào `audit_logs`
- thêm bảng quan hệ cho `customers/suppliers/carts/purchases`
- thêm `discount_amount` vào `carts`, `purchases`, `inventory_receipts`
- thêm `payment_method`, `payment_note` vào `carts` và `purchases`
- backfill tự động từ `app_state`
- thêm bảng `inventory_receipts` và `inventory_receipt_items`
- backfill receipt lịch sử từ `transactions.note` khi nhận diện được mã `PN/DC/THK/TNCC`
- thêm `batch_code`, `expiry_date` vào `purchase_items`
- thêm `source_kind`, `source_note` vào `purchase_items` để phân biệt dòng shortage với dòng extra của planner batch
- thêm `batch_id`, `batch_code`, `expiry_date` vào `inventory_receipt_items`
- thêm bảng `inventory_batches` và `inventory_batch_allocations`
- backfill mềm lô từ transaction/receipt cũ khi schema mới được khởi tạo trên DB đang dùng
- thêm bảng `workflow_locks` và `procurement_assignments` cho Batch procurement mode
- thêm bảng `document_cancel_requests` cho approval hủy chứng từ đã khóa
- thêm `cancelled_at` vào `purchases`

## 13. Ràng buộc nghiệp vụ chính gắn với DB

- `products.price` là giá nhập mặc định
- `products.sale_price` là giá bán mặc định
- chỉ `Master Admin` hoặc user có permission `inventory_adjust_manage` mới được chỉnh tồn trực tiếp qua `POST /api/transactions`
- direct adjustment bắt buộc có `adjustment_reason`
- đơn đã `completed` và phiếu nhập đã `received/paid` không được sửa ngược trực tiếp
- phiếu nhập sinh ra từ đơn thiếu hàng lưu liên kết nguồn riêng ở `source_type/source_code/source_name`; `note` vẫn dành cho ghi chú user nhập tay
- `discount_amount` của `carts/purchases` phải nhỏ hơn hoặc bằng tạm tính của chính phiếu
- đơn `completed` chưa thanh toán vẫn được sửa `discount_amount`; sau khi `payment_status = paid` thì khóa hẳn
- phiếu nhập `received` chưa thanh toán vẫn được sửa `discount_amount` và metadata HSD/NSX của từng dòng; sau khi `status = paid` thì khóa hẳn
- nếu dòng nhập không có HSD trực tiếp thì backend có thể resolve `expiry_date` tự động từ `received_at + storage_life_days`; nếu user chọn mode `manufacture` thì resolve từ `manufacture_date + storage_life_days`
- `app_state.updated_at` được dùng để chặn ghi đè stale save (chỉ áp dụng khi tùy chọn cấu hình `EnableMultiuserConflictCheck` được bật)
- sort ưu tiên tồn kho dùng metric suy diễn từ ledger bán hàng thật, không persist score vào DB
- sort hạn còn lại ưu tiên theo HSD thật sớm nhất trong các lô còn hàng; chỉ khi chưa có HSD lô mới fallback về metadata sản phẩm và lần nhập gần nhất
- Batch procurement mode được suy ra từ `workflow_locks.lock_key = procurement_batch` còn hiệu lực
- `procurement_assignments` chặn tạo trùng nhiều phiếu nhập mở cho cùng một sản phẩm thiếu trong batch mode
- phiếu nhập batch có `source_type = procurement_batch`; nhiều assignment có thể cùng trỏ tới một purchase nếu cùng NCC
- các dòng `purchase_items.source_kind = 'extra'` là dòng được thêm tay ngoài nhu cầu đơn, không tạo `procurement_assignment`
- nếu `source_kind = 'extra'` trùng sản phẩm đã có assignment batch active hoặc đã nằm trong purchase batch draft, backend chỉ cho merge vào đúng phiếu/NCC tương ứng thay vì tách phiếu batch mới
- khi Batch procurement mode còn hiệu lực, chỉ lock owner hoặc `Master Admin` mới được mutate cấu trúc `purchases` ở trạng thái `draft/ordered`; user khác chỉ được phép đổi `ordered -> received` nếu phiếu không phải batch và timestamp `ordered` của phiếu cũ nhỏ hơn `workflow_locks.acquired_at` của lock đang active, sau đó mới đi tiếp `received -> paid`

## 14. Config liên quan

`system_config.json` có nhóm `procurement`:

- `batch_planner_enabled`: bật màn xử lý nhập thiếu batch
- `batch_lock_timeout_minutes`: thời gian khóa batch trước khi hết hạn
- `allow_daily_quick_shortage_flow`: giữ flow nhanh theo đơn khi không ở batch mode
- `required_login_for_batch_mode`: bắt buộc login để xác định người giữ khóa
- `planner_manager_usernames`: danh sách user thường được phép xử lý batch ngoài permission trực tiếp

User thường có thể có permission `procurement_batch_manage`; quyền này chỉ cho xử lý kỳ gom nhập, không cho chỉnh tồn trực tiếp.
User thường có thể có permission `inventory_adjust_manage`; quyền này chỉ cho chỉnh tồn trực tiếp / tạo `Phiếu DC`, không mở quyền quản trị khác như backup/restore hay sửa giá nhập.

## 15. Điểm mạnh và giới hạn hiện tại

### Điểm mạnh

- schema nhỏ, dễ backup/restore
- tương thích ngược tốt cho cửa hàng nhỏ
- audit và workflow lock đã bám vào data model hiện tại
- state chính đã có bảng quan hệ nên dễ query/report hơn trước
- receipt đã có header/detail riêng để mở rộng báo cáo điều chỉnh/trả hàng
- tồn theo lô và phân bổ FEFO đã có bảng riêng nên có thể truy vết ngược từng chứng từ kho
- workflow lock giúp giới hạn batch gom nhập cho một người xử lý, phù hợp cửa hàng ít user

### Giới hạn

- app vẫn giữ `app_state` làm legacy cache để tương thích ngược
- mọi thao tác `legacy audit` có mutate DB phải refresh lại `app_state` canonical của collection liên quan sau khi ghi bảng chuẩn
- `supplier_id` và `customer_id` trong một số receipt cũ có thể chưa backfill đầy đủ nếu dữ liệu lịch sử chỉ có tên
- reporting sâu cho receipt lịch sử cũ phụ thuộc chất lượng `transactions.note`
- lô chưa có HSD vẫn quản lý được nhưng không thể tham gia FEFO theo ngày hết hạn thật
- planner batch hiện ưu tiên theo shortage rows và chỉ cho thêm extra rows khi đang có lock batch; việc chuyển assignment giữa NCC/phiếu khác vẫn chưa mở tự do

## 16. Định hướng nếu mở rộng sau này

- giữ `transactions` làm ledger trung tâm
- cân nhắc tách bảng quan hệ cho `carts`, `purchases`, `customers`, `suppliers`
- cân nhắc tách bảng receipt riêng cho adjustment/return nếu cần lọc báo cáo và đối soát sâu hơn

## 17. Bổ sung Schema v4.3.0 – v4.5.0 (Issues #187 – #189)

- **`carts.paid_amount`** (`REAL NOT NULL DEFAULT 0`): lưu số tiền khách đã thanh toán tích lũy cho đơn xuất; hỗ trợ `payment_status = 'partial'` khi `0 < paid_amount < total`.
- **`purchases.paid_amount`** (`REAL NOT NULL DEFAULT 0`): lưu số tiền đã trả NCC cho phiếu nhập; giữ `status = 'received'` đến khi thanh toán đủ thì chuyển `paid`.
- **Bảng `operating_expenses`**:
  - `id` (`TEXT PRIMARY KEY`), `category` (`ship` | `packaging` | `other`), `amount` (`REAL`), `expense_date` (`TEXT YYYY-MM-DD`), `note` (`TEXT`), `related_order_code` (`TEXT`), `actor` (`TEXT`), `created_at` (`TEXT`).
  - Index `idx_operating_expenses_date` trên `(expense_date DESC, created_at DESC)`.
- **Cập nhật `inventory_receipts.source_type` cho điều chỉnh tồn**:
  - Giữ nguyên `receipt_type = 'inventory_adjustment'` (tương thích CHECK constraint cũ), phân loại chi tiết qua `source_type` (`inventory_adjustment` prefix `DC-`, `internal_use` prefix `ND-`, `spoilage` prefix `HH-`) và hỗ trợ truyền `document_date`.

