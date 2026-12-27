# Thiết Kế Các Màn Hình

Nguồn tổng hợp:

- `static/modules/screen-config.js`
- `static/app.js`
- `README.md`
- `docs/HUONG_DAN_SU_DUNG.md`
- `docs/DB_DESIGN.md`
- `docs/BUSINESS_FLOW.md`

## 0. Sơ đồ tài liệu design

`SCREEN_DESIGN.md` là tài liệu common design để base khi sửa UI/workflow.

Khi thay đổi ở mức tổng quát, cập nhật ngay file này. Khi thay đổi sâu theo domain, cập nhật thêm tài liệu detail liên quan.

Tài liệu common liên quan:

- [DB_DESIGN.md](DB_DESIGN.md)
- [BUSINESS_FLOW.md](BUSINESS_FLOW.md)
- [STATUS_TRANSITION_TABLE.md](STATUS_TRANSITION_TABLE.md)

Liên kết detail hiện có:

- Hiển thị các phiếu/chứng từ: [PHIEU_DISPLAY_DESIGN.md](PHIEU_DISPLAY_DESIGN.md)
- Thiết kế planned cho workflow `Chốt đơn` / `Đã xuất hàng`: [ISSUE_110_ORDER_COMMIT_DESIGN.md](ISSUE_110_ORDER_COMMIT_DESIGN.md)
- Thiết kế planned cho `Batch procurement mode` / màn `Xử lý nhập thiếu`: [ISSUE_113_BATCH_PROCUREMENT_MODE_DESIGN.md](ISSUE_113_BATCH_PROCUREMENT_MODE_DESIGN.md)

## 1. Nguyên tắc UI chung

- ưu tiên mobile-first
- danh sách là trung tâm, form được thu gọn khi hợp lý
- mỗi màn có search nhanh riêng
- popup/help phải đóng được và có liên kết qua lại giữa các màn liên quan
- luồng chính ưu tiên thao tác nhanh cho cửa hàng nhỏ
- với action có ghi dữ liệu lên server hoặc đồng bộ SQLite/state, UI phải hiện loading overlay toàn cục và khóa tạm thao tác còn lại cho tới khi trạng thái mới render xong để tránh bấm chồng
- khi có đơn nháp online mới hoặc được khách bổ sung, thanh header sau đăng nhập hiển thị chuông kèm số chưa xem; bấm chuông mở màn `Đơn hàng`. Số báo được lưu trong trình duyệt đến khi người dùng mở danh sách.
- khi Batch procurement mode còn active lock, các màn liên quan như `inventory`, `create-order`, `orders`, `purchases`, `suppliers`, `procurement-planner` phải hiện cảnh báo ngắn cho biết owner của lock, thời điểm hết hạn gần nhất và impact chính trên màn hiện tại

## 2. Danh sách màn hình

### `public-products` - Danh mục thực phẩm công khai

- card sản phẩm hiển thị đúng một badge trong `Có sẵn / Sắp hết / Sắp về / Hết hàng`
- chỉ hiển thị sản phẩm có `is_public=true`; trạng thái này được chỉnh bằng checkbox `Hiển thị trên Web (Public)` trong form sửa chi tiết màn `Sản phẩm`
- `Sắp hết` chỉ áp dụng khi hàng còn tồn (tồn kho >= đơn vị nhỏ nhất của mặt hàng) và backend xác định tồn đã bằng hoặc thấp hơn `ngưỡng sắp hết` của mặt hàng
- khi tồn bằng `0` hoặc nhỏ hơn đơn vị nhỏ nhất của mặt hàng, ưu tiên `Sắp về` nếu có lượng nhập đang mở; nếu không thì hiển thị `Hết hàng`
- client dùng cờ `is_low_stock` từ API để đồng nhất với rule tại màn `Sản phẩm`, không tự tính một ngưỡng riêng
- số lượng và đơn vị trên trang public dùng `Đơn vị bán mặc định`; đơn gửi lên được chốt thành snapshot theo đơn vị và giá bán của đơn vị đó, còn tồn kho vẫn quy về `Đơn vị cơ sở`
- chỉ hiện lời nhắc ngày âm lịch khi còn từ 0 đến 7 ngày tới mùng 1 hoặc 15 tiếp theo theo giờ UTC+7; khi hiện, cho biết ngày âm lịch hiện tại và ngày mục tiêu, đồng thời ghim dải nhắc ở mép trên khi cuộn trên mobile

### `inventory` - Kiểm tra tồn kho

- mục tiêu:
  - xem tồn hiện tại
  - biết mặt hàng chờ nhập/chờ xuất
  - nhảy nhanh sang luồng xử lý liên quan
- thành phần chính:
  - thanh tab ở đầu màn: `Tồn kho / Hạn sử dụng / Kiểm kê / Điều chỉnh tồn`
  - ô tìm kiếm tồn kho
  - dropdown sắp xếp trong khu vực phân trang
  - card sản phẩm
  - danh sách lô còn hàng trong phần detail card
  - badge `Chờ xuất` / `Chờ nhập` có thêm `số phiếu / tổng số lượng` đang chờ theo sản phẩm
  - nút `Xử lý nhập thiếu` để mở planner batch khi cần gom nhập định kỳ
  - nút `Lịch sử biến động` để mở màn tra cứu riêng
  - tab `Hạn sử dụng` tự tải danh sách lô hết hạn/sắp hết hạn; tab `Kiểm kê` mở form kiểm kê theo đợt; tab `Điều chỉnh tồn` mở phiếu điều chỉnh tồn
- hành động chính:
  - `Xuất`
  - `Nhập`
  - `Xem lịch sử`
  - direct adjust chỉ cho `Master Admin` hoặc user có permission `inventory_adjust_manage`
- nguyên tắc UI:
  - search toolbar chỉ giữ ô tìm kiếm
  - sort nằm ở pagination đầu list; pagination cuối không lặp sort control
  - pagination đầu list chỉ floating khi số kết quả đang hiển thị đủ lấp một trang; nếu filter/search còn ít hơn số mục tối đa trên một trang thì pagination đó quay về dạng tĩnh để không che card sản phẩm
  - mode `Ưu tiên nhập/xử lý` hiển thị thêm điểm ưu tiên trên card
  - mode `Hạn còn ít` hiển thị theo HSD thật của lô gần nhất nếu có; chỉ fallback về ước tính sản phẩm khi chưa có lô nào có HSD
  - nếu user có quyền direct adjust, panel `Chỉnh tồn trực tiếp` trên mobile/ tablet portrait phải ưu tiên nằm sát đầu màn hình, tự mở được ngay khi vào màn, khi thu gọn không để thừa khoảng trắng và khi mở phải cuộn tới hết form mà không bị dock nổi che phần nhập liệu hay action
  - ở panel `Chỉnh tồn trực tiếp`, dropdown đơn vị phải hiển thị rõ ràng đơn vị gốc của sản phẩm đã chọn (ví dụ `túi /2 lạng (gốc)`, `gói/2 lạng (gốc)`, `kg (gốc)`...) và các đơn vị quy đổi (nếu có) khi gõ hoặc chọn sản phẩm, tránh để placeholder chung chung làm admin nhập sai số lượng
  - phần detail của từng card sản phẩm phải có nút/link `Xem lịch sử` để mở sang màn mới và chọn sẵn sản phẩm tương ứng
  - khi kỳ gom nhập còn active lock, màn này phải hiện cảnh báo cho biết thiếu hàng sẽ đi qua planner batch thay vì flow nhập thiếu nhanh

### `product-movements` - Lịch sử biến động sản phẩm

- mục tiêu:
  - tra cứu toàn bộ nhập/xuất đã thực sự ảnh hưởng tồn kho của 1 sản phẩm
  - đối chiếu `tồn đầu kỳ -> tồn cuối kỳ tính toán -> tồn hiện tại`
  - mở nhanh lại đơn hoặc phiếu liên quan khi phát hiện lệch tồn
- thành phần chính:
  - form lọc gọn theo `Sản phẩm`, `Từ ngày`, `Đến ngày`, `Loại biến động`, `Sắp xếp`, `Từ khóa`
  - CTA `Phiếu DC` ở header, chỉ hiện khi tài khoản có quyền điều chỉnh tồn và đã chọn đúng sản phẩm
  - summary card theo `Tồn đầu kỳ`, `Tổng nhập`, `Tổng xuất`, `Tồn cuối kỳ`, `Tồn hệ thống`, `Chênh lệch`
  - khối trạng thái `OK/Cảnh báo`
  - list card chi tiết từng biến động
- nguyên tắc UI:
  - mobile-first, không dùng bảng rộng làm layout chính trên điện thoại
  - trên mobile, bộ lọc phải là card gọn; summary và movement đều hiển thị dạng card không tràn ngang
  - `Sản phẩm` là field bắt buộc; khi chưa chọn phải hiện message hướng dẫn rõ
  - danh sách mặc định hiện giao dịch mới hơn trước theo `Ngày giảm dần`, nhưng phải có option đổi sang `Ngày tăng dần`
  - `Tồn sau giao dịch` vẫn bám chuỗi tính toán ổn định theo `ngày -> created_at -> id` để user rà từng bước khi cần
  - chuỗi tính running balance nội bộ vẫn đi theo `ngày -> created_at -> id` để `Tồn sau giao dịch` ổn định dù list đang hiển thị tăng dần hay giảm dần
  - CTA `Phiếu DC` không sửa lịch sử cũ; nó chỉ mở flow tạo chứng từ điều chỉnh tồn mới với sản phẩm đã chọn sẵn
  - mỗi dòng phải có tối thiểu `Ngày`, `Loại`, `Số lượng +/-`, `Tồn sau giao dịch`, `Mã phiếu/link`, `Khách/NCC`, `Ghi chú`, `Người xử lý`, `Tạo lúc/Cập nhật`
  - màn chỉ đọc dữ liệu; không cho sửa hoặc xóa trực tiếp từ đây

### `create-order` - Tạo đơn xuất hàng

- mục tiêu:
  - chọn khách
  - thêm mặt hàng vào giỏ
  - chọn đơn vị tính (cơ sở / quy đổi) và chỉnh số lượng/giá bán
  - chốt đơn
- thành phần chính:
  - khu chọn khách
  - card `Xử lý nhanh xuất hàng`
  - danh sách chọn hàng
  - giỏ hiện hành
  - search sản phẩm trong bán hàng
- nguyên tắc UI:
  - khu chọn khách phải có cả `Mở giỏ hàng` và `Tạo đơn mới`; `Tạo đơn mới` là action tách draft trắng khỏi đơn/preview hiện tại, không phải alias của mở lại giỏ cũ
  - khu chọn khách phải có thêm ô `Ghi chú phiếu xuất` để user nhập nhanh yêu cầu riêng cho toàn phiếu ngay từ màn tạo đơn
  - nút `...` luôn hiện trên card sản phẩm để toggle detail
  - hàng đã chọn được gom lên trên dưới dạng card trong khối `Giỏ hiện hành`
  - hàng đã chọn mặc định ẩn khỏi danh sách dưới để tránh sót; riêng dòng mà user chủ động bấm `...` thì được giữ lại ở danh sách dưới trong lúc thao tác
  - khối `Giỏ hiện hành` hiển thị card gọn mặc định chỉ 2 dòng; bấm `...` trên từng card để mở detail input trực tiếp đơn vị tính, số lượng và giá bán
  - Issue 133 bổ sung: trong panel đơn mở rộng, thứ tự là thông tin đơn/metadata → các dòng hàng chỉnh sửa → nhóm nút chuyển trạng thái. Giữ nguyên DOM của editor khi render lại để không mất listener hoặc tạo trùng ID. Trên editor sản phẩm phụ, nhập số lượng chỉ thay đổi form; nút `Lưu` mới ghi dòng qua API riêng.
  - Issue 133: đổi đơn vị liên tiếp sử dụng hệ số hiện hành của ô nhập và lượng cơ sở chưa làm tròn; lưu/mở lại dòng phải giữ snapshot đơn vị. Quy tắc này áp dụng cho cả giỏ xuất và phiếu nhập.
  - **Dropdown chọn Đơn vị tính**: Trên từng dòng hàng trong giỏ, cho phép chọn giữa Đơn vị cơ sở và các Đơn vị quy đổi đã cấu hình cho sản phẩm đó (mặc định chọn `Đơn vị bán mặc định`). Khi người dùng đổi đơn vị, UI tự động quy đổi lại số lượng và tự động cập nhật đơn giá theo bảng giá của đơn vị mới. Thành tiền = số lượng hiển thị theo đơn vị đang chọn × đơn giá của đơn vị đó; tồn kho vẫn dùng số lượng cơ sở. Khi In hoặc Copy text phiếu, số lượng hiển thị theo đơn vị đã chọn kèm số lượng cơ sở nếu khác đơn vị cơ sở và không phải đơn vị trọng lượng, thành tiền tính theo số lượng đơn vị × giá 1 đơn vị.
  - card `Xử lý nhanh xuất hàng` phải nằm ngay trong màn `create-order`, mobile-first, cho nhập `khách / ngày xuất / ghi chú / mặt hàng`, chọn `Đã xuất hàng` hoặc `Chỉ chốt đơn`, có checkbox `Đã thanh toán luôn`; sau khi lưu phải khóa form ở trạng thái `Đã tạo phiếu` và hiện summary với CTA `Tiếp tục xuất nhanh / Xem phiếu / Về danh sách` để tránh tạo trùng
  - action `Giá chung` trong editor giá bán phải hiện message confirm trước khi cập nhật giá bán mặc định của mặt hàng để tránh bấm nhầm trên mobile
  - với mọi chỗ đang sửa giá bán theo mặt hàng, nếu `giá xuất < giá nhập` của 1 mặt hàng thì phải hiện message cảnh báo ngay tại editor; ở chỗ chỉ xem thì chỉ gắn nhãn cảnh báo ngắn
  - khối `Giỏ hiện hành` và detail đơn phải hiển thị `Tạm tính / Giảm KM / Cần thanh toán`; hỗ trợ giảm giá khuyến mại cấp toàn phiếu lẫn giảm giá riêng theo từng dòng sản phẩm
  - `Detail` của phiếu xuất phải hiện thêm `Ghi chú` trong metadata; detail luôn cho phép sửa và lưu lại ghi chú này ở mọi trạng thái
  - nếu `Cần thanh toán` thấp hơn tổng `giá nhập mặc định` của các dòng hàng, panel phải hiện cảnh báo ngắn và trước `Chốt đơn`/`Xuất hàng` phải hỏi xác nhận thêm
  - từ màn `orders`, user có thể tick nhiều phiếu `draft/committed` cùng khách để mở preview `gộp đơn`; nếu khác khách thì giữ nguyên list và báo lỗi thân thiện
  - khối `Giỏ hiện hành` có thêm button `Detail` để bung metadata phiếu xuất mà không chuyển màn
  - phiếu xuất được phép `In` từ lúc còn `Nháp` cho tới `Đã thanh toán`
  - detail đơn phải có thêm `Địa chỉ giao`; field này là snapshot riêng của đơn và cho sửa tới trước khi `Đã xuất hàng`
  - không dùng cụm nút tăng giảm nhanh trong `Giỏ hiện hành` để tránh rối trên mobile
  - sau khi đơn đã `Chốt đơn`, app khóa khách hàng nhưng vẫn cho sửa dòng hàng, địa chỉ giao, `Ghi chú phiếu xuất` và `Giảm giá khuyến mại`
  - sau khi đơn đã `Đã xuất hàng` nhưng chưa `Đã thanh toán`, user thông thường chỉ sửa `Giảm giá khuyến mại` và `Ghi chú phiếu xuất`; Master Admin có action `Sửa Admin` để thêm/xóa/thay mặt hàng hoặc sửa số lượng/giá, kèm lý do và xác nhận; khách hàng không đổi được
  - khi mở đơn mới cho khách đang có đơn `Chốt đơn`, panel phải hiện lựa chọn `Mở đơn đã chốt` hoặc `Tạo đơn mới`
  - khi user chủ động bấm `Tạo đơn mới`, UI phải hỏi confirm nếu form hiện tại đang có dữ liệu hoặc đang ở preview đơn cũ, rồi reset toàn bộ editor về một draft trắng riêng; không reuse draft cũ và không tự gộp vào preview đang mở
  - khi chốt đơn, hệ thống được phép tính thêm phần hàng đã nằm trong phiếu nhập `Đã đặt`; chỉ khi phần thiếu còn lại chưa được `Đã đặt` cover đủ thì app mới báo trước khi tạo/cập nhật phiếu nhập
  - nếu phần thiếu mới đang nằm ở phiếu nhập `Nháp` hoặc phiếu mở chưa đặt đủ thì app chỉ mở lại phiếu liên quan sau khi user xác nhận cần chỉnh
  - khi hệ thống đang ở Batch procurement mode, shortage không được auto-create phiếu nhập theo từng cart mà phải chuyển sang màn `procurement-planner`
  - khi kỳ gom nhập còn active lock, màn này phải hiện cảnh báo cho biết đơn thiếu hàng sẽ được đẩy sang planner batch

### `bulk-orders` - Tạo nhiều đơn / Xuất nhanh

- mục tiêu:
  - thêm nhiều khách trong một màn
  - mỗi khách có nhiều mặt hàng riêng
  - lưu nháp hàng loạt hoặc chốt các đơn hợp lệ
- thành phần chính:
  - ô thêm khách nhanh
  - list card theo khách
  - item picker sản phẩm
  - khối `Yêu cầu xuất nhanh` hiển thị request gần đây và action `Approve/Reject/Xóa/Xử lý`
  - popup `Lịch sử` dùng chung cho request và detail đơn
  - thanh kết quả batch
  - footer action cố định
- nguyên tắc UI:
  - ưu tiên mobile-first, dùng card theo khách; không dùng bảng nhiều cột làm giao diện chính
  - mỗi card phải hiển thị ngắn gọn `khách`, `tổng món`, `cần thanh toán`, `địa chỉ giao`, `trạng thái kiểm tra`
  - action trực tiếp trên card chỉ giữ các thao tác gọn như `Sửa`, `Thêm hàng`, `Xóa khách`
  - cuối màn chỉ có đúng 2 CTA chính: `Lưu nháp` và `Chốt đơn hợp lệ`
  - `Lưu nháp` chỉ tạo/cập nhật cart `draft`; không giữ hàng, không trừ kho và không nhảy thẳng sang `completed`
  - card lưu/chốt thành công vẫn phải ở lại trên màn để user sửa tiếp; nếu card đã gắn với cart `draft/committed` có sẵn thì lần lưu/chốt tiếp theo phải cập nhật đúng cart đó, không tạo bản sao
  - `Chốt đơn hợp lệ` phải kiểm từng khách theo đúng rule availability của bước `Chốt đơn` hiện tại; đơn đủ điều kiện sang `committed`, đơn lỗi giữ nguyên ở màn để user sửa tiếp
  - nếu user đang sửa card đã `committed`, thao tác lưu tiếp không được làm hạ trạng thái về `draft`; chỉ cập nhật địa chỉ giao, giảm giá và dòng hàng theo rule đơn đã chốt
  - nếu `Chốt đơn hợp lệ` fail vì thiếu hàng, khối `Kết quả gần nhất` phải có CTA chuyển nhanh sang luồng xử lý nhập cho các đơn vừa fail; CTA này mở `Nhập hàng` trong daily mode và mở `Xử lý nhập thiếu` nếu batch lock procurement đang active
  - khi login bật và user không có `order_batch_manage`, 2 CTA cuối màn phải đổi nghĩa thành `gửi request chờ duyệt`; request card phải hiện rõ `người tạo`, `trạng thái`, `số đơn`, `lý do reject` nếu có và warning trùng request active
  - user có `order_batch_manage` hoặc `Master Admin` phải thấy badge pending ngay từ menu và có action `Approve/Reject`; request còn `pending_approval` phải có thêm `Xóa` cho owner hoặc user quản lý; owner của request đã `approved` cũng phải thấy nút `Xử lý`
  - request card và detail đơn phải có nút `Lịch sử`; popup audit hiển thị mới nhất trước, tối thiểu có `thời gian`, `user`, `hành động`, `trạng thái trước/sau`, `ghi chú`
  - lỗi phải hiển thị được theo từng khách và từng sản phẩm, ví dụ `Thiếu ...: cần ..., còn ...`
  - nếu khách đã có đơn nháp trên server, card phải cho user chọn `dồn vào nháp hiện có` hoặc `tạo nháp mới riêng`
  - import Excel nếu có chỉ là action phụ; dữ liệu sau import vẫn phải đổ về list card để user review/sửa trước khi lưu hoặc chốt

### `orders` - Quản lý đơn hàng

- đơn mới/đơn nháp được khách bổ sung từ web public được phát hiện qua đồng bộ state hiện có; chuông header báo số đơn chưa xem và dẫn thẳng tới màn này

- mục tiêu:
  - xem đơn nháp và đơn đã chốt
  - theo dõi đơn đã xuất hàng
  - cập nhật thanh toán
- thành phần chính:
  - search đơn hàng + bộ lọc nguồn đơn (`Tất cả nguồn / Đơn online / Đơn hệ thống`)
  - filter hiện đơn lưu trữ / đã hủy / đã thanh toán
  - danh sách order card (mỗi card hiển thị nhãn nguồn `Online` hoặc `Hệ thống` cạnh tên khách hàng)
  - detail panel có nút `Lịch sử` và dòng `Nguồn đơn`
- nguyên tắc UI:
  - checkbox `Hiện đơn đã thanh toán` phải hoạt động độc lập; user không cần bật thêm `Hiện đơn lưu trữ` mới xem được đơn đã thu tiền
  - đơn đã hủy mặc định ẩn để list gọn hơn; user chỉ bật lại khi cần tra cứu
  - list đơn là trung tâm; detail của đơn mở ở panel riêng khi user chọn card, có nút `Previous / Next` để đi theo đúng danh sách đang lọc và có nút `Đóng` để ẩn panel
  - đơn `draft` có nút `Chốt đơn` nhanh ngay trên card trên tablet/PC
  - đơn `committed` có nút `Xuất hàng` nhanh ngay trên card trên tablet/PC
  - list đơn có thêm nút `In` cho các phiếu chưa thanh toán; riêng phiếu đã thanh toán chỉ giữ `In` trong phần detail để list gọn hơn
  - nút `Bill Zalo` trên card đơn và trong `Detail` mở modal xem trước mẫu hóa đơn text để copy gửi khách qua Zalo
  - card đơn có button `Detail` để mở panel detail; trong panel này metadata hiện đầy đủ, còn danh sách mặt hàng mặc định thu gọn và chỉ mở ra khi user cần xem
  - khi đi từ màn `customers`, list có thể tự lọc đúng theo `customerId`; nếu chỉ còn 1 phiếu phù hợp thì detail của phiếu đó phải tự mở kể cả với đơn `Đã xuất hàng` hoặc `Đã thanh toán`
  - card đơn `committed` có thể hiện thêm input `Địa chỉ giao` và `Giảm giá khuyến mại` trong detail
  - card/detail của đơn `draft/committed` nên giữ cảnh báo rõ khi `Cần thanh toán` đang thấp hơn tổng `giá nhập mặc định`
  - thanh chọn nhiều phiếu ở list đơn có thêm nút `Chốt đơn`; action này xử lý loạt đơn `draft` hợp lệ và giữ nguyên các phiếu lỗi để user rà lại
  - preview `gộp đơn` của phiếu xuất tái sử dụng màn `create-order`: chọn một phiếu làm đích, hiển thị danh sách phiếu sẽ nhập vào, cho `Thực hiện gộp` hoặc `Hủy`
  - card đơn `completed` chưa thanh toán chỉ còn hiện input `Giảm giá khuyến mại` trong detail
  - card đơn `completed` hoặc `paid` có action `Xuất lại` để tạo nhanh một đơn nháp mới với cùng khách, địa chỉ giao, giảm giá và danh sách dòng hàng của phiếu đã chọn; nếu khách đã có đơn `draft` thì UI phải hỏi có dồn thêm vào đơn nháp hiện có hay tạo nháp mới riêng
  - ngoài action nhanh `Đã thanh toán` trong detail, các đơn `completed/paid` còn phải hiện đúng ở màn `payments` để user mới theo dõi công nợ dễ hơn
  - card/detail của đơn `completed/paid` có thêm action `Yêu cầu hủy`; UI bắt buộc nhập lý do, hiển thị trạng thái `chờ duyệt / bị từ chối / đã xử lý`, và nếu user có quyền `document_cancel_approve` thì phải có CTA `Duyệt / Từ chối` ngay trong detail
  - action `Trả hàng` chỉ hiện trong detail của đơn `completed`; không đặt form hay button trả hàng độc lập ở ngoài list để tránh bấm nhầm
  - trên mobile, `Chốt đơn`, `Xuất hàng` và các action phụ vẫn nằm trong khối detail mở rộng để tránh quá tải nút trực tiếp
  - các nút đổi trạng thái hoặc xóa phiếu như `Chốt đơn`, `Đã thanh toán`, `Hủy`, `Xóa` phải hiện message confirm trước khi app cập nhật; riêng thao tác `Xuất hàng` sẽ mở modal xác nhận kèm input chọn ngày xuất hàng (mặc định hôm nay YYYY-MM-DD) để lưu chính xác ngày xuất kho thực tế
  - khi kỳ gom nhập còn active lock, màn này phải hiện cảnh báo cho biết các case thiếu hàng sẽ được xử lý tập trung ở planner batch

### `customers` - Quản lý khách hàng

- mục tiêu:
  - quản lý danh bạ khách
  - mở nhanh giỏ hàng cho khách
- thành phần chính:
  - search khách hàng
  - danh sách khách kèm Avatar và link Zalo chat nhanh
  - form tạo/sửa gồm: Tên khách hàng, Số liên lạc, Địa chỉ ship, Link Zalo (tự đồng bộ từ SĐT, có thể sửa), Link Avatar (kèm preview ảnh), Zalo ID (chỉ đọc), Nhóm Zalo (Chi nhánh)
- nguyên tắc UI:
  - trên mobile, card khách giữ gọn, hiển thị ảnh đại diện và link Zalo chat nhanh
  - dòng cuối của card mobile ưu tiên `số liên lạc` và các action ngắn cùng hàng để thấy được nhiều khách hơn
  - detail của khách mở ở panel riêng khi user chọn card; panel này hiện đủ liên hệ/ship/Zalo (link bấm mở chat), ảnh Avatar, Zalo ID (nếu có), có `Previous / Next` theo danh sách đang lọc và có nút `Đóng`
  - badge `giỏ chờ` hoặc `đơn` trên card là link nội bộ sang màn `orders`; nếu chỉ có 1 phiếu liên quan thì app mở thẳng detail phiếu đó

### `products` - Quản lý sản phẩm

- mục tiêu:
  - sửa nhanh danh mục và giá
  - thêm mới sản phẩm
  - cấu hình Đơn vị cơ sở, Đơn vị mặc định (bán/nhập) và danh sách Quy đổi đơn vị
  - xem lịch sử sản phẩm
- thành phần chính:
  - search sản phẩm
  - danh sách edit inline
  - khối `Thêm sản phẩm` / `Sửa chi tiết`
  - khối `Quy đổi đơn vị`: bảng cấu hình các đơn vị quy đổi (Đơn vị, Hệ số quy đổi ra đơn vị gốc, Giá bán, Giá nhập, Nút xóa/thêm)
  - các trường chọn `Đơn vị bán mặc định` và `Đơn vị nhập mặc định`
  - khối `Lịch sử sản phẩm`
  - filter audit theo actor/date
  - card lịch sử ghi rõ field thay đổi, giá trị cũ/mới, actor và thời gian
  - field `Hạn dùng (ngày)` và `Bảo quản (ngày)` để làm metadata fallback cho sort hạn còn lại khi lô chưa có HSD thật
  - khi sửa giá nhập/giá bán mặc định, nếu `giá nhập < 1.000đ` hoặc `giá xuất < giá nhập` cho 1 mặt hàng thì phải hiện message cảnh báo ngay tại vùng edit; ở list/view chỉ gắn nhãn cảnh báo ngắn
  - **Nút & Modal Chuyển đổi đơn vị chính (Dành cho Admin)**:
    - Button `Đổi ĐV chính` trên từng card sản phẩm (chỉ hiển thị khi đăng nhập với quyền Admin) và button `Đổi đơn vị chính (Admin)` trong form sửa chi tiết sản phẩm.
    - Modal `#changeBaseUnitModal` hiển thị thông tin sản phẩm: Tên sản phẩm, Đơn vị chính hiện tại, Tồn kho hiện tại, Giá nhập/Giá bán gốc, Tổng giá trị tồn kho.
    - Input nhập tên Đơn vị chính mới kèm datalist gợi ý (`kg`, `lạng`, `gói`, `hộp`, `chai`, `chiếc`...).
    - Radio lựa chọn hướng quy đổi linh hoạt hai chiều: $1\ \text{cũ} = K\ \text{mới}$ hoặc $1\ \text{mới} = K\ \text{cũ}$, cùng input nhập tỷ lệ $K > 0$.
    - Checkbox tùy chọn đưa đơn vị cũ vào bảng quy đổi đơn vị phụ (mặc định bật).
    - Khối xem trước trực quan (Live preview) tự động tính toán lại và hiển thị: Tồn kho mới, Giá nhập mới, Giá bán mới, Ngưỡng cảnh báo mới và Tổng giá trị tồn kho bảo toàn.
    - Các nút hành động: `Hủy` và `Xác nhận chuyển đổi đơn vị`.

### `purchases` - Quản lý nhập hàng

- mục tiêu:
  - lập phiếu nhập
  - theo dõi trạng thái đặt/nhập kho/thanh toán
- thành phần chính:
  - search phiếu nhập
  - card `Xử lý nhanh nhập hàng`
  - gợi ý nhập
  - phiếu nhập hiện hành (chọn đơn vị nhập, tự động tính lại số lượng và đơn giá nhập khi đổi đơn vị)
  - danh sách phiếu
  - filter hiện phiếu đã hủy / đã thanh toán
  - nút `+ NCC mới`
- nguyên tắc UI:
  - phiếu đã hủy mặc định ẩn để list gọn hơn; user chỉ bật lại khi cần tra cứu
  - khi user chọn một phiếu trong danh sách, panel phiếu nhập hiện hành đóng vai trò detail panel riêng: có `Previous / Next`, `Đóng`, metadata đầy đủ và danh sách dòng hàng hiện trọn vẹn
  - ngay trên từng card gợi ý nhập phải có ô `SL` để đổi nhanh số lượng trước khi bấm `+ Phiếu`
  - card `Xử lý nhanh nhập hàng` phải nằm ngay trong màn `purchases`, mobile-first, cho chọn NCC từ danh sách dropdown (kèm tùy chọn thêm mới) / ngày nhập / ghi chú / mặt hàng, chọn `Đã nhập hàng` hoặc `Chỉ đặt hàng`, có checkbox `Đã thanh toán luôn`; sau khi lưu phải khóa form ở trạng thái `Đã tạo phiếu` và hiện summary với CTA `Tiếp tục nhập nhanh / Xem phiếu / Về danh sách` để tránh tạo trùng
  - hàng đã thêm vào phiếu được gom lên tóm tắt phía trên
  - hàng đã thêm ẩn khỏi danh sách gợi ý phía dưới
  - **Dropdown chọn Đơn vị nhập**: Trên từng dòng nhập hàng, cho phép chuyển đổi giữa Đơn vị cơ sở và các Đơn vị quy đổi (mặc định chọn `Đơn vị nhập mặc định`). Khi đổi đơn vị, UI tự động tính lại số lượng để bảo toàn lượng hàng nhập cơ sở và tự động điền đơn giá nhập theo đơn vị đó. Thành tiền = số lượng theo đơn vị nhập đang chọn × giá nhập của đơn vị đó; tồn kho và giá vốn lô được quy về đơn vị cơ sở. Khi In hoặc Copy text phiếu, số lượng hiển thị theo đơn vị nhập đã chọn kèm số lượng cơ sở nếu khác đơn vị cơ sở và không phải đơn vị trọng lượng; khi copy text có lựa chọn kèm giá nhập & tính tiền như phiếu xuất.
  - action `Giá chung` trong editor giá nhập phải hiện message confirm trước khi cập nhật giá nhập mặc định của mặt hàng
  - với mọi chỗ đang sửa giá nhập theo mặt hàng, nếu `giá nhập < 1.000đ` thì phải hiện message cảnh báo ngay tại editor; ở chỗ chỉ xem thì chỉ gắn nhãn cảnh báo ngắn
  - phiếu nhập hiện hành phải hiển thị `Tạm tính / Giảm KM / Cần thanh toán`; hỗ trợ giảm giá khuyến mại cấp toàn phiếu lẫn giảm giá riêng theo từng dòng sản phẩm để đối chiếu số tiền thực trả NCC
  - mỗi dòng nhập cần có input `Mã lô` và phần nhập HSD hỗ trợ 2 mode: nhập trực tiếp `Hạn dùng` hoặc nhập gián tiếp `Ngày sản xuất`; mode mặc định là nhập trực tiếp HSD, còn mode gián tiếp sẽ tự tính `HSD = NSX + thời gian bảo quản`
  - metadata phiếu nhập được bung/thu gọn bằng button `Detail` thay vì badge tĩnh để phần đầu phiếu gọn hơn
  - phiếu nhập được phép `In` từ lúc còn `Nháp` cho tới `Đã thanh toán`; ở list chỉ hiện nút `In` tới trước khi phiếu đã thanh toán, còn phiếu đã thanh toán thì in lại từ detail
  - nếu phiếu nhập sinh ra từ một đơn đang thiếu hàng, phần metadata `Detail` phải hiện nguồn đơn thiếu riêng; không dùng ô ghi chú để nhét sẵn nội dung này
  - nếu shortage từ màn xuất hàng đã được cover bởi phiếu `draft/ordered` hiện có, màn nhập hàng chỉ mở lại phiếu liên quan khi user xác nhận; không tự tạo thêm phiếu trùng
  - nếu khi chọn mặt hàng vào phiếu mà mặt hàng đó đang nằm ở phiếu `draft/ordered` của NCC khác, UI phải hiện cảnh báo và cho user chọn mở danh sách các phiếu liên quan để review; từ danh sách này user có thể mở từng phiếu để dồn lại về một NCC hoặc giữ nguyên hiện trạng
  - mỗi nhà cung cấp chỉ giữ tối đa 1 phiếu `draft`; nếu user chọn lại đúng NCC đã có nháp thì màn nhập hàng phải mở lại phiếu đó để nhập tiếp, còn nếu chọn NCC khác thì phải giữ nguyên phiếu cũ và mở nháp riêng cho NCC mới
  - khi phiếu `draft` chưa có NCC, thêm mặt hàng vào phiếu được phép tự chọn NCC nếu lịch sử nhập thực tế của mặt hàng chỉ có 1 NCC; nếu có nhiều NCC thì dropdown chọn NCC phải ưu tiên NCC có tổng số lượng/số lần nhập mặt hàng đó cao hơn
  - nếu sau khi review mà một mặt hàng vẫn còn đang nằm ở nhiều NCC mở khác nhau thì UI chỉ cần giữ cảnh báo ngắn cho user biết tình trạng hiện tại, không bắt buộc phải chặn tiếp
  - phiếu `draft` đang trống vẫn phải cho `Xóa phiếu` ngay trên UI dù chưa persist xuống DB
  - nút `Nhập kho` chỉ hiện khi phiếu đã ở trạng thái `Đã đặt`; phiếu `Nháp` vẫn còn chỉnh sửa được nhưng chưa cho nhập kho
  - khi Batch procurement mode đang bật, chỉ người giữ khóa batch hoặc `Master Admin` mới được tạo mới, sửa cấu trúc, đổi NCC, đổi giảm giá, hủy hoặc xóa phiếu `Nháp/Đã đặt`; user khác chỉ được tiếp tục `Nhập kho` với phiếu không phải batch đã `Đã đặt` trước lúc batch hiện tại bắt đầu, rồi đi tiếp `Đã thanh toán`
  - màn này phải có cảnh báo active lock riêng để user biết ai đang giữ batch mode và vì sao phiếu `Nháp/Đã đặt` đang bị siết quyền
  - nếu chưa có `Nhà cung cấp`, button `Đã đặt hàng` và `Nhập kho` phải bị khóa; UI cần hiện cảnh báo ngắn để user biết thiếu dữ liệu gì
  - dropdown chọn NCC và nút `+ NCC mới` chỉ bật khi phiếu đang là `Nháp`; từ `Đã đặt` trở đi phải disable trên cả desktop và mobile
  - thanh chọn nhiều phiếu ở list nhập hàng có thêm nút `Đặt hàng`; action này chuyển nhanh các phiếu `draft` hợp lệ sang `ordered` và giữ nguyên phiếu lỗi để user xử lý tiếp
  - list phiếu nhập cho phép tick nhiều phiếu `draft/ordered` cùng NCC để mở preview `gộp đơn`; nếu khác NCC thì app báo lỗi và không điều hướng
  - khi phiếu còn `Nháp`, chọn NCC từ dropdown danh bạ hoặc bấm nút `+ NCC mới` để sang form tạo mới NCC, lưu xong quay lại chọn ngay
  - nếu bỏ trống `Mã lô`, app tự sinh batch code khi nhập kho; nếu bỏ trống `Hạn dùng`, app có thể fallback sang HSD tự tính `ngày nhập kho + thời gian bảo quản` để FEFO vẫn có mốc hạn
  - sau khi phiếu đã `Đã nhập kho` nhưng chưa `Đã thanh toán`, user thông thường chỉ sửa `Ghi chú`, `Giảm giá khuyến mại` và metadata HSD/NSX; Master Admin có action `Sửa Admin` để thêm/xóa/thay mặt hàng hoặc sửa số lượng/giá, kèm lý do và xác nhận; NCC không đổi được
  - phiếu `received/paid` có action `Nhập lại` để tạo nhanh phiếu nháp mới với cùng NCC, ghi chú, giảm giá và các dòng hàng; nếu NCC đó đã có phiếu `draft` thì app dồn thêm vào phiếu nháp hiện có thay vì tạo draft thứ hai
  - phiếu `received/paid` có thêm action `Yêu cầu hủy`; UI bắt buộc nhập lý do, hiển thị trạng thái request hủy và cho user có quyền `document_cancel_approve` duyệt/từ chối ngay trong detail
  - preview `gộp đơn` của phiếu nhập tái sử dụng panel chi tiết hiện hành, giữ lại phiếu ưu tiên `ordered` trước `draft`, rồi mới xét phiếu đang mở và thời điểm cập nhật
  - khi `Nhập lại`, metadata theo lô như `Mã lô`, `Hạn dùng`, `Ngày sản xuất` phải được reset về trống để user nhập lại theo lô hàng mới
  - ngoài action nhanh `Đã thanh toán` ở màn nhập hàng, các phiếu `received/paid` còn phải xuất hiện đúng ở màn `payments` để user mới rà nhóm phiếu cần trả tiền riêng
  - action `Trả NCC` chỉ hiện trong detail của phiếu `received/paid`; không đặt form hay button trả NCC độc lập ở ngoài list để tránh nhầm với thao tác mở phiếu nhập
  - các nút đổi trạng thái hoặc xóa phiếu như `Đã đặt hàng`, `Đã thanh toán`, `Hủy phiếu`, `Xóa phiếu` phải hiện message confirm trước khi app cập nhật; riêng thao tác `Nhập kho` sẽ mở modal xác nhận kèm input chọn ngày nhập hàng (mặc định hôm nay YYYY-MM-DD) để lưu chính xác ngày nhập kho thực tế
- tài liệu detail:
  - [PHIEU_DISPLAY_DESIGN.md](PHIEU_DISPLAY_DESIGN.md)

### `payments` - Quản lý thanh toán

- mục tiêu:
  - gom các phiếu xuất/phiếu nhập đã tới bước thanh toán vào một chỗ dễ rà
  - giúp user mới biết phiếu nào còn nợ, phiếu nào đã thu/đã trả
  - cập nhật nhanh thông tin thanh toán mà không phải mở Excel theo dõi ngoài app
- thành phần chính:
  - tab `Khách hàng` và `Nhà cung cấp`
  - search theo mã phiếu / tên khách / tên NCC
  - filter kết hợp theo trạng thái (`Chưa thanh toán / Đã thanh toán / Tất cả`), phương thức thanh toán và khoảng ngày (`Từ ngày` – `Đến ngày`)
  - summary cards & khối `Tổng hợp công nợ` theo Khách hàng / Nhà cung cấp
  - danh sách phiếu dạng card
  - panel detail thanh toán
- nguyên tắc UI:
  - ưu tiên list gọn, highlight phiếu `Chưa thanh toán` trước
  - user chỉ cần bấm vào một card để thấy ngay `ngày thanh toán`, `phương thức`, `ghi chú`, ô nhập `Thanh toán từng phần` (`paid_amount`) và nút `Đánh dấu đã thanh toán`
  - giữ ngôn ngữ đơn giản như `Còn nợ`, `Đã thanh toán`, `Đã trả một phần`; tránh thuật ngữ kế toán khó
  - phải có nút `Mở phiếu gốc` để quay lại đúng màn `orders` hoặc `purchases` mà vẫn giữ trải nghiệm mobile đơn giản
  - tab `Khách hàng` chỉ lấy đơn `completed/paid`; tab `Nhà cung cấp` chỉ lấy phiếu nhập `received/paid`

### `procurement-planner` - Xử lý nhập thiếu

- mục tiêu:
  - gom nhu cầu nhập thiếu từ đơn nháp và đơn đã chốt
  - cho một người giữ khóa batch tạo phiếu nhập theo mặt hàng
  - tránh tách cùng một sản phẩm thiếu ra nhiều phiếu nhập mở
- thành phần chính:
  - panel trạng thái Daily/Batch mode và người giữ khóa
  - nút `Làm mới`, `Tạo phiếu đã chọn`, `Review phiếu`, `Bắt đầu kỳ gom`, `Kết thúc kỳ gom`
  - danh sách mặt hàng thiếu theo tồn, nhu cầu đơn chốt, nhu cầu đơn nháp, chờ nhập, cần nhập và dự kiến sau nhập
  - khối phụ `Chọn thêm sản phẩm khác` dạng collapse cho batch owner tick chọn nhanh các dòng ngoài nhu cầu đơn
  - review panel detail phiếu nhập batch với nút `Trước / Sau`
- nguyên tắc UI:
  - Daily mode vẫn ưu tiên flow nhanh theo đơn ở màn `purchases`
  - Batch mode chỉ cho user có quyền quản lý batch tạo phiếu nhập từ planner
  - trước khi acquire lock batch, backend phải audit nhanh conflict phiếu nhập mở theo sản phẩm và chặn vào batch nếu còn cover trùng
  - khi bị chặn bởi conflict đầu kỳ gom, màn planner phải hiện ngay danh sách sản phẩm và các phiếu nhập mở liên quan để user bấm mở xử lý
- khi Batch mode đang bật, màn `purchases` phải bị khóa phần tạo/sửa cấu trúc phiếu `Nháp/Đã đặt` cho user không giữ khóa để tránh bypass planner
- nếu owner rời `procurement-planner`, `purchases` hoặc `suppliers` sang màn ngoài flow khi batch còn active, UI phải hỏi có muốn `Kết thúc kỳ gom` ngay hay không; nếu user không kết thúc batch thì phải hỏi tiếp để chọn `ở lại` hoặc `đi tiếp mà vẫn giữ batch mode`
- list shortage chính chỉ render các dòng còn `Cần nhập > 0`; các dòng planner đang theo dõi nhưng đã về `Cần nhập = 0` không lặp lại ở block shortage
- mỗi dòng mặc định chưa tick; chỉ khi tick mới hiện NCC, số lượng và cảnh báo sau nhập
- trên tablet/desktop hiện thêm input `Giá nhập` và `Giảm KM` để tận dụng không gian rộng hơn
- khối `Chọn thêm sản phẩm khác` chỉ hiện khi đang ở Batch mode và user là lock owner hoặc `Master Admin`
- khối extra phải có ô lọc nhanh và 2 nhóm: sản phẩm planner đang theo dõi nhưng hiện `Cần nhập = 0`, rồi tới các sản phẩm active còn lại ngoài planner
  - extra rows phải tách khỏi list shortage chính, có badge `Ngoài nhu cầu đơn`, không dùng lại các cột `Cần nhập / Dự kiến sau nhập`
  - các dòng chọn cùng NCC phải gom vào cùng một phiếu nhập batch draft
  - planner có thể hiện thêm khối `Phiếu liên quan có thể gộp`; khối này chỉ cho gộp cùng loại phiếu, nghĩa là toàn bộ là phiếu nhập cùng NCC hoặc toàn bộ là phiếu xuất cùng KH
  - extra rows vẫn được gom chung vào phiếu batch theo NCC với shortage rows, nhưng không tạo assignment shortage
  - nếu NCC chưa tồn tại trong danh bạ, dropdown cho phép chọn `+ Thêm NCC mới...` để chuyển sang màn `suppliers` tạo NCC mới rồi quay lại planner
  - nếu sản phẩm đã được gán vào một phiếu nhập batch mở, dòng planner phải hiện mã phiếu/NCC đang xử lý thay vì cho tạo trùng
  - cảnh báo `Sau nhập vẫn dưới ngưỡng` chỉ hiện sau khi dòng đã được tick và có số lượng dự kiến; đây là cảnh báo tồn kho, không phải lỗi chặn tạo phiếu
  - trên mobile, action phụ giữ trong card; không thêm quá nhiều nút trực tiếp vào header

### `suppliers` - Quản lý nhà cung cấp

- mục tiêu:
  - quản lý nguồn hàng
  - dùng lại trong phiếu nhập
- thành phần chính:
  - search NCC
  - danh sách NCC
  - form tạo/sửa thu gọn
- nguyên tắc UI:
  - khi kỳ gom nhập còn active lock, màn này phải hiện cảnh báo để user biết đang tạo/sửa NCC trong bối cảnh batch mode còn mở
  - detail của NCC mở ở panel riêng khi user chọn card; panel này hiện đủ liên hệ, ghi chú, số phiếu liên quan, có `Previous / Next` và `Đóng`

### `reports` - Báo cáo

- mục tiêu:
  - xem nhập/xuất, doanh thu, giá vốn, lãi gộp, chi phí vận hành và lãi ròng
  - xem forecast nhập hàng
- thành phần chính:
  - bộ lọc tháng hoặc khoảng ngày
  - summary cards (gồm thẻ `Chi phí vận hành` và `Lãi ròng`)
  - khối ghi nhận & danh sách `Chi phí vận hành` (ship, bao bì, khác)
  - trend chart/list
  - forecast list
  - chi tiết hoạt động sản phẩm
  - audit chứng từ
- tài liệu detail:
  - [PHIEU_DISPLAY_DESIGN.md](PHIEU_DISPLAY_DESIGN.md)

### `history` - Lịch sử & khôi phục

- mục tiêu:
  - xem đối tượng đã xóa mềm
  - khôi phục khi đủ điều kiện
- thành phần chính:
  - danh sách sản phẩm/khách/NCC đã xóa
  - cảnh báo ràng buộc trước khi restore

### `admin` - Master Admin

- mục tiêu:
  - quản trị dữ liệu master
  - backup/restore DB
  - rà soát và xử lý dữ liệu legacy đang dùng
- thành phần chính:
  - login panel
  - dropdown `Tài khoản nhanh` trong login panel, chỉ gồm 3 type cố định `Master Admin`, `Biz Manager`, `Normal User`
  - header session có tên user, dropdown `Chuyển quyền...` và nút `Logout`
  - export/import master
  - backup/restore database
  - khối `Kiểm tra gửi mail` tải cấu hình SMTP runtime khi mở màn, ghi rõ môi trường đã tải, cho phép tải lại nếu cần và hiển thị lỗi đăng nhập/quyền khi API từ chối; cho phép sửa và lưu host, cổng, tài khoản, mật khẩu, địa chỉ gửi/nhận, bảo mật và tiền tố tiêu đề; mật khẩu đã lưu không được trả về hoặc điền vào form
  - nút gửi email thử có trạng thái đang gửi/thành công/thất bại và chi tiết môi trường, máy chủ SMTP, bảo mật/cổng, người gửi, người nhận, thời điểm chạy
  - panel `Legacy Audit` gồm:
    - summary card số lượng anomaly
    - khối `fix an toàn`
    - khối `review thủ công`
    - action gắn `receipt_code`, gắn `đơn nguồn`, mở phiếu, hủy/xóa phiếu lỗi
- nguyên tắc UI:
  - chọn account nhanh chỉ hiển thị type quyền cố định trong dropdown; không gọi API lấy list user, không lộ username trong option label/value, không lưu hoặc tự điền password
  - khi switch sang nhóm quyền khác từ header, app phải logout phiên hiện tại và yêu cầu nhập lại password trước khi chuyển quyền
  - thao tác test mail yêu cầu xác nhận, chỉ gửi tới danh sách nhận đã lưu; mật khẩu để trống giữ giá trị hiện có, nhập mật khẩu mới để thay đổi

### `about` - About ứng dụng

- mục tiêu:
  - xem version chạy thực tế
  - đối chiếu khi support
- thành phần chính:
  - version/app info
  - điều hướng nhanh về các màn chính

## 3. Search nổi theo màn

Theo `FLOATING_SEARCH_CONFIG`, các màn có floating search chuyên biệt:

- `inventory`
- `create-order`
- `orders`
- `customers`
- `products`
- `purchases`
- `suppliers`

## 4. Điều hướng giữa màn

Các cặp điều hướng chính:

- `inventory` <-> `create-order`
- `inventory` <-> `purchases`
- `inventory` <-> `product-movements`
- `create-order` <-> `orders`
- `create-order` <-> `customers`
- `purchases` <-> `suppliers`
- `products` <-> `history`
- `admin` <-> `history`
- `about` <-> `inventory` / `reports` / `admin`

## 5. Quy ước layout quan trọng

- menu nổi và dock tìm kiếm có thể thu vào mép màn hình trên mobile
- các list dài dùng phân trang `Trước / Sau`
- action phụ nên gom vào `...` khi cần
- form quản trị đối tượng không nên che mất phần danh sách

## 6. Quy ước cập nhật tài liệu

- đổi common layout, điều hướng, field hiển thị dùng lại nhiều màn: cập nhật `SCREEN_DESIGN.md`
- đổi detail theo domain: cập nhật file design detail tương ứng và giữ liên kết từ file common sang file detail
- khi thêm tài liệu design detail mới, bổ sung link ngay trong mục `Sơ đồ tài liệu design`
