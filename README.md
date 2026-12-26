# Quản lý nhanh đồ thực phẩm chay

Ứng dụng web nhẹ để theo dõi tồn kho thực phẩm chay đông lạnh. Backend dùng Flask, Waitress và SQLite; không dùng ORM.

App hỗ trợ chạy sau reverse proxy ở subpath, ví dụ `https://domain/qltp/`. Nếu proxy giữ prefix khi forward, đặt `APP_URL_PREFIX=/qltp` để Waitress chuyển prefix thành WSGI `SCRIPT_NAME`; nếu proxy đã strip prefix, để biến này trống. Xem hướng dẫn [deploy Windows](docs/DEPLOY_WINDOWS.md#71-chạy-sau-reverse-proxy-ở-subpath) hoặc [cài đặt Debian](docs/DEPLOY_DEBIAN.md).

## Tài liệu

- Deploy Windows: [docs/DEPLOY_WINDOWS.md](docs/DEPLOY_WINDOWS.md)
- Deploy Debian: [docs/DEPLOY_DEBIAN.md](docs/DEPLOY_DEBIAN.md)
- Hướng dẫn sử dụng: [docs/HUONG_DAN_SU_DUNG.md](docs/HUONG_DAN_SU_DUNG.md)
- Tài liệu tham chiếu API: [docs/API_REFERENCE.md](docs/API_REFERENCE.md)
- Bảng thuật ngữ Anh - Việt: [docs/TERM_GLOSSARY.md](docs/TERM_GLOSSARY.md)
- Design màn hình chung: [docs/SCREEN_DESIGN.md](docs/SCREEN_DESIGN.md)
- Design database: [docs/DB_DESIGN.md](docs/DB_DESIGN.md)
- Business flow: [docs/BUSINESS_FLOW.md](docs/BUSINESS_FLOW.md)
- Bảng chuyển trạng thái: [docs/STATUS_TRANSITION_TABLE.md](docs/STATUS_TRANSITION_TABLE.md)
- Design hiển thị phiếu: [docs/PHIEU_DISPLAY_DESIGN.md](docs/PHIEU_DISPLAY_DESIGN.md)
- Thiết kế Issue 110 - Chốt đơn / Đã xuất hàng: [docs/ISSUE_110_ORDER_COMMIT_DESIGN.md](docs/ISSUE_110_ORDER_COMMIT_DESIGN.md)
- Thiết kế Issue 113 - Batch procurement mode / Xử lý nhập thiếu: [docs/ISSUE_113_BATCH_PROCUREMENT_MODE_DESIGN.md](docs/ISSUE_113_BATCH_PROCUREMENT_MODE_DESIGN.md)
- Hướng dẫn test: [docs/TESTING.md](docs/TESTING.md)
- Acceptance checklist: [docs/ACCEPTANCE_CHECKLIST.md](docs/ACCEPTANCE_CHECKLIST.md)
- Phân tích workflow: [docs/WORKFLOW_REVIEW.md](docs/WORKFLOW_REVIEW.md)

## Cấu trúc frontend để làm song song

- `static/app.js`: bootstrap app và wiring giữa các module
- `static/modules/ui/`: renderer/UI helpers; ưu tiên sửa ở đây khi Issue chỉ đổi hiển thị
- `static/modules/controllers/`: đăng ký event handler/controller; ưu tiên sửa ở đây khi Issue chỉ đổi điều hướng hoặc tương tác
- `static/modules/domain-helpers/`: helper nghiệp vụ theo domain như `sales`, `purchases`, `inventory`
- `static/modules/navigation-runtime.js`: menu history, floating search, help modal, edge-hidden navigation orchestration
- `static/modules/sync-runtime.js`: sync state nhiều máy, auto refresh, migrate dữ liệu cũ, persist queue
- `static/modules/entity-product-mutations.js`: mutate customer/supplier/product impact helpers
- `static/modules/`: state, DOM refs, config màn hình và utility dùng chung
- `data/js_asset_versions.json`: manifest version cache-busting cho từng file client `.js`

Quy ước tách việc:

- Issue UI nên ưu tiên chạm `static/modules/ui/*`
- Issue controller nên ưu tiên chạm `static/modules/controllers/*`
- Issue runtime điều hướng nên ưu tiên chạm `static/modules/navigation-runtime.js`
- Issue sync/runtime nhiều máy nên ưu tiên chạm `static/modules/sync-runtime.js`
- Issue helper nghiệp vụ nên ưu tiên chạm `static/modules/domain-helpers/*` hoặc `static/modules/entity-product-mutations.js`
- Chỉ sửa `static/app.js` khi cần đổi contract dùng chung hoặc wiring bootstrap

Pattern hiện tại đã áp dụng trước cho domain `products`:

- UI: `static/modules/ui/products-ui.js`
- Controller: `static/modules/controllers/products-controller.js`

Các domain đã có file UI riêng để giảm conflict khi làm song song:

- `static/modules/ui/inventory-ui.js`
- `static/modules/ui/sales-ui.js`
- `static/modules/ui/bulk-orders-ui.js`
- `static/modules/ui/purchases-ui.js`
- `static/modules/ui/entities-ui.js`
- `static/modules/ui/reports-admin-ui.js`

Các domain đã có file controller riêng:

- `static/modules/controllers/inventory-controller.js`
- `static/modules/controllers/sales-controller.js`
- `static/modules/controllers/bulk-orders-controller.js`
- `static/modules/controllers/purchases-controller.js`
- `static/modules/controllers/entities-controller.js`
- `static/modules/controllers/reports-admin-controller.js`

Các helper/runtime đã được tách riêng:

- `static/modules/domain-helpers/sales-domain.js`
- `static/modules/domain-helpers/purchases-domain.js`
- `static/modules/domain-helpers/inventory-domain.js`
- `static/modules/navigation-runtime.js`
- `static/modules/sync-runtime.js`
- `static/modules/entity-product-mutations.js`

Contract chuẩn giữa các controller:

- `state`: shared app state
- `dom`: DOM refs và input/output element theo domain
- `actions`: hàm gây side-effect hoặc mutate state/server
- `renderers`: hàm render lại UI của domain hoặc màn liên quan
- `queries`: hàm getter/check điều kiện, không nên gây side-effect
- `utils`: formatter, helper hoặc constant nhẹ

Quy ước này giúp khi tách Issue song song, team UI chỉ bám `ui/*`, team controller chỉ bám `controllers/*`, còn dependency contract giữa các file vẫn đồng nhất.

## Viết tắt màn hình

- `SP`: Sản phẩm
- `NH`: Nhập hàng
- `AD`: Admin
- `KP`: Khôi phục
- `XH`: Xuất hàng
- `TK`: Tồn kho
- `ĐH`: Đơn hàng
- `XL`: Xử lý nhập thiếu
- `NCC`: Nhà cung cấp
- `KH`: Khách hàng

## Tính năng chính

- Trang danh mục thực phẩm công khai chỉ lấy các mặt hàng đang bật `Hiển thị trên Web (Public)` và hiển thị `Có sẵn / Sắp hết / Sắp về / Hết hàng`; `Sắp hết` dùng đúng ngưỡng tồn của từng mặt hàng đã cấu hình trong màn `Sản phẩm`, nếu số lượng tồn kho nhỏ hơn đơn vị nhỏ nhất của mặt hàng thì trên trang web public được xem là hết hàng.
- Đơn public và đơn xuất mặc định tính số lượng, đơn vị, giá theo `Đơn vị bán mặc định`; phiếu nhập mặc định tính theo `Đơn vị nhập mặc định`. Tồn kho vẫn quy về `Đơn vị cơ sở`.
- Trang danh mục thực phẩm công khai chỉ lấy các mặt hàng đang bật `Hiển thị trên Web (Public)` và hiển thị `Có sẵn / Sắp hết / Sắp về / Hết hàng`; `Sắp hết` dùng đúng ngưỡng tồn của từng mặt hàng đã cấu hình trong màn `Sản phẩm`, nếu số lượng tồn kho nhỏ hơn đơn vị nhỏ nhất của mặt hàng thì trên trang web public được xem là hết hàng. Trang này chỉ ghim lời nhắc ngày âm lịch khi còn tối đa 7 ngày tới mùng 1 hoặc 15 âm lịch (UTC+7), kể cả đúng ngày đó.
- Dashboard tồn kho hiển thị toàn bộ sản phẩm và cảnh báo sắp hết
- Màn tồn kho có dropdown sắp xếp trong khu vực phân trang để xem theo tên, tồn cao, giá trị tồn, ưu tiên nhập/xử lý hoặc hạn còn ít
- Quản lý tồn kho theo lô còn hàng; card tồn kho có thể hiện các lô active, mã lô, HSD gần nhất và số lượng còn lại theo từng lô
- Xuất kho và trả NCC dùng FEFO theo HSD thật của từng lô; nếu chứng từ trả NCC chỉ rõ mã lô thì hệ thống ưu tiên trừ đúng lô đó
- Màn tồn kho có nút `Lịch sử biến động` để mở màn đối chiếu nhập/xuất theo từng sản phẩm; trong detail từng mặt hàng có thêm nút `Xem lịch sử` để mở nhanh đúng sản phẩm đang kiểm tra
- Màn `Lịch sử biến động sản phẩm` cho lọc theo `Sản phẩm / Từ ngày / Đến ngày / Loại biến động / Sắp xếp ngày / Từ khóa`, tính `Tồn đầu kỳ / Tổng nhập / Tổng xuất / Tồn cuối kỳ / Tồn hệ thống / Chênh lệch`, mặc định hiện giao dịch mới hơn trước nhưng vẫn giữ running balance ổn định theo `ngày -> created_at -> id`; nếu tài khoản có quyền điều chỉnh tồn thì có thêm CTA `Phiếu DC` cho đúng sản phẩm đang xem
- Tồn kho liên kết trực tiếp với đơn chờ xuất và phiếu chờ nhập, thay cho nhập/xuất nhanh thủ công
- Quản lý **đa đơn vị tính & quy đổi theo từng sản phẩm** (ví dụ: thùng, hộp, gói, lạng...): hỗ trợ đơn vị bán mặc định, đơn vị nhập mặc định, giá bán/giá nhập riêng theo đơn vị quy đổi, tự động quy đổi số lượng và đơn giá khi chọn mua/nhập hàng. Tồn kho dùng số lượng cơ sở; thành tiền dòng dùng số lượng theo đơn vị đang chọn nhân giá của đơn vị đó.
- Trên đơn xuất nháp/đã chốt, `Lưu dòng` chỉ gửi và cập nhật đúng dòng của đơn đang mở qua API riêng; không gửi lại toàn bộ giỏ hàng. Các dòng nằm trong khối đơn, phía trên nhóm nút chuyển trạng thái.
- Khi đổi đơn vị qua lại trong giỏ xuất hoặc phiếu nhập, app giữ nguyên lượng cơ sở kể cả khi số hiển thị phải làm tròn; chỉ sửa ô số lượng mới thay đổi lượng hàng. Đơn vị đã chọn được giữ sau khi lưu và tải lại trang.
- Dành riêng cho Admin: Hỗ trợ **chuyển đổi đơn vị chính (Base Unit)** của sản phẩm đã phát sinh giao dịch/tồn kho sang đơn vị mới (ví dụ từ gói sang lạng, kg sang lạng...), tự động quy đổi đồng bộ tồn kho, các lô hàng (batches), đơn giá, ngưỡng cảnh báo, giỏ hàng chờ xuất, phiếu chờ nhập và đơn vị phụ; bảo toàn 100% giá trị tồn kho.
- Quản lý riêng `giá nhập` và `giá bán mặc định` của sản phẩm
- Ở các màn đang sửa giá/mặt hàng, app sẽ hiện cảnh báo nếu `giá nhập < 1.000đ` hoặc `giá xuất < giá nhập` cho 1 mặt hàng; ở các màn chỉ xem thì chỉ gắn nhãn cảnh báo ngắn
- Khi bấm `Giá chung` để đẩy `giá nhập` hoặc `giá bán` hiện tại lên giá mặc định của mặt hàng, app luôn hiện hộp xác nhận trước để tránh cập nhật nhầm trên mobile
- Có badge `Chờ xuất` / `Chờ nhập` ngay trên card tồn kho để nhảy nhanh sang màn liên quan, đồng thời hiện `số phiếu / tổng số lượng` đang chờ theo từng mặt hàng
- Quản lý khách hàng, đơn nháp, `Chốt đơn` và `Xuất hàng` nhiều mặt hàng trong một lần
- Có màn `Tạo nhiều đơn / Xuất nhanh` theo kiểu mobile-first: mỗi khách là một card riêng, cuối màn chỉ có `Lưu nháp` và `Chốt đơn hợp lệ`
- Nếu bật login và user không có quyền `order_batch_manage`, màn `Xuất nhanh` sẽ tạo `yêu cầu xuất nhanh` ở trạng thái `pending_approval`; user quản lý hoặc `Master Admin` duyệt xong thì owner mới xử lý tiếp thành đơn thật
- Request `pending_approval` tạo nhầm có thể xóa ngay trên màn `Xuất nhanh`; owner của request hoặc user có `order_batch_manage`/`Master Admin` đều xóa được, không cần thêm status mới
- Màn `Tạo đơn xuất hàng` có thêm card `Xử lý nhanh`: nhập khách, ngày xuất, các dòng hàng rồi lưu một lần để đi thẳng sang `Chỉ chốt đơn` hoặc `Đã xuất hàng`, có thể tick thêm `Đã thanh toán luôn`
- Màn `Nhập hàng` có thêm card `Xử lý nhanh`: nhập NCC, ngày nhập, các dòng hàng rồi lưu một lần để đi thẳng sang `Đã đặt hàng` hoặc `Đã nhập hàng`, có thể tick thêm `Đã thanh toán luôn`
- Sau khi card `Xử lý nhanh` lưu thành công, form được khóa ở trạng thái `Đã tạo phiếu`; muốn ghi lượt mới phải bấm `Tiếp tục xuất nhanh` hoặc `Tiếp tục nhập nhanh` để tránh tạo trùng chứng từ.
- Phiếu đi qua card `Xử lý nhanh` vẫn giữ nguyên trạng thái cũ của hệ thống, chỉ gắn thêm `created_mode = quick_export/quick_import` để phân biệt nguồn tạo, audit timeline và biến động kho
- Có popup `Lịch sử` xem nhanh audit timeline cho từng yêu cầu xuất nhanh và từng đơn đã tạo, ưu tiên mobile và chỉ nạp khi user mở detail để không làm nặng list
- `Lưu nháp` ở màn tạo nhiều đơn chỉ tạo/cập nhật cart `draft` cho từng khách, không giữ hàng và không trừ kho; card lưu thành công vẫn ở lại trên màn để sửa tiếp và lưu lại vào đúng đơn cũ
- `Chốt đơn hợp lệ` chỉ đẩy các đơn đủ tồn sang `committed`, còn đơn lỗi giữ lại để sửa tiếp; card đã chốt vẫn có thể sửa tiếp ngay trên màn `Xuất nhanh` và lần lưu/chốt sau sẽ cập nhật đúng đơn đã chốt thay vì tạo bản sao
- Nếu `Chốt đơn hợp lệ` báo thiếu hàng ở màn `Xuất nhanh`, khối kết quả sẽ có nút chuyển nhanh sang `Nhập hàng` để xử lý các đơn đang thiếu; riêng khi Batch procurement mode đang bật thì nút này sẽ đi sang `Xử lý nhập thiếu` để giữ nguyên workflow batch
- Ở màn xuất hàng và nhập hàng, các mặt hàng đã chọn sẽ được gom lên phần tóm tắt đơn/phiếu phía trên để thao tác nhanh
- Ở màn nhập hàng, mỗi card gợi ý có ô `SL` để đổi nhanh số lượng trước khi bấm `+ Phiếu`
- Khi thêm hàng vào phiếu chưa có NCC, app sẽ tự chọn NCC nếu mặt hàng chỉ từng nhập từ 1 NCC; nếu từng nhập từ nhiều NCC thì danh sách gợi ý NCC ưu tiên NCC đã nhập mặt hàng đó nhiều hơn
- Khi chọn một mặt hàng mà đang có phiếu nhập `Nháp/Đã đặt` của NCC khác, app sẽ hiện cảnh báo; nếu người dùng đồng ý review thì màn `Nhập hàng` mở danh sách các phiếu liên quan để chọn phiếu cần chỉnh về cùng một NCC hoặc giữ nguyên hiện trạng
- Mỗi nhà cung cấp giữ tối đa 1 phiếu nhập nháp riêng; nếu chọn lại đúng NCC đã có nháp thì app mở lại phiếu đó để thêm tiếp, còn nếu chọn NCC khác thì app giữ nguyên phiếu cũ và tạo nháp riêng cho NCC mới
- Riêng màn xuất hàng giữ nút `...` luôn hiện trên card sản phẩm để mở/thu gọn detail; hàng đã chọn mặc định ẩn khỏi danh sách dưới để tránh sót, nhưng nếu user chủ động bấm `...` thì app vẫn giữ lại đúng card đang thao tác
- Khối `Giỏ hiện hành` ở màn xuất hàng hiển thị từng dòng đã chọn dưới dạng card gọn 2 dòng; bấm `...` trên từng card để mở detail sửa số lượng, giá bán hoặc bỏ khỏi giỏ
- Màn `Tạo đơn xuất hàng` có thêm nút `Tạo đơn mới` ngay cạnh ô khách hàng và trong khối `Giỏ hiện hành`; nếu đang mở đơn cũ hoặc đang ở khối chọn/gộp đơn thì app sẽ hỏi confirm rồi reset form sang một đơn nháp trắng, không tự dồn vào draft cũ
- Phiếu xuất có thêm `ghi chú phiếu xuất` ở cấp toàn phiếu; ghi chú này được lưu trong DB, hiện ở detail/bản in và còn sửa được tới trước khi đơn đã thanh toán
- Phiếu xuất và phiếu nhập hỗ trợ `giảm giá khuyến mại` cấp toàn phiếu lẫn giảm giá riêng theo từng dòng sản phẩm; app tự tính thành tiền từng dòng, `Tạm tính / Giảm KM / Cần thanh toán` ngay trên panel, detail, bản in và copy text
- Nếu `Cần thanh toán` của phiếu xuất đang thấp hơn tổng `giá nhập mặc định` của các dòng hàng, app sẽ hiện cảnh báo trước khi `Chốt đơn` hoặc `Xuất hàng`
- Trước các thao tác đổi trạng thái hoặc xóa phiếu như `Đã thanh toán`, `Đã đặt hàng`, `Hủy`, `Xóa`, app sẽ hiện message confirm để tránh bấm nhầm; riêng thao tác `Xuất hàng` và `Nhập kho` sẽ mở modal xác nhận kèm ô chọn ngày (mặc định hôm nay YYYY-MM-DD) để lưu chính xác ngày xuất/nhập thực tế
- Ở màn `Nhập hàng`, có thể tick nhiều phiếu rồi bấm `Đặt hàng` để chuyển nhanh các phiếu nháp hợp lệ sang `Đã đặt hàng`; phiếu thiếu NCC hoặc không còn sửa được sẽ được giữ nguyên và app báo lại theo từng phiếu
- Ở màn `Đơn hàng`, có thể tick nhiều phiếu `Nháp/Chốt đơn` cùng khách để mở flow `Gộp đơn`; hệ thống sẽ chặn nếu chọn khác khách
- Ở màn `Đơn hàng`, có thể tick nhiều phiếu rồi bấm `Chốt đơn` để xử lý hàng loạt các đơn nháp hợp lệ; đơn thiếu hàng hoặc không còn ở trạng thái nháp sẽ được giữ nguyên và app báo lại theo từng phiếu
- Đơn online mới hoặc được khách bổ sung trên trang public hiện chuông kèm số chưa xem ở header quản lý; bấm chuông để mở danh sách `Đơn hàng`. App kiểm tra khi trang đang mở và khi quay lại tab.
- Khi một action đang lưu thay đổi lên server, app sẽ phủ `Loading` toàn màn hình và khóa tạm các thao tác khác cho tới khi trạng thái mới được cập nhật xong, để tránh bấm chồng nhiều action liên tiếp
- Khi chốt đơn bị thiếu hàng, app vẫn cho chốt nếu phần thiếu đã được cover đủ bởi phiếu nhập `Đã đặt`; nếu mới chỉ có phiếu `Nháp` hoặc vẫn thiếu số lượng thì app sẽ báo trước khi tạo/cập nhật phiếu nhập và cho mở lại phiếu liên quan khi người dùng xác nhận cần chỉnh
- Màn `Xử lý nhập thiếu` cho phép bật kỳ gom nhập định kỳ, gom nhu cầu của cả đơn nháp và đơn đã chốt theo từng mặt hàng để tạo phiếu nhập batch
- Trong kỳ gom nhập, shortage flow không auto-create phiếu nhập theo từng đơn; người giữ khóa batch phải xử lý trên planner và mỗi sản phẩm thiếu chỉ được gán vào một phiếu nhập mở để tránh tách logistics
- Danh sách shortage chính ở màn `Xử lý nhập thiếu` chỉ hiện các mặt hàng còn nhu cầu nhập thực tế (`Cần nhập > 0`) để người dùng tập trung đúng các dòng có thể tạo phiếu
- Khi kỳ gom nhập còn hiệu lực, chỉ người giữ khóa batch hoặc `Master Admin` mới được tạo mới hay sửa cấu trúc phiếu nhập `Nháp/Đã đặt`; user khác chỉ được `Nhập kho` với phiếu không phải `procurement_batch` đã `Đã đặt` từ trước lúc batch hiện tại bắt đầu, rồi đi tiếp `Đã thanh toán` như bình thường
- Trước khi bắt đầu kỳ gom nhập, app sẽ audit nhanh các phiếu nhập mở; nếu một sản phẩm đang bị cover bởi nhiều phiếu mở thì phải dọn conflict trước khi acquire lock
- Khi bị chặn vì conflict đầu kỳ gom, màn planner sẽ hiện ngay danh sách sản phẩm và các mã phiếu nhập mở liên quan để bấm sang màn `Nhập hàng` xử lý
- Planner batch cho tick chọn nhiều mặt hàng, chọn NCC từ danh bạ, chỉnh số lượng/giá nhập/giảm giá, rồi gom các mặt hàng cùng NCC vào một phiếu nhập nháp
- Trong `Xử lý nhập thiếu`, khối phiếu liên quan cũng cho mở `Gộp đơn`; không được gộp lẫn phiếu nhập với phiếu xuất trong cùng một lần thao tác
- Khi kỳ gom nhập còn active lock, các màn `Tồn kho`, `Xuất hàng`, `Đơn hàng`, `Nhập hàng`, `Nhà cung cấp` sẽ hiện cảnh báo đang ở Batch mode, ai đang giữ lock và màn đó bị ảnh hưởng gì
- Trong Batch mode, người giữ khóa còn có thể mở khối `Chọn thêm sản phẩm khác` để tick chọn nhanh các mặt hàng ngoài nhu cầu đơn trên một danh sách riêng; khối này ưu tiên các sản phẩm planner đang theo dõi nhưng hiện `Cần nhập = 0`, sau đó hiện tiếp toàn bộ sản phẩm active còn lại ngoài planner
- Các dòng extra được tick sẽ có badge `Ngoài nhu cầu đơn`, không tham gia tính `Cần nhập`, nhưng vẫn được gom chung theo NCC
- Các dòng `Ngoài nhu cầu đơn` không tạo `procurement_assignment`; rule `mỗi sản phẩm thiếu chỉ có một assignment active` chỉ tiếp tục áp dụng cho các dòng shortage
- Nếu owner rời các màn trong flow xử lý batch sang màn ngoài flow khi kỳ gom vẫn còn mở, app sẽ hỏi có muốn `Kết thúc kỳ gom` ngay hay không; nếu không kết thúc thì app hỏi tiếp để chọn `ở lại` hoặc `chuyển sang màn khác mà vẫn giữ nguyên batch mode`
- Nếu NCC chưa có trong danh bạ, app hỏi để chuyển sang màn `Nhà cung cấp` tạo mới, lưu xong quay lại planner để chọn tiếp
- Sau khi tạo phiếu batch, có màn review detail với nút `Trước / Sau` để chỉnh nhanh các phiếu vừa tạo rồi quay lại planner refresh trạng thái
- Quyền xử lý kỳ gom nhập có thể cấp cho `Master Admin`, user có permission `procurement_batch_manage`, hoặc username nằm trong config `procurement.planner_manager_usernames`
- Nút `Detail` ở `Giỏ hiện hành` và `Đơn hàng` cho phép bung nhanh metadata phiếu xuất và danh sách dòng hàng mà không phải mở sang chỗ chỉnh sửa
- Từ màn `Đơn hàng`, có thể bấm `Xuất lại` trên đơn đã `Đã xuất hàng` hoặc `Đã thanh toán` để tạo nhanh một đơn nháp mới với cùng khách, địa chỉ giao, giảm giá và các dòng hàng; nếu khách đó đã có đơn nháp sẵn thì app sẽ hỏi có dồn thêm vào đơn nháp hiện có hay không
- Từ màn Khách hàng có thể bấm badge `đơn chờ` / `đơn` để mở danh sách phiếu của đúng khách; nếu khách chỉ có 1 phiếu thì màn Đơn hàng sẽ tự mở detail kể cả với đơn đã xuất hàng hoặc đã thanh toán
- Màn `Đơn hàng` mặc định ẩn đơn đã hủy; khi cần đối chiếu lịch sử có thể bật checkbox `Hiện đơn đã hủy`
- Đơn `Chốt đơn` khóa khách hàng nhưng vẫn cho sửa địa chỉ giao, dòng hàng, ghi chú và giảm giá cho tới trước `Đã xuất hàng`; sau `Đã xuất hàng` chỉ còn được sửa `ghi chú` và `giảm giá khuyến mại` trước thanh toán
- Có thêm màn `Thanh toán` riêng cho user mới: tách 2 tab `Khách hàng` và `Nhà cung cấp`, cho tìm nhanh phiếu còn nợ, lọc `Chưa thanh toán / Đã thanh toán`, cập nhật `ngày thanh toán / phương thức / ghi chú`, và mở nhanh lại phiếu gốc
- Luồng thanh toán hiện giữ ở mức đơn giản: mỗi phiếu chỉ có một trạng thái thanh toán `unpaid/paid`, chưa có thanh toán nhiều lần hay thanh toán một phần
- Lưu khách hàng, nhà cung cấp, giỏ hàng nháp và phiếu nhập vào SQLite để mở tiếp trên máy khác cùng server
- Tự nạp lại dữ liệu mới từ máy khác ở các màn chính khi màn hình đang rảnh thao tác, giúp thấy tồn kho và giá mới hơn mà không cần `F5`
- Client `.js` được gắn version riêng theo dạng `version-chính.N`; trong cùng version chính, `N` tăng theo số lần nội dung file đổi, bỏ qua khác biệt `CRLF/LF`, còn khi version chính đổi thì `N` reset về `1`
- Có kiểm tra xung đột khi nhiều máy cùng lưu `giỏ nháp` hoặc `phiếu nhập nháp`; app sẽ chặn ghi đè và yêu cầu tải dữ liệu mới nhất trước khi lưu tiếp
- Trên mobile, menu nổi, ô tìm kiếm nhanh và cụm nút điều hướng sẽ tự thu vào mép màn hình khi chạm ra ngoài; chạm vào phần mép còn lộ ra để mở lại
- Trên PC/tablet, menu nghiệp vụ mặc định thu gọn; hover hoặc bấm `Mở menu` để bung ra nhanh, và menu sẽ tự gọn lại khi rê chuột hoặc bấm ra ngoài
- In nhanh và copy text phiếu xuất cho khách và phiếu nhập cho NCC từ lúc còn `Nháp` cho tới `Đã thanh toán`; hiển thị đúng theo đơn vị đã chọn trong phiếu kèm số lượng cơ sở (nếu không phải đơn vị trọng lượng) và thành tiền = số lượng (theo đơn vị) × giá 1 đơn vị; copy phiếu nhập có lựa chọn kèm giá nhập
- Ở list phiếu, nút `In` được ẩn khi phiếu đã thanh toán để giữ giao diện gọn hơn
- Giao diện theo menu nghiệp vụ riêng cho tồn kho, tạo đơn, đơn hàng, khách hàng và sản phẩm
- Các màn chọn đối tượng đều có ô tìm kiếm/gõ tên để thao tác nhanh trên điện thoại
- Quản lý nhập hàng với phiếu nhập nháp, trạng thái đặt hàng/nhập kho và gợi ý sản phẩm cần nhập
- Phiếu nhập bắt buộc có nhà cung cấp trước khi chuyển sang `Đã đặt hàng` hoặc `Nhập kho`
- Ở màn `Nhập hàng`, có thể tick nhiều phiếu `Nháp/Đã đặt` cùng NCC để mở flow `Gộp đơn`; hệ thống sẽ chặn nếu chọn khác NCC
- Cùng thanh chọn nhiều phiếu ở màn `Nhập hàng` có thêm nút `Đặt hàng` để đẩy nhanh loạt phiếu nháp đủ điều kiện sang trạng thái `Đã đặt hàng`
- Sau khi phiếu đã `Đã nhập kho` nhưng chưa `Đã thanh toán`, user thông thường chỉ sửa được `Ghi chú`, `Giảm giá khuyến mại` và metadata HSD/NSX; Master Admin có thể dùng `Sửa Admin` để thêm/xóa/thay mặt hàng hoặc sửa số lượng/giá. Thao tác bắt buộc nhập lý do và xác nhận, cập nhật tồn kho/lịch sử/audit; nhà cung cấp vẫn không đổi được
- Mỗi dòng nhập có thể khai báo riêng `Mã lô` và `Hạn dùng`; có thể nhập HSD trực tiếp hoặc nhập gián tiếp qua `Ngày sản xuất` để app tự tính `HSD = NSX + thời gian bảo quản`; nếu cùng một sản phẩm về nhiều lô khác nhau có thể tách nhanh bằng nút `+ Lô`
- Nếu để trống `Hạn dùng`, khi `Nhập kho` app có thể fallback sang HSD tự tính `ngày nhập kho + thời gian bảo quản` của sản phẩm
- Nếu phiếu nhập được tạo từ một đơn đang thiếu hàng, app giữ liên kết nguồn đơn riêng trong metadata phiếu; ô ghi chú vẫn để trống để user tự nhập
- Phiếu nhập có nút `Detail` để bung/thu gọn metadata gồm mã phiếu, nhà cung cấp, trạng thái và các mốc ngày xử lý nhằm đối chiếu dữ liệu legacy/restore dễ hơn
- Từ màn `Nhập hàng`, có thể bấm `Nhập lại` trên phiếu đã `Đã nhập kho` hoặc `Đã thanh toán` để tạo nhanh phiếu nháp mới cùng NCC/nội dung; nếu NCC đó đang có phiếu nháp sẵn thì app sẽ dồn thêm vào phiếu nháp hiện có
- Có nút `NCC` ở màn nhập hàng để mở nhanh form tạo/sửa nhà cung cấp với tên đang gõ khi phiếu còn `Nháp`; từ `Đã đặt` trở đi app khóa đổi NCC để giữ đúng workflow
- Phiếu nhập chỉ được chuyển sang `Đã thanh toán` sau khi đã `Nhập kho`, để tránh trả tiền khi hàng chưa được nhận vào tồn
- Nếu dữ liệu cũ làm phiếu bị lệch trạng thái, ví dụ đang dính marker `Đã thanh toán` nhưng chưa có `Nhập kho` thật hoặc ngoài màn hình lại đang hiện như `Nháp`, app sẽ hiện cảnh báo và cho phép `Hủy phiếu` hoặc `Xóa phiếu` để dọn dữ liệu lỗi mà không khôi phục lại thành nháp
- Màn `Nhập hàng` mặc định ẩn phiếu đã hủy; khi cần đối chiếu lịch sử có thể bật checkbox `Hiện phiếu đã hủy`
- Có API chứng từ điều chỉnh cho Phase B gồm: `phiếu điều chỉnh tồn`, `phiếu trả hàng khách`, `phiếu trả NCC` để không sửa ngược chứng từ cũ
- Có audit log Phase D cho thay đổi trạng thái đơn/phiếu, thay đổi giá chung và lưu người thao tác để truy vết
- Báo cáo nhập xuất theo tháng, tách riêng `hoàn khách`, `trả NCC`, `điều chỉnh tồn`, có thêm khối audit chứng từ để tra cứu ngay trong màn `Báo cáo`
- Khối audit chứng từ ở màn `Báo cáo` hỗ trợ tìm theo mã phiếu và mã tham chiếu nguồn để đối chiếu nhanh
- Quản lý khách hàng có thêm số liên lạc, địa chỉ ship, link Zalo (tự sinh từ SĐT dạng `https://zalo.me/sđt`, cho phép chỉnh sửa), ảnh đại diện (Avatar), Zalo ID (chỉ đọc, tự động kiểm tra chống trùng lặp) và Nhóm Zalo
- Màn Khách hàng trên mobile được nén gọn kèm ảnh đại diện và link chat Zalo nhanh để tiện liên hệ; dòng cuối ưu tiên số liên lạc và action ngắn
- Màn Khách hàng và Nhà cung cấp ưu tiên hiển thị danh sách; form tạo/sửa được thu gọn và chỉ mở khi bấm `Thêm mới` hoặc `Sửa`; khi chọn một card sẽ mở panel detail riêng có `Previous / Next` và `Đóng`
- Màn Đơn hàng và danh sách Phiếu nhập dùng pattern `list là chính, detail mở riêng`: chọn card để mở detail đầy đủ, giữ nguyên bộ lọc/search hiện tại, có `Previous / Next` để chuyển nhanh trong danh sách đang xem
- Ở màn Đơn hàng, danh sách mặt hàng trong detail mặc định thu gọn để màn mobile gọn hơn; ở màn Phiếu nhập, detail vẫn hiện trọn danh sách dòng hàng để rà phiếu nhanh
- Màn Sản phẩm cũng ưu tiên hiển thị danh sách; phần `Thêm sản phẩm` và `Lịch sử sản phẩm` được thu gọn sẵn và chỉ mở khi cần
- Quản lý đơn hàng có thêm trạng thái `Chốt đơn`, `Đã xuất hàng`, thanh toán và các nút `Chốt đơn` / `Xuất hàng` nhanh theo từng card
- Ở màn `Đơn hàng`, thanh chọn nhiều phiếu có thêm nút `Chốt đơn` để chốt hàng loạt các đơn nháp đủ điều kiện ngay trên danh sách
- Quản lý danh mục sản phẩm gồm tên, loại thực phẩm, đơn vị tính, giá nhập, giá bán mặc định và ngưỡng cảnh báo
- Danh mục sản phẩm có thêm `hạn dùng` và `thời gian bảo quản` theo số ngày để app làm fallback ước tính khi lô chưa có HSD thật, cũng như tự tính HSD từ `Ngày sản xuất` hoặc `Ngày nhập kho`; nếu lô đã có HSD riêng thì tồn kho ưu tiên dữ liệu lô
- Hỗ trợ đưa sản phẩm ngừng bán vào danh mục đã xóa khi tồn kho bằng 0, kèm khôi phục lại khi cần
- Có lịch sử quản lý sản phẩm hiển thị rõ field nào đã đổi, người thao tác và vẫn giữ đúng actor khi import master; kèm màn quản lý các đối tượng đã xóa để khôi phục an toàn
- Có login hệ thống cho `user` thường, Biz Manager và `Master Admin`; có thể bật `EnableLogin` để bắt buộc login mới dùng app
- Màn login có dropdown `Tài khoản nhanh` chỉ hiển thị 3 type cố định `Master Admin / Biz Manager / Normal User`, không lấy hoặc lộ danh sách username; khi đã login có dropdown `Chuyển quyền...` cạnh `Logout`, chọn nhóm quyền khác sẽ đăng xuất phiên hiện tại và bắt buộc nhập lại mật khẩu
- Nếu bật login, có thể tách quyền `bulk_order_create` và `bulk_order_commit` để user chỉ được lưu nháp nhiều đơn hoặc được chốt nhiều đơn
- Permission `order_batch_manage` cho phép user quản lý xem toàn bộ yêu cầu xuất nhanh, duyệt/từ chối, xóa request còn `pending_approval` và xử lý tiếp request đã `approved`
- Permission `inventory_adjust_manage` cho phép user đã login chỉnh tồn trực tiếp và tạo `Phiếu DC` trên màn `Tồn kho`, nhưng không mở quyền `Master Admin`, backup/restore hay sửa giá nhập
- Permission `document_cancel_approve` cho phép quản lý/Admin duyệt hoặc từ chối `Yêu cầu hủy` cho đơn đã `Đã xuất hàng` và phiếu nhập đã `Đã nhập kho` / `Đã thanh toán`
- Nếu cùng một domain chạy nhiều instance app ở các port khác nhau như `:4000` và `:9999`, session login sẽ được tách riêng theo từng port để không tự đá nhau
- Có module `Master Admin` để export/import file master (JSON/CSV) và backup/restore toàn bộ database
- `Master Admin` có thêm khối `Legacy Audit` để quét DB đang dùng, áp dụng các backfill an toàn và cho admin gắn lại `receipt_code` / `đơn nguồn` cho record legacy còn dang dở
- `Master Admin` có thể xem và sửa cấu hình SMTP, gồm mật khẩu, rồi gửi email thử; màn hình hiện môi trường đang dùng, trạng thái tải cấu hình, kết quả, SMTP, người gửi/nhận và thời điểm. Có thể tải lại cấu hình nếu chưa thấy thông tin; mật khẩu đã lưu không hiển thị, để trống ô mật khẩu để giữ nguyên. Email chỉ gửi tới danh sách nhận đã cấu hình và API chỉ cho phép Master Admin gọi.
- Timeout phiên tách riêng trong config: `session_timeout_minutes` cho user thường và `admin_session_timeout_minutes` cho admin; khi không có thao tác đủ lâu thì phiên sẽ tự hết hạn và quay về trạng thái cần login, không hiện dialog gia hạn phiên
- Chỉ `Master Admin` hoặc user có permission `inventory_adjust_manage` mới được chỉnh tồn kho trực tiếp ngoài quy trình đơn nhập / đơn xuất, và phải nhập lý do điều chỉnh để lưu audit; trên mobile/tablet, panel chỉnh tồn được ưu tiên mở sát đầu màn hình, bản thu gọn không để thừa khoảng trắng và khi mở vẫn có khoảng cuộn an toàn để không bị thanh nổi che field hoặc button
- Luồng Phase B đã có UI ngay trong app: `Phiếu DC` ở màn tồn kho, còn `Phiếu trả hàng khách` và `Phiếu trả NCC` chỉ mở trong detail của đúng đơn/phiếu nguồn để tránh bấm nhầm
- Các chứng từ đã `completed/received/paid/cancelled` vẫn bị khóa xóa/hủy trực tiếp kể cả với `Master Admin`; riêng đơn đã `Đã xuất hàng` hoặc phiếu nhập đã `Đã nhập kho` / `Đã thanh toán` chỉ được đi qua `Yêu cầu hủy` có lý do, chờ duyệt và nếu được duyệt thì app tự đảo tác động tồn kho, doanh thu hoặc chi phí mua bằng chứng từ bù trừ để giữ audit
- Có màn `Lịch sử biến động sản phẩm` riêng để điều tra sai lệch tồn, đối chiếu tồn tính toán với tồn hiện tại và mở lại đúng đơn/phiếu liên quan
- Các list dài có phân trang `Trước / Sau` để thao tác gọn hơn trên mobile
- Hiển thị `Version` ngay đầu ứng dụng; bấm vào để mở màn `About` và xem phiên bản đang chạy

## Chạy ứng dụng

```powershell
python app.py
```

App sẽ chạy ở cổng 4000 theo cấu hình `data/system_config.json`.
Sau đó mở trình duyệt tại `http://127.0.0.1:4000` cho cửa hàng (khách hàng) hoặc `http://127.0.0.1:4000/admin` cho trang quản trị.

Backend mặc định là Flask/Waitress. Nếu cần rollback tạm thời, chạy `python app.py --http-backend legacy` hoặc đặt `APP_HTTP_BACKEND=legacy` trước khi khởi động.

Dữ liệu nghiệp vụ được lưu trong `data\inventory.db`. Nếu nhiều máy cùng mở vào cùng một địa chỉ app/server thì sẽ dùng chung một nguồn dữ liệu.

Khi một máy khác vừa nhập hàng, xuất hàng, sửa giá hoặc cập nhật đơn/phiếu, các màn hình chính sẽ tự nạp lại dữ liệu mới khi người dùng đang không gõ dở vào ô nhập.

File cấu hình hệ thống:

```text
data\system_config.json
```

App sẽ tự tạo file này nếu chưa có.

Ví dụ:

```text
{
  "server": {
    "host": "127.0.0.1",
    "port": 8000
  },
  "EnableLogin": false,
  "session_timeout_minutes": 360,
  "admin_session_timeout_minutes": 30,
  "admin": {
    "username": "masteradmin",
    "password": "admin12345"
  },
  "users": [
    {
      "username": "staff",
      "password": "staff12345",
      "permissions": []
    },
    {
      "username": "bizmanager",
      "password": "biz12345",
      "permissions": ["document_cancel_approve"]
    }
  ],
  "mail": {
    "enabled": false,
    "smtp_host": "smtp.example.com",
    "smtp_port": 587,
    "username": "noreply@example.com",
    "password": "app-password",
    "from_email": "noreply@example.com",
    "to_emails": ["manager@example.com"],
    "use_tls": true,
    "use_ssl": false,
    "subject_prefix": "[QuanLyThucPhamChay]"
  },
  "debug": {
    "sync_state": false
  },
  "pagination": {
    "items_per_page": 10,
    "documents_per_page": 10
  }
}
```

**Lưu ý cổng và bảo mật SMTP:** `use_ssl=true` khiến app mở kết nối `SMTP_SSL` ngay từ đầu; khi bật SSL, `use_tls` không được áp dụng. Vì vậy, nếu dùng cổng `587`, hãy đặt `use_ssl=false` và `use_tls=true` để dùng STARTTLS. Nếu dùng SSL/TLS ngay khi kết nối, hãy chọn cổng `465` và đặt `use_ssl=true`. Với Gmail, dùng một trong hai cặp `587 + STARTTLS` hoặc `465 + SSL/TLS`.

Muốn đổi tài khoản user/admin, bật `EnableLogin`, cấp thêm permission như `document_cancel_approve`, cấu hình mail SMTP cho luồng `Yêu cầu hủy`, đổi timeout phiên rảnh, hoặc đổi base phân trang thì sửa trực tiếp `system_config.json`. App không tự ghi đè lại các giá trị này trong lúc đang chạy.

Rà soát dữ liệu legacy bằng CLI:

```powershell
python app.py legacy-audit
python app.py legacy-audit --apply-safe-fixes
```

`legacy-audit` dùng chung logic với panel `Legacy Audit` trong màn `Master Admin`: chỉ auto-fix các mốc thời gian chắc chắn, còn các trường hợp cần đối chiếu chứng từ thật vẫn phải review thủ công trong app.

Ý nghĩa cấu hình phân trang:

- `pagination.items_per_page`: base cho các danh sách item/card như mặt hàng, khách hàng, nhà cung cấp.
- `pagination.documents_per_page`: base cho các danh sách phiếu/đơn/chứng từ.
- Khi mở app, frontend tự suy ra số mục mặc định theo thiết bị hiện hành từ base này:
  - `Mobile`: giữ nguyên base config, mặc định là `10`
  - `Tablet`: scale lên mức chuẩn khoảng `25`
  - `PC`: scale lên mức chuẩn khoảng `100`
- Trên `PC/Tablet`, thanh phân trang có thêm combobox `25/50/100` để đổi nhanh số mục hiển thị trên mỗi trang.

Nếu cần điều tra lỗi đồng bộ nhiều máy như `PUT /api/state 400`, bật:

```text
"debug": {
  "sync_state": true
}
```

Khi bật, server sẽ in log tóm tắt request `/api/state` ra console và browser cũng ghi thêm log debug sync để dễ đối chiếu payload, collection và lỗi trả về.

Có thể xem nhanh config hiện tại bằng:

```powershell
python app.py config
```

Có thể bind theo IP / domain / port tùy ý:

```powershell
python app.py --host 0.0.0.0 --port 8080
```

Hoặc:

```powershell
python app.py --host 192.168.1.10 --port 9000 serve
```

## Setup môi trường trên máy mới

Các tool nên có khi làm việc với project này:

- `Python 3.11+` để chạy app, unit test và script backend
- `PyYAML` cho Python tooling của bộ skill Git Issue, ví dụ `quick_validate.py`
- `Node.js LTS + npm` để cài tooling test frontend/integration
- `Playwright Chromium` để chạy integration test và chụp ảnh UI
- `Git` để pull/push mã nguồn
- `GitHub CLI (gh)` để tạo issue / branch / PR từ máy local
- `winget` trên Windows để script setup tự cài phần còn thiếu

Script setup idempotent:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup-windows.ps1
```

Có thể chạy lại nhiều lần. Script sẽ:

- bỏ qua tool đã có sẵn
- chỉ cài phần còn thiếu
- cài thêm Python package `PyYAML` nếu môi trường chưa có
- chạy `npm install`
- chạy `npx playwright install chromium`
- kiểm tra nhanh bằng `python -m py_compile app.py` và `node --check static/app.js`

Chế độ chỉ kiểm tra:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup-windows.ps1 -CheckOnly
```

Nếu đã có `Node.js`, có thể gọi nhanh qua `npm`:

```powershell
npm run setup:windows
```

Riêng workflow GitHub cần đăng nhập `gh` sau khi cài:

```powershell
gh auth login
```

## Khởi tạo danh mục từ `data\List.txt`

```powershell
python app.py init
```

Mặc định lệnh này sẽ đọc `data\List_price.txt`. Mỗi dòng có thể ở dạng:

```text
1. Tên sản phẩm | 0
```

Hoặc dạng đầy đủ:

```text
Tên sản phẩm | Loại thực phẩm | Đơn vị | Ngưỡng cảnh báo | Giá
```

Nếu muốn khai báo thêm dữ liệu hạn dùng để màn tồn kho sắp xếp theo hạn còn lại, dùng dạng:

```text
Tên sản phẩm | Loại thực phẩm | Đơn vị | Ngưỡng cảnh báo | Giá nhập | Hạn dùng ngày | Bảo quản ngày
```

Hệ thống sẽ tự bỏ số thứ tự đầu dòng như `1.` hoặc `2.`, rồi thêm sản phẩm vào database. Nếu chạy lại, các tên đã có sẽ được tự động bỏ qua.

Nếu muốn xóa toàn bộ dữ liệu hiện có rồi import lại sạch từ `List.txt`:

```powershell
python app.py init --reset
```

## Chạy test

Test unit:

```powershell
python -m unittest discover -s tests
```

Integration test UI trên fixture DB riêng:

Trên Linux/dev server, activate virtualenv trước để có đúng lệnh `python`:

```bash
source .venv/bin/activate
```

```powershell
npm install
npx playwright install chromium
npm run test:integration
```

Acceptance automation theo checklist:

```powershell
npm run test:acceptance
```

Kiểm thử trên môi trường Remote / Staging (an toàn cho dữ liệu thật):

```powershell
# Chạy smoke test nhanh (Public + Login)
npm run test:staging:smoke -- https://qts-home.duckdns.org/qltp/

# Chạy readonly test (toàn bộ UI hiển thị, cuộn, sort, phân trang)
npm run test:staging:readonly -- https://qts-home.duckdns.org/qltp/
```

Chi tiết xem tại [docs/TESTING.md (Mục 2.3)](docs/TESTING.md#23-test-trên-môi-trường-staging--remote-server).

Suite integration sẽ:

- tự dựng server test riêng trên `fixture DB` tạm khi chạy local
- không dùng `data\inventory.db` đang vận hành khi chạy local
- hỗ trợ trỏ trực tiếp vào remote server/staging an toàn qua runner chuyên dụng
- kiểm tra các màn chính, điều hướng, refresh, và luồng `Master Admin`
- có thêm bộ acceptance automation bám checklist ở `docs/ACCEPTANCE_CHECKLIST.md`

## API chứng từ điều chỉnh (Phase B)

Các API mới để tạo chứng từ điều chỉnh, giữ tương thích dữ liệu cũ vì vẫn ghi vào bảng `transactions` hiện có:

- `POST /api/adjustments/inventory` (yêu cầu `Master Admin` hoặc user có `inventory_adjust_manage`)
  - tạo `phiếu điều chỉnh tồn`, nhận `items[].quantity_delta` âm/dương và `reason`
- `POST /api/returns/customers`
  - tạo `phiếu trả hàng khách`, cộng tồn kho theo danh sách hàng khách trả
- `POST /api/returns/suppliers`
  - tạo `phiếu trả NCC`, trừ tồn kho khi trả hàng lỗi/không đạt về nhà cung cấp

UI tương ứng:

- màn `Tồn kho`: `Phiếu DC` hoặc khối `Phiếu điều chỉnh tồn`
- màn `Đơn hàng`: action `Trả hàng` chỉ hiện trong detail của đơn đã xuất để mở sẵn phiếu trả khách theo đúng đơn nguồn
- màn `Nhập hàng`: action `Trả NCC` chỉ hiện trong detail của phiếu đã nhập kho / đã thanh toán để mở sẵn phiếu trả theo đúng phiếu nguồn
- màn `Báo cáo`: thẻ tổng hợp, xu hướng tháng, chi tiết sản phẩm và khối `Audit chứng từ` để tra cứu 3 loại phiếu Phase B

Quy tắc workflow vẫn giữ nguyên:

- không sửa ngược đơn đã chốt
- user thông thường không sửa ngược mặt hàng của phiếu đã nhập kho; Master Admin chỉ được sửa phiếu chưa thanh toán qua `Sửa Admin`, có lý do, xác nhận và đối soát tồn kho/audit
- không mở quyền `Master Admin` để xóa hoặc hủy ngược các chứng từ đã khóa

API tra cứu audit chứng từ Phase B:

- `GET /api/receipts/history`
  - query hỗ trợ:
    - `limit`: số dòng lịch sử (mặc định 40, tối đa 200)
    - `receipt_type`: lọc theo `inventory_adjustment`, `customer_return`, `supplier_return`
    - `start_date`: lọc từ mốc thời gian ISO (`YYYY-MM-DDTHH:MM:SS`)
    - `end_date`: lọc đến mốc thời gian ISO (`YYYY-MM-DDTHH:MM:SS`)

## API audit lịch sử sản phẩm (Phase D)

- `GET /api/products/history`
  - query hỗ trợ:
    - `limit`: số dòng lịch sử (mặc định 40, tối đa 200)
    - `actor`: lọc theo người thao tác
    - `start_date`: lọc từ mốc thời gian ISO (`YYYY-MM-DDTHH:MM:SS`)
    - `end_date`: lọc đến mốc thời gian ISO (`YYYY-MM-DDTHH:MM:SS`)

## API lịch sử biến động sản phẩm

- `GET /api/product-movements`
  - query hỗ trợ:
    - `product_id`: bắt buộc
    - `from_date`: ngày bắt đầu `YYYY-MM-DD`
    - `to_date`: ngày kết thúc `YYYY-MM-DD`, để trống sẽ mặc định là hôm nay
    - `movement_type`: `all`, `in`, `out`
    - `keyword`: lọc theo mã phiếu, khách hàng, nhà cung cấp, ghi chú, người xử lý
  - response gồm:
    - `product`
    - `period`
    - `summary`
    - `movements`

## API vận hành & báo cáo bổ sung (v4.5.0 – v4.5.7)

- `GET /api/orders/<id>/zalo-bill`: sinh mẫu text hóa đơn gửi khách qua Zalo
- `PUT /api/customers/<id>`: sửa nhanh thông tin khách hàng
- `POST /api/orders/<id>/partial-payment` & `POST /api/purchases/<id>/partial-payment`: ghi nhận thanh toán từng phần (`paid_amount`)
- `GET /api/reports/debts`: tổng hợp công nợ phải thu theo Khách hàng và phải trả theo NCC
- `GET /api/expenses` & `POST /api/expenses`: quản lý chi phí vận hành (ship, bao bì, khác)
- `GET /api/reports/net-profit`: tính lãi ròng (`Lãi gộp - Chi phí vận hành`)
- `GET /api/inventory/expiring-batches`: danh sách lô sắp hết hạn / đã hết hạn
- `POST /api/inventory/stocktake`: kiểm kê nhiều lô theo tồn thực tế và tạo phiếu điều chỉnh

