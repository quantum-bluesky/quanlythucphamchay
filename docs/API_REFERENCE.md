# Tài liệu tham chiếu API

Tài liệu này gom các API hiện có trong backend để tra cứu nhanh khi làm việc với app, frontend hoặc integration test. Nguồn thực tế được đối chiếu từ `qltpchay/http_handler.py`, `static/app.js`, `static/public_products.js` và các tài liệu nghiệp vụ liên quan.

## Quy ước chung

- Base path: app có thể chạy ở subpath, nên mọi endpoint đều nên hiểu theo đường dẫn hiện hành, ví dụ `/qltp/api/...`.
- Kiểu trả về: đa số endpoint trả JSON; một số endpoint admin trả file tải xuống.
- Xác thực:
  - Khi `EnableLogin=false`, phần lớn API cho app chính không yêu cầu session.
  - Khi `EnableLogin=true`, các route dưới `/api/*` cần session hợp lệ, trừ các route public và route đăng nhập.
  - Các route dưới `/api/admin/*` luôn yêu cầu quyền admin hoặc Master Admin tương ứng.

## Public

| Method | Endpoint | Mục đích | Query / Body | Ghi chú |
|---|---|---|---|---|
| `GET` | `/api/public/products` | Lấy danh sách sản phẩm public | - | Chỉ lấy `is_public=1` và chưa xóa; `is_low_stock` dùng cùng ngưỡng tồn với màn Sản phẩm; trả thêm `default_sale_unit` để hiển thị đơn vị đặt hàng. |
| `GET` | `/api/public/orders` | Tra cứu đơn hàng public | Query: `phone` hoặc `zalo_id` | Phải có ít nhất một giá trị. |
| `POST` | `/api/public/orders` | Tạo đơn hàng public | Body: `customer_name`, `customer_phone`, `customer_address`, `zalo_id`, `avatar_url`, `note`, `items`, `force_new_order` | Backend tính `items[].quantity`, `input_unit`, `conversion_factor` và giá theo đơn vị bán mặc định; tồn kho được quy về đơn vị cơ sở. Từ chối nếu config yêu cầu Zalo login mà thiếu `zalo_id`. |
| `GET` | `/api/public/zalo-login` | Khởi tạo luồng đăng nhập Zalo | - | Redirect đến Zalo OAuth hoặc mock callback khi test. |
| `GET` | `/api/public/zalo-callback` | Nhận callback từ Zalo OAuth | Query: `code` | - |

`PUT /api/products/{id}` nhận `is_public` dạng boolean; gửi `false` để lưu trạng thái ẩn và loại sản phẩm khỏi `GET /api/public/products`.

## Session

| Method | Endpoint | Mục đích | Query / Body | Ghi chú |
|---|---|---|---|---|
| `GET` | `/api/session/status` | Lấy trạng thái session hiện tại | - | Trả info phiên, quyền, app info, config liên quan. |
| `POST` | `/api/session/login` | Đăng nhập user thường | Body: `username` + `password`, hoặc `account_type`/`accountType` + `password` | - |
| `POST` | `/api/session/logout` | Đăng xuất session hiện tại | - | - |
| `POST` | `/api/admin/login` | Đăng nhập Master Admin | Body: `username`, `password` | - |
| `POST` | `/api/admin/logout` | Đăng xuất Master Admin | - | - |

## State / Runtime / Dashboard

| Method | Endpoint | Mục đích | Query / Body | Ghi chú |
|---|---|---|---|---|
| `GET` | `/api/state` | Lấy snapshot đồng bộ cho toàn app | Query: `transaction_limit` | Mặc định `16`. |
| `PUT` | `/api/state` | Lưu sync state | Body: payload đồng bộ từ client | Trả `409` khi có xung đột `updated_at`. |
| `GET` | `/api/runtime-version` | Lấy version runtime/app/pagination/debug | - | Dùng để client kiểm tra cập nhật. |
| `GET` | `/api/reports/monthly` | Báo cáo tháng | Query: `months`, `start_date`, `end_date`, `focus_month` | - |
| `GET` | `/api/procurement/status` | Lấy trạng thái kỳ gom nhập hiện tại | - | - |
| `GET` | `/api/procurement/planner` | Lấy dữ liệu planner cho Xử lý nhập thiếu | Query: `scope`, `scope_code` hoặc alias `cart_id` / `product_id` | `scope` mặc định `all`. |

## Sản phẩm

| Method | Endpoint | Mục đích | Query / Body | Ghi chú |
|---|---|---|---|---|
| `GET` | `/api/products` | Lấy danh sách sản phẩm và summary | - | - |
| `POST` | `/api/products` | Tạo sản phẩm mới | Body: `name`, `category`, `unit`, `price`, `sale_price`, `low_stock_threshold`, `shelf_life_days`, `storage_life_days`, `images`, `details`, `recipe`, `note`, `unit_conversions`, `default_purchase_unit`, `default_sale_unit` | - |
| `PUT` | `/api/products/{id}` | Cập nhật sản phẩm | Body: như trên | - |
| `DELETE` | `/api/products/{id}` | Chuyển sản phẩm sang danh mục đã xóa | - | - |
| `DELETE` | `/api/admin/products/{id}/hard` | Xóa cứng sản phẩm | - | Admin only. |
| `POST` | `/api/products/{id}/restore` | Khôi phục sản phẩm đã xóa | - | - |
| `GET` | `/api/products/deleted` | Lấy danh sách sản phẩm đã xóa | - | - |
| `GET` | `/api/products/history` | Lịch sử chỉnh sửa sản phẩm | Query: `limit`, `actor`, `start_date`, `end_date` | - |
| `POST` | `/api/products/{id}/price` | Cập nhật giá nhập mặc định | Body: `price` | - |
| `POST` | `/api/products/{id}/sale-price` | Cập nhật giá bán mặc định | Body: `sale_price` | - |
| `POST` | `/api/products/images/upload` | Upload ảnh sản phẩm | Query: `filename`; Body: binary file | - |
| `GET` | `/api/product-movements` | Xem lịch sử biến động theo sản phẩm | Query: `product_id`, `from_date`, `to_date`, `movement_type`, `keyword` | `product_id` bắt buộc. |

## Tồn kho / Điều chỉnh / Lịch sử

| Method | Endpoint | Mục đích | Query / Body | Ghi chú |
|---|---|---|---|---|
| `GET` | `/api/transactions` | Lấy lịch sử giao dịch tồn kho | Query: `limit` | - |
| `POST` | `/api/transactions` | Tạo giao dịch tồn kho trực tiếp | Body: `product_id`, `transaction_type`, `quantity`, `note`, `adjustment_reason`, `batch_code`, `expiry_date` | Cần `Master Admin` hoặc `inventory_adjust_manage`. |
| `POST` | `/api/adjustments/inventory` | Tạo phiếu điều chỉnh tồn | Body: `items`, `reason`, `note` | - |
| `POST` | `/api/returns/customers` | Tạo phiếu trả hàng khách | Body: `customer_name`, `items`, `note`, `source_type`, `source_code` | - |
| `POST` | `/api/returns/suppliers` | Tạo phiếu trả nhà cung cấp | Body: `supplier_name`, `items`, `note`, `source_type`, `source_code` | - |
| `GET` | `/api/receipts/history` | Audit lịch sử các phiếu Phase B | Query: `limit`, `receipt_type`, `start_date`, `end_date` | - |

## Đơn hàng / Xuất hàng

| Method | Endpoint | Mục đích | Query / Body | Ghi chú |
|---|---|---|---|---|
| `POST` | `/api/orders/checkout` | Chốt giỏ hàng và xuất kho | Body: `customer_name`, `items`, `note`, `discount_amount` | - |
| `POST` | `/api/orders/quick-create` | Tạo nhanh đơn xuất hoặc cập nhật đơn hiện có | Body: `target_cart_id`, `customer_id`, `customer_name`, `document_date`, `note`, `items`, `discount_amount`, `final_status`, `mark_paid`, `payment_method`, `payment_note` | - |
| `POST` | `/api/orders/commit` | Chốt một đơn nháp | Body: `cart_id` | - |
| `POST` | `/api/orders/ship` | Chuyển đơn sang trạng thái đã xuất hàng | Body theo handler | - |
| `POST` | `/api/orders/{id}/cancel-request` | Tạo yêu cầu hủy đơn | Body: `reason` | - |
| `GET` | `/api/orders/{id}/history` | Xem history của đơn | Query: `limit` | - |
| `POST` | `/api/orders/bulk-create` | Lưu/chốt nhiều đơn cùng lúc | Body: `mode`, `request_id`, `orders`, `allow_duplicates` | Có thể sinh request chờ duyệt nếu login bật nhưng user không đủ quyền. |
| `GET` | `/api/orders/bulk-requests/{id}/history` | Xem lịch sử request xuất nhanh | Query: `limit` | - |
| `POST` | `/api/orders/bulk-requests/{id}/approve` | Duyệt request xuất nhanh | - | Permission `order_batch_manage`. |
| `POST` | `/api/orders/bulk-requests/{id}/reject` | Từ chối request xuất nhanh | Body: `reason` | Permission `order_batch_manage`. |
| `POST` | `/api/orders/bulk-requests/{id}/delete` | Xóa request chờ duyệt | - | Owner hoặc user quản lý. |
| `POST` | `/api/orders/bulk-requests/{id}/process` | Xử lý request đã duyệt | - | Owner hoặc user quản lý. |
| `POST` | `/api/carts/item` | Lưu một dòng đơn xuất nháp/đã chốt | Body bắt buộc: `cart_id`, `item_id`, `expected_updated_at` (phiên bản của đơn), `quantity` (cơ sở), `input_quantity`, `input_unit`, `conversion_factor`, `unit_price` | Trả `cart`; 400 nếu sai dữ liệu/khóa/khác đơn, 409 nếu xung đột; cần session khi bật đăng nhập. Không nhận collection `carts`/`purchases`. |
| `POST` | `/api/carts/payment` | Cập nhật thanh toán cho đơn xuất | Body: `cart_id`, `payment_status`, `paid_at`, `payment_method`, `payment_note` | - |

## Nhập hàng / Mua hàng

| Method | Endpoint | Mục đích | Query / Body | Ghi chú |
|---|---|---|---|---|
| `POST` | `/api/purchases/quick-create` | Tạo nhanh phiếu nhập hoặc cập nhật phiếu hiện có | Body: `supplier_id`, `supplier_name`, `document_date`, `note`, `items`, `discount_amount`, `final_status`, `mark_paid`, `payment_method`, `payment_note`, `target_purchase_id` | - |
| `POST` | `/api/purchases/receive` | Nhập kho phiếu mua hàng | Body theo handler | - |
| `POST` | `/api/purchases/mark-paid` | Đánh dấu đã thanh toán cho phiếu nhập | Body: `purchase_id`, `discount_amount`, `paid_at`, `payment_method`, `payment_note` | - |
| `POST` | `/api/purchases/payment` | Cập nhật thông tin thanh toán phiếu nhập | Body theo handler | - |
| `POST` | `/api/purchases/received-item-expiry` | Cập nhật hạn dùng của một dòng nhập đã nhận | Body: `purchase_id`, `purchase_item_id`, `expiry_input_mode`, `manufacture_date`, `expiry_date`, `expected_updated_at` | - |
| `POST` | `/api/purchases/repair` | Sửa dữ liệu legacy của phiếu nhập | Body: `purchase_id`, `action` | - |
| `POST` | `/api/purchases/{id}/cancel-request` | Tạo yêu cầu hủy phiếu nhập | Body: `reason` | - |
| `GET` | `/api/purchases/{id}/history` | Xem history của phiếu nhập | Query: `limit` | - |

## Thanh toán

| Method | Endpoint | Mục đích | Query / Body | Ghi chú |
|---|---|---|---|---|
| `POST` | `/api/purchases/payment` | Cập nhật thanh toán cho phiếu nhập | Body theo handler | Trùng luồng với nhóm Nhập hàng. |
| `POST` | `/api/carts/payment` | Cập nhật thanh toán cho đơn xuất | Body theo handler | Trùng luồng với nhóm Đơn hàng. |

## Admin

| Method | Endpoint | Mục đích | Query / Body | Ghi chú |
|---|---|---|---|---|
| `GET` | `/api/admin/status` | Lấy lại session status cho khu admin | - | - |
| `GET` | `/api/admin/zalo-groups` | Lấy danh sách nhóm Zalo | - | - |
| `POST` | `/api/admin/zalo-groups` | Tạo hoặc cập nhật nhóm Zalo | Body: `id`, `name`, `zalo_url` | - |
| `DELETE` | `/api/admin/zalo-groups/{id}` | Xóa nhóm Zalo | - | - |
| `GET` | `/api/admin/public-web-config` | Lấy cấu hình public web và Zalo login | - | - |
| `POST` | `/api/admin/public-web-config` | Cập nhật cấu hình public web và Zalo login | Body theo handler | - |
| `GET` | `/api/admin/legacy-audit` | Quét legacy audit | - | - |
| `POST` | `/api/admin/legacy-audit/apply-safe-fixes` | Áp dụng các sửa an toàn cho dữ liệu legacy | - | - |
| `POST` | `/api/admin/legacy-audit/link-purchase-receipt` | Gắn `receipt_code` cho phiếu nhập | Body: `purchase_id`, `receipt_code` | - |
| `POST` | `/api/admin/legacy-audit/link-purchase-source` | Gắn đơn nguồn cho phiếu nhập | Body: `purchase_id`, `cart_id` | - |
| `GET` | `/api/admin/backup` | Tải file backup database | - | Trả file tải xuống. |
| `POST` | `/api/admin/restore` | Restore database từ nội dung base64 | Body: `content_base64` | - |
| `GET` | `/api/admin/export/{products|customers|suppliers}` | Export master data | Query: `format=json|csv` | Trả file tải xuống. |
| `POST` | `/api/admin/import/{products|customers|suppliers}` | Import master data | Body: `format`, `records` hoặc `content` | - |
| `DELETE` | `/api/admin/customers/{id}/hard` | Xóa cứng khách hàng | - | - |
| `DELETE` | `/api/admin/suppliers/{id}/hard` | Xóa cứng nhà cung cấp | - | - |
| `POST` | `/api/admin/orders/edit-locked` | Master Admin sửa đơn đã xuất nhưng chưa thanh toán | Body: `cart`, `adminEditReason` | Có thể thêm/xóa/thay dòng hàng, sửa số lượng/giá; backend đối soát tồn/lịch sử và audit. Khách hàng không đổi. Chỉ khi bật `EnableAdminLockedEdit`. |
| `POST` | `/api/admin/purchases/edit-locked` | Master Admin sửa phiếu đã nhận nhưng chưa thanh toán | Body: `purchase`, `adminEditReason` | Có thể thêm/xóa/thay dòng hàng, sửa số lượng/giá; backend đối soát tồn/lịch sử và audit. Nhà cung cấp không đổi. Chỉ khi bật `EnableAdminLockedEdit`. |

## Ghi chú triển khai

- Các route `bulk-*`, `cancel-request`, `approve/reject/process` là các luồng nghiệp vụ có kiểm tra permission riêng.
- Những endpoint trả file tải xuống gồm `backup`, `export`.
- Endpoint public Zalo có luồng redirect/callback riêng, không nên gọi như API JSON thuần.
- Nếu cần chi tiết payload sâu hơn cho một endpoint cụ thể, đọc thêm `qltpchay/http_handler.py` và các hàm tương ứng trong `qltpchay/store.py`.

## Bổ sung v4.2.0 – v4.5.0 (Issues #186 – #189)

| Method | Endpoint | Mục đích | Query / Body | Ghi chú |
|---|---|---|---|---|
| `POST` | `/api/orders/quick-create` | Xuất nhanh (hỗ trợ biếu/tặng `0đ`) | Bổ sung `allow_zero_price`, `is_gift` trên dòng hàng | Yêu cầu session đăng nhập khi `allow_zero_price=true`; public order vẫn dùng giá niêm yết. |
| `POST` | `/api/adjustments/inventory` | Phiếu điều chỉnh tồn kho | Bổ sung `document_date` (`YYYY-MM-DD`), `adjustment_type` (`inventory_adjustment` \| `internal_use` \| `spoilage`) | Sinh prefix `DC-` / `ND-` / `HH-`. |
| `POST` | `/api/carts/payment` | Thanh toán đơn xuất (hỗ trợ từng phần) | Bổ sung `paid_amount`, `payment_status: "partial" \| "paid"` | Tự tính `paid_amount` tích lũy và chuyển `paid` khi đủ tổng đơn. |
| `POST` | `/api/purchases/payment` | Thanh toán phiếu nhập (hỗ trợ từng phần) | Bổ sung `paid_amount` | Giữ `received` khi trả một phần, chuyển `paid` khi trả đủ. |
| `PUT` | `/api/customers/{id}` | Sửa nhanh thông tin khách hàng | Body: `name`, `phone`, `address`, `zalo_url` | Yêu cầu đăng nhập; cập nhật bảng `customers` và cache. |
| `GET` | `/api/reports/debts` | Tổng hợp công nợ theo Khách hàng & NCC | - | Trả `customer_debts`, `supplier_debts`, `total_receivable`, `total_payable`. |
| `GET` / `POST` | `/api/expenses` | Danh sách / Tạo chi phí vận hành | Query `date_from`, `date_to`; Body `category` (`ship` \| `packaging` \| `other`), `amount`, `expense_date`, `note`, `related_order_code` | Lưu vào bảng `operating_expenses`. |
| `DELETE` | `/api/expenses/{id}` | Xóa khoản chi phí vận hành | - | Ghi audit log. |
| `GET` | `/api/reports/net-profit` | Báo cáo Lãi ròng | Query: `date_from`, `date_to` | Tính `net_profit = gross_profit - total_expenses`. |
| `GET` | `/api/orders/{cart_id}/zalo-bill` | Lấy mẫu text hóa đơn gửi Zalo | - | Trả `bill_text` gồm chi tiết món, giảm giá, đã trả/còn lại. |
| `GET` | `/api/inventory/expiring-batches` | Cảnh báo lô sắp hết hạn / đã hết hạn | Query: `within_days` (mặc định `7`) | Trả `expired`, `expiring_soon`, `total_alerts`. |
| `POST` | `/api/inventory/stocktake` | Phiếu kiểm kê kho theo đợt | Body: `items` (`[{product_id, actual_quantity}]`), `reason`, `document_date`, `note` | Tự tính `quantity_delta` và tạo phiếu cân bằng kho. |
| `POST` | `/api/admin/import/products` | Import master sản phẩm | Hỗ trợ `images` dạng JSON `list` và đồng bộ `unit_conversions` | Tương thích ngược cả chuỗi Python list lẫn JSON array. |

