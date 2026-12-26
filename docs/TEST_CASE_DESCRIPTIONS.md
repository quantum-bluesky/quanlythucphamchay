# Test Case Descriptions

Tài liệu này mô tả ngắn gọn nội dung của từng mã test case đang được map trong [docs/TEST_CASE_INDEX.md](/D:/Quan/quanlythucphamchay/docs/TEST_CASE_INDEX.md).

Mục tiêu:

- tra nhanh ý nghĩa nghiệp vụ của từng mã test
- hỗ trợ người test chọn đúng case trước khi chạy
- giữ mô tả đồng bộ với bảng mapping và code test thực tế

Lưu ý:

- khi thêm, đổi hoặc xóa mã test trong `docs/TEST_CASE_INDEX.md`, phải cập nhật đồng thời tài liệu này
- mô tả nên bám theo title test và hành vi thực tế đang được assertion trong code

## Bảng mô tả test case

| STT | Mã test case | Mô tả Test Case |
| --- | --- | --- |
| 172 | `UT-AUTH-16` | API danh mục công khai trả `is_low_stock` đúng theo cùng ngưỡng tồn mà backend dùng cho màn Sản phẩm. |
| 173 | `IT-PUB-01` | Public ProductList nạp JS kèm cache-busting và hiển thị đúng bốn badge `Có sẵn / Sắp hết / Sắp về / Hết hàng`, trong đó hàng tồn bằng 0 vẫn ưu tiên trạng thái chờ nhập hoặc hết hàng. |
| 174 | `UT-AUTH-17` | API cập nhật sản phẩm lưu được `is_public=false`, trả lại đúng trạng thái và loại mặt hàng đó khỏi danh mục công khai. |
| 175 | `IT-PUB-02` | Form sửa chi tiết sản phẩm bỏ chọn và lưu được `Hiển thị trên Web (Public)`, sản phẩm biến mất khỏi API public, mở lại vẫn thấy checkbox tắt, sau đó bật lại thành công. |
| 176 | `IT-PUB-03` | Public ProductList xác định hàng có tồn kho nhỏ hơn đơn vị nhỏ nhất (theo bảng quy đổi hoặc đơn vị cơ sở) là hết hàng (hoặc sắp về nếu có hàng chờ nhập). |
| 177 | `UT-LUN-01` | Bộ chuyển đổi ngày âm lịch Việt Nam trả đúng ngày mùng 1 Tết cho các năm đã biết. |
| 178 | `UT-LUN-02` | Bộ chuyển đổi nhận diện đúng ngày đầu tháng 2 nhuận năm 2023 theo lịch Việt Nam. |
| 179 | `UT-LUN-03` | Bộ chuyển đổi từ chối dữ liệu đầu vào không phải `datetime.date`. |
| 180 | `IT-PUB-04` | Trang công khai hiện ngày âm lịch, lời nhắc đặt trước, và giữ nhắc nhở trong vùng nhìn thấy sau khi cuộn. |
| 181 | `IT-PUB-05` | API danh mục công khai trả ngày âm lịch, ngày mục tiêu mùng 1/15 và cờ hiển thị tương ứng số ngày còn lại. |
| 184 | `UT-LUN-04` | Bộ tính ngày mục tiêu tìm đúng số ngày tới mùng 1 hoặc 15 âm lịch, kể cả khi mục tiêu cách đúng 7 ngày. |
| 185 | `UT-LUN-05` | Bộ tính ngày mục tiêu trả 0 khi hôm nay là mùng 1/15 và từ chối input không phải ngày. |
| 186 | `IT-PUB-06` | Danh mục công khai ẩn dải nhắc ngày âm lịch khi còn 8 ngày tới mùng 1 hoặc 15. |
| 164 | `IT-UNIT-03` | Lưu riêng dòng đơn nháp không gửi collection hoặc đổi đơn lịch sử; server vẫn chặn đơn đã khóa; editor nằm trước nút trạng thái. |
| 165 | `UT-UNIT-01` | Ghi đúng dòng và audit, giữ nguyên đơn khác và tồn kho. |
| 166 | `UT-UNIT-02` | Sửa dòng đơn đã chốt; xung đột theo phiên bản đúng đơn, tôn trọng cấu hình conflict. |
| 167 | `UT-UNIT-03` | Chặn đơn khóa, sai dòng/đơn, đơn vị hoặc hệ số sai, giá/SL không hợp lệ, thiếu phiên bản và payload collection; rollback toàn bộ. |
| 168 | `UT-UNIT-04` | Giữ lượng cơ sở và snapshot đơn vị khi lưu, trả đúng SL cơ sở 4 chữ số. |
| 169 | `UT-UNIT-05` | Tổng tiền đơn bán dùng số lượng theo đơn vị đang chọn; lượng cơ sở vẫn giữ riêng. |
| 170 | `UT-UNIT-06` | Phiếu nhập tính tiền theo đơn vị chọn, cộng kho theo lượng cơ sở và quy giá vốn lô về cơ sở. |
| 171 | `UT-UNIT-07` | Xuất đơn tính tiền theo đơn vị chọn, trừ kho theo lượng cơ sở và lưu thành tiền giao dịch. |
| 162 | `IT-UNIT-01` | Giỏ xuất giữ số lượng khi đổi đơn vị lặp, tải lại, và tính thành tiền theo số lượng/giá đơn vị bán đang chọn. |
| 163 | `IT-UNIT-02` | Phiếu nhập giữ số lượng khi đổi đơn vị lặp, tải lại, và tính thành tiền theo số lượng/giá đơn vị nhập đang chọn. |
| 1 | `ACC-ABOUT-01` | Kiểm tra nút `Version` mở đúng màn `About` và hiển thị phiên bản app lấy từ backend. |
| 2 | `ACC-INV-01` | Kiểm tra shortcut ở màn tồn kho mở đúng luồng nhập hàng và tạo đơn xuất. |
| 3 | `ACC-INV-02` | Kiểm tra các màn tồn kho, nhập hàng, bán hàng và sản phẩm hoạt động ổn định khi điều hướng qua lại. |
| 4 | `ACC-SALE-01` | Kiểm tra chốt đơn hoàn chỉnh làm giảm tồn kho và ghi nhận đúng lịch sử đơn hàng. |
| 5 | `ACC-SALE-02` | Kiểm tra user thường khi chốt đơn sẽ vẫn chốt được nếu phần thiếu đã được cover bởi phiếu nhập `Đã đặt`, còn nếu chưa đặt đủ thì app mới báo trước để mở hoặc tạo phiếu nhập phù hợp. |
| 6 | `ACC-ORD-01` | Kiểm tra màn đơn hàng render ổn định và các thao tác chính không làm vỡ màn quản lý. |
| 7 | `ACC-CUS-01` | Kiểm tra màn khách hàng render ổn định và các thao tác cơ bản hoạt động bình thường. |
| 8 | `ACC-PROD-01` | Kiểm tra màn sản phẩm và luồng sửa nhanh hoạt động ổn định cùng các màn nghiệp vụ liên quan. |
| 9 | `ACC-PUR-01` | Kiểm tra phiếu `ordered` không được thanh toán sớm, còn phiếu `received` mới được chuyển sang `paid`. |
| 10 | `ACC-PUR-02` | Kiểm tra đơn đã chốt và phiếu nhập đã nhận/đã thanh toán không cho sửa trực tiếp. |
| 11 | `ACC-PHB-01` | Kiểm tra API phiếu điều chỉnh tồn cập nhật tồn kho và ghi audit trail đúng. |
| 12 | `ACC-PHB-02` | Kiểm tra API phiếu trả hàng khách cộng tồn kho và ghi note giao dịch đúng. |
| 13 | `ACC-PHB-03` | Kiểm tra API phiếu trả NCC trừ tồn kho và ghi note giao dịch đúng. |
| 14 | `ACC-PHB-04` | Kiểm tra báo cáo tháng và audit chứng từ phản ánh riêng điều chỉnh tồn, trả khách và trả NCC, sau khi phiếu nhập nguồn đi đúng luồng `ordered -> received`. |
| 15 | `IT-PHB-01` | Kiểm tra UI màn tồn kho tạo được phiếu điều chỉnh tồn từ form trên giao diện. |
| 16 | `IT-PHB-02` | Kiểm tra UI tạo phiếu trả hàng khách từ một đơn đã chốt. |
| 17 | `IT-PHB-03` | Kiểm tra UI không còn hiện form trả hàng khách độc lập ngoài detail đơn. |
| 18 | `IT-PHB-04` | Kiểm tra UI tạo phiếu trả NCC từ một phiếu nhập đã nhận hàng. |
| 19 | `IT-PHB-05` | Kiểm tra UI không còn hiện form trả NCC độc lập ngoài detail phiếu nhập. |
| 20 | `ACC-SUP-01` | Kiểm tra màn nhà cung cấp render ổn định và các thao tác cơ bản hoạt động bình thường. |
| 21 | `ACC-SUP-02` | Kiểm tra tạo nhà cung cấp mới không làm hỏng dữ liệu các phiếu đã thanh toán kiểu legacy dùng `received_at`. |
| 22 | `ACC-REP-01` | Kiểm tra màn báo cáo làm mới dữ liệu và render ổn định sau reload. |
| 23 | `ACC-HIS-01` | Kiểm tra màn lịch sử/khôi phục render ổn định và không lỗi runtime khi truy cập. |
| 24 | `ACC-ADM-01` | Kiểm tra Master Admin login, export/import master data, backup và restore hoạt động trên fixture DB. |
| 25 | `ACC-ADM-02` | Kiểm tra cùng luồng Master Admin ở trên vẫn hoạt động đầy đủ và ổn định trong cùng spec admin. |
| 26 | `ACC-ADM-03` | Kiểm tra chỉnh tồn trực tiếp yêu cầu đăng nhập quyền phù hợp và bắt buộc có lý do điều chỉnh. |
| 27 | `ACC-LOG-01` | Kiểm tra login user thường, user có `inventory_adjust_manage` và admin cập nhật đúng header `Login/Logout`, ẩn/hiện đúng module quản trị, đồng thời chỉ user có quyền chỉnh tồn hoặc admin mới thấy panel chỉnh tồn trực tiếp / `Phiếu DC`, còn sửa giá vẫn chỉ dành cho admin. |
| 28 | `IT-LOG-04` | Kiểm tra dropdown `Tài khoản nhanh` và `Chuyển quyền...` chỉ có 3 type cố định `Master Admin/Biz Manager/Normal User`, không lộ username trong option label/value và không cần API list user; khi chuyển quyền phải logout phiên hiện tại và bắt nhập lại password trước khi đổi quyền. |
| 28 | `ACC-SYNC-01` | Kiểm tra màn tạo đơn tự refresh tồn kho và giá sau khi có thay đổi từ client khác. |
| 29 | `ACC-SYNC-02` | Kiểm tra sync state từ chối cập nhật giỏ hàng stale và trả metadata conflict đúng. |
| 30 | `ACC-SYNC-03` | Kiểm tra sync state từ chối cập nhật phiếu nhập stale và trả metadata conflict đúng. |
| 30 | `IT-PHD-01` | Kiểm tra product history hỗ trợ lọc theo người thao tác cho thay đổi giá mặc định. |
| 31 | `IT-PHD-02` | Kiểm tra sync state lưu `actor` khi trạng thái giỏ hàng thay đổi. |
| 32 | `ACC-SCR-CAP-01` | Kiểm tra chụp ảnh tất cả các màn hình chính trên mobile (tồn kho, xuất hàng, đơn hàng, khách hàng, sản phẩm, nhập hàng, nhà cung cấp, báo cáo, lịch sử, admin) và lưu vào thư mục `test-results/capture/${yyyymmdd}/`. |
| 33 | `ACC-SCR-CAP-02` | Kiểm tra chụp ảnh tất cả các màn hình chính trên tablet (768x1024) và lưu vào thư mục `test-results/capture/${yyyymmdd}/tablet/`. |
| 33 | `IT-PHD-03` | Kiểm tra form lọc product history theo actor và ngày hoạt động đúng trên UI. |
| 34 | `IT-PURSUP-01` | Kiểm tra màn nhập hàng có thể mở phiếu tạm, tạo nhà cung cấp mới rồi quay lại giữ giá trị NCC trên UI dù phiếu nháp rỗng không còn persist xuống DB. |
| 35 | `IT-PURSUP-02` | Kiểm tra màn nhà cung cấp sửa thông tin NCC mà không ghi đè lịch sử phiếu đã thanh toán. |
| 36 | `IT-PURSUP-03` | Kiểm tra màn nhập hàng giữ mỗi NCC đúng 1 phiếu nháp riêng, không tạo trùng khi chuyển qua lại giữa các NCC, và khi chọn lại cùng NCC thì app mở lại phiếu nháp sẵn có để nhập tiếp. |
| 37 | `IT-PURSUP-04` | Kiểm tra phiếu nhập nháp trống có thể `Xóa phiếu` ngay trên UI, đồng thời nút `+ NCC mới` trên phiếu `Nháp` vẫn cho sang danh sách NCC để đổi sang nhà cung cấp khác trước khi đặt hàng. |
| 38 | `IT-PURSUP-05` | Kiểm tra màn nhập hàng tự chọn NCC khi mặt hàng thêm vào phiếu chưa có NCC chỉ từng nhập từ một NCC. |
| 39 | `IT-PURSUP-06` | Kiểm tra màn nhập hàng không tự điền NCC khi mặt hàng có nhiều NCC lịch sử, nhưng danh sách lựa chọn NCC ưu tiên NCC có lịch sử nhập nhiều hơn. |
| 40 | `IT-PURSUP-07` | Kiểm tra màn nhập hàng cảnh báo khi một mặt hàng đang nằm ở phiếu mở của NCC khác, mở được danh sách phiếu liên quan để review, và vẫn cho user giữ nguyên hiện trạng nếu muốn. |
| 41 | `IT-PURSUP-08` | Kiểm tra `Nhập lại` từ phiếu `Đã nhập kho` tạo được phiếu nháp mới cùng NCC, ghi chú, giảm giá và dòng hàng, nhưng reset `Mã lô`, `HSD` và `NSX` để nhập lại theo lô mới. |
| 119 | `IT-PURSUP-09` | Kiểm tra phiếu nhập `Đã nhập kho` vẫn sửa được `Ghi chú` tới trước khi `Đã thanh toán`, rồi khóa lại sau khi phiếu chuyển sang `Đã thanh toán`. |
| 120 | `IT-PURSUP-10` | Kiểm tra chỉ gộp được phiếu nhập `Nháp/Đã đặt` cùng NCC, báo lỗi khi khác NCC, và bấm `Hủy` trong preview sẽ quay lại đúng danh sách phiếu. |
| 122 | `IT-PURSUP-11` | Kiểm tra thanh chọn nhiều phiếu ở màn nhập hàng có thể `Đặt hàng` hàng loạt, chỉ chuyển các phiếu `draft` có NCC hợp lệ sang `ordered` và giữ nguyên phiếu lỗi để user xử lý tiếp. |
| 42 | `IT-MOB-01` | Kiểm tra menu nổi/search/toolbox trên mobile tự ẩn vào mép màn hình và mở lại an toàn. |
| 41 | `IT-MOB-02` | Kiểm tra screen header vẫn hiển thị tốt trên tablet và nút Version vẫn mở được About. |
| 42 | `IT-NAV-01` | Kiểm tra khi mở giỏ nháp ở màn Đơn hàng hoặc mở phiếu ở màn Nhập hàng thì viewport tự cuộn lên đúng khối thông tin của phiếu vừa mở. |
| 43 | `IT-ORD-01` | Kiểm tra màn đơn hàng hỗ trợ mở rộng chi tiết, đánh dấu đã thanh toán, chỉ cần bật `Hiện đơn đã thanh toán` để thấy phiếu paid, và mở lại giỏ nháp. |
| 44 | `IT-ORD-03` | Kiểm tra `Xuất lại` từ đơn `Đã xuất hàng` tạo được một đơn nháp mới với cùng khách hàng, địa chỉ giao, giảm giá khuyến mại và các dòng hàng. |
| 45 | `IT-ORD-04` | Kiểm tra `Xuất lại` khi khách đã có đơn nháp sẽ hiện hỏi có dồn thêm vào đơn nháp hiện có hay không; nếu chọn dồn thì app merge vào đúng đơn nháp đó thay vì tạo draft mới. |
| 46 | `IT-ORD-05` | Kiểm tra đơn nháp có `Cần thanh toán` thấp hơn tổng `giá nhập mặc định` sẽ hiện confirm cảnh báo bổ sung trước khi `Chốt đơn`. |
| 121 | `IT-ORD-06` | Kiểm tra chỉ gộp được phiếu xuất `Nháp/Chốt đơn` cùng khách, báo lỗi khi khác khách, và bấm `Hủy` trong preview sẽ quay lại đúng danh sách đơn. |
| 123 | `IT-ORD-07` | Kiểm tra thanh chọn nhiều phiếu ở màn đơn hàng có thể `Chốt đơn` hàng loạt, chỉ chốt các đơn `draft` hợp lệ và giữ nguyên phiếu lỗi để user xử lý tiếp. |
| 124 | `IT-ORD-08` | Kiểm tra màn `Tạo đơn xuất hàng` cho bấm `Tạo đơn mới` để mở một draft trắng riêng, có confirm khi đang đứng ở đơn cũ và không reuse đơn nháp hiện có. |
| 125 | `IT-ORD-09` | Kiểm tra người dùng tạo draft mới ở màn `Tạo đơn xuất hàng`, nhập `Ghi chú phiếu xuất`, rồi mở `Detail` ở màn `Đơn hàng` để xem và sửa lại ghi chú; giá trị mới phải được lưu trong DB. |
| 47 | `IT-REP-01` | Kiểm tra nút shortcut `Audit` trên màn `Báo cáo` tự cuộn xuống khối `Audit chứng từ` để người dùng xem lịch sử chứng từ ngay. |
| 45 | `IT-NAV-02` | Kiểm tra menu trên PC/tablet bung ra từ nút `Mở menu`, tự thu gọn khi rê chuột hoặc bấm ra ngoài, đồng thời giữ chiều rộng menu gọn. |
| 46 | `IT-NAV-03` | Kiểm tra sau khi xoay giữa màn hình dọc và ngang thì vẫn bấm được các item trong menu nghiệp vụ để chuyển màn bình thường. |
| 47 | `IT-NAV-04` | Kiểm tra trên Tablet touch thật vừa login xong vẫn tap được nút `Mở menu` và chuyển màn bằng item menu bình thường, không bị header menu chặn touch. |
| 48 | `IT-TAB-01` | Kiểm tra trên Tablet khi viewport chỉ đổi chiều cao như lúc bàn phím ảo bật lên thì ô input đang nhập vẫn giữ focus và gõ tiếp được, không bị render lại làm tắt bàn phím. |
| 49 | `IT-PAG-01` | Kiểm tra trên desktop list sản phẩm tự hiện combobox phân trang `25/50/100`, mặc định lấy mức desktop và đổi số mục trên trang đúng theo lựa chọn. |
| 45 | `UT-DB-01` | Kiểm tra tạo sản phẩm, nhập xuất kho và tổng hợp tồn kho cơ bản ở backend. |
| 46 | `UT-DB-02` | Kiểm tra backend chặn xuất kho vượt quá tồn hiện tại. |
| 47 | `UT-DB-03` | Kiểm tra phiếu điều chỉnh tồn backend cập nhật tồn kho và yêu cầu lý do đúng. |
| 48 | `UT-DB-04` | Kiểm tra phiếu trả hàng khách backend làm tăng tồn kho đúng. |
| 49 | `UT-DB-05` | Kiểm tra phiếu trả NCC backend làm giảm tồn kho đúng. |
| 50 | `UT-DB-06` | Kiểm tra backend không cho tạo phiếu điều chỉnh tồn nếu thiếu lý do. |
| 51 | `UT-DB-07` | Kiểm tra backend cho phép xóa phiếu nhập lỗi `paid` nhưng chưa có receipt nhập kho thật, đồng thời gỡ các liên kết source tham chiếu tới mã phiếu lỗi đó. |
| 52 | `UT-DB-08` | Kiểm tra backend vẫn chặn repair/xóa đối với phiếu `paid` hợp lệ đã có receipt nhập kho thật. |
| 53 | `UT-DB-09` | Kiểm tra backend cho phép hủy phiếu đang hiện là `draft` nhưng còn sót marker `paid/receiptCode` do lệch dữ liệu, và dọn sạch các marker này. |
| 54 | `UT-DB-10` | Kiểm tra purchase legacy ở trạng thái `received` nhưng thiếu `received_at` vẫn được backfill từ `updated_at` để không bị kẹt luồng thanh toán. |
| 55 | `UT-NORM-01` | Kiểm tra `save_sync_state` persist đúng dữ liệu sang các bảng quan hệ chuẩn hóa. |
| 56 | `UT-NORM-02` | Kiểm tra các loại receipt được persist đúng vào cấu trúc bảng chuẩn hóa mới. |
| 57 | `UT-NORM-03` | Kiểm tra app state legacy được migrate sang cấu trúc bảng quan hệ khi khởi động, đồng thời bỏ qua phiếu nhập nháp rỗng. |
| 58 | `UT-NORM-04` | Kiểm tra sync state không persist phiếu nhập nháp rỗng nhưng vẫn lưu phiếu nháp có ít nhất một mặt hàng. |
| 59 | `UT-SYNC-01` | Kiểm tra sync state chấp nhận cập nhật khi `expected_updated_at` khớp. |
| 60 | `UT-SYNC-02` | Kiểm tra sync state từ chối cập nhật khi `expected_updated_at` bị stale. |
| 61 | `UT-AUD-01` | Kiểm tra thay đổi trạng thái đơn hàng được ghi audit kèm actor. |
| 62 | `UT-AUD-02` | Kiểm tra thay đổi trạng thái phiếu nhập được ghi audit kèm actor. |
| 63 | `UT-AUD-03` | Kiểm tra receipt history trả đúng source link và audit message cho các phiếu Phase B. |
| 64 | `UT-HIS-01` | Kiểm tra product history hỗ trợ lọc theo actor ở backend. |
| 65 | `UT-HIS-02` | Kiểm tra product history hỗ trợ lọc theo khoảng ngày ở backend. |
| 66 | `UT-REP-01` | Kiểm tra monthly report backend tách riêng sale/purchase với trả khách, trả NCC và điều chỉnh tồn. |
| 67 | `ACC-PUR-03` | Kiểm tra phiếu nhập nháp phải được chuyển sang `Đã đặt hàng` trước khi `Nhập kho`, phiếu `Đã đặt hàng` vẫn chỉnh sửa được kể cả thêm mặt hàng mới nhưng NCC đã bị khóa, và tồn kho hiển thị số mới ngay sau khi nhập kho không cần F5. |
| 68 | `UT-DB-11` | Kiểm tra backend chặn `draft -> received`, cho phép `ordered` tiếp tục chỉnh sửa kể cả thêm dòng hàng mới, rồi mới chuyển sang `received` hợp lệ. |
| 69 | `IT-STS-01` | Kiểm tra các action đổi trạng thái, hủy, xóa phiếu và thao tác `Giá chung` ở đơn hàng/phiếu nhập đều hiện dialog confirm; nếu `Cancel` thì không đổi dữ liệu, còn `Confirm` mới áp dụng, đồng thời tồn kho hiển thị số mới ngay sau khi xuất kho không cần F5. |
| 70 | `UT-AUTH-06` | Kiểm tra server serve `index.html` và `app.js` với cache-control phù hợp, đồng thời HTML/JS đã được gắn URL version cho client asset. |
| 71 | `UT-JSVER-01` | Kiểm tra manifest version của từng file `.js` tăng đúng theo lần đổi nội dung và tự reset về `1` khi version chính đổi. |
| 72 | `UT-AUD-04` | Kiểm tra import master sản phẩm ghi đúng actor cho các log `restore` và `update`. |
| 73 | `UT-HIS-03` | Kiểm tra lịch sử sản phẩm ghi rõ từng field đổi và giá trị cũ/mới khi sửa inline. |
| 74 | `UT-JSVER-02` | Kiểm tra entrypoint HTML và các import module con đều được rewrite sang URL có query `?v=version-chính.N`. |
| 75 | `UT-JSVER-03` | Kiểm tra manifest client JS đang dùng đúng `version` chính lấy từ `data/system_config.json`. |
| 76 | `UT-JSVER-04` | Kiểm tra thay đổi line ending `LF <-> CRLF` không làm tăng counter version của file `.js`. |
| 77 | `UT-JSVER-05` | Kiểm tra manifest cũ lưu raw hash `CRLF` được migrate sang hash chuẩn hóa line ending mà vẫn giữ nguyên counter. |
| 78 | `UT-INVSORT-01` | Kiểm tra metadata hạn dùng/bảo quản, score ưu tiên chuẩn hóa, urgency tier và hạn còn lại ước tính ở backend. |
| 79 | `UT-INVSORT-02` | Kiểm tra master CSV và seed pipe-format hỗ trợ field hạn dùng/bảo quản mới nhưng vẫn tương thích file cũ. |
| 80 | `IT-INV-SORT-01` | Kiểm tra dropdown sort ở màn tồn kho nằm trong pagination mobile và sắp đúng theo tồn, ưu tiên, hạn còn lại. |
| 81 | `IT-INV-SORT-02` | Kiểm tra dropdown sort ở màn tồn kho vẫn nằm trong pagination desktop cùng page-size picker. |
| 82 | `IT-PROD-LIFE-01` | Kiểm tra màn Sản phẩm lưu được metadata hạn dùng/bảo quản từ inline edit và render lại đúng nhãn. |
| 83 | `UT-SYNC-03` | Kiểm tra đơn đã chốt chưa thanh toán và phiếu nhập đã nhận chưa thanh toán vẫn sửa được `giảm giá khuyến mại`; riêng phiếu nhập `received` còn sửa được cả `Ghi chú`, nhưng sau khi đánh dấu thanh toán thì các field này bị khóa lại. |
| 84 | `UT-DB-12` | Kiểm tra backend chỉ cho xóa phiếu nhập `draft`, cho hủy phiếu `ordered`, và chặn xóa trực tiếp phiếu `ordered`. |
| 85 | `UT-SYNC-04` | Kiểm tra đơn hàng chặn `draft -> paid`, cho `draft -> cancelled`, cho `completed -> paid`, rồi khóa nhánh mở lại/hạ thanh toán sau khi đã `cancelled/paid`. |
| 86 | `UT-DB-13` | Kiểm tra backend khi xuất kho sẽ trừ đúng thứ tự FEFO theo HSD thật của các lô và tính lại giá vốn bình quân theo các lô đã bị trừ. |
| 87 | `UT-DB-14` | Kiểm tra backend phiếu trả NCC có thể chỉ rõ `Mã lô` để trừ đúng lô đó thay vì lấy FEFO chung. |
| 88 | `UT-DB-15` | Kiểm tra backend chặn phiếu nhập chuyển sang `Đã đặt` hoặc `Đã nhập kho` nếu chưa có nhà cung cấp. |
| 89 | `ACC-PUR-05` | Kiểm tra UI và API đều chặn phiếu nhập chưa có nhà cung cấp chuyển sang `Đã đặt hàng` hoặc `Nhập kho`. |
| 90 | `IT-PUR-01` | Kiểm tra card gợi ý ở màn `Nhập hàng` cho đổi nhanh ô `SL` trước khi bấm `+ Phiếu`; nếu phát sinh cảnh báo nhiều NCC thì vẫn có thể giữ hiện trạng và thêm đúng số lượng vào phiếu nháp. |
| 91 | `UT-DB-16` | Kiểm tra backend tự tính HSD của dòng phiếu nhập từ `ngày nhập kho + thời gian bảo quản` hoặc từ `ngày sản xuất + thời gian bảo quản`, đồng thời lưu đúng liên kết `purchase_item_id` ở receipt item. |
| 92 | `UT-DB-17` | Kiểm tra backend cho cập nhật lại HSD/NSX của dòng phiếu `received` và đồng bộ đúng sang `purchase_items`, `inventory_batches`, `inventory_receipt_items` và note transaction. |
| 93 | `UT-SYNC-05` | Kiểm tra đơn `committed` khóa khách hàng nhưng vẫn cho sửa `ship_address` và thêm dòng hàng trước khi xuất, đồng thời chặn việc đổi thẳng `committed -> completed` qua sync state. |
| 94 | `UT-ORD-15` | Kiểm tra flow backend `draft -> committed -> completed`: bước `commit` chưa trừ kho, bước `ship` mới trừ kho và cập nhật trạng thái hoàn tất. |
| 95 | `UT-ORD-16` | Kiểm tra backend cho `commit` dùng phần hàng đã nằm trong phiếu nhập `ordered`, đồng thời không cho hai đơn cùng giữ vượt quá lượng cover đó. |
| 96 | `UT-DB-18` | Kiểm tra phiếu nhập `ordered` nhưng thiếu nhà cung cấp được nhận diện là dữ liệu lỗi có thể repair để UI cho sửa NCC hoặc xóa/hủy. |
| 97 | `UT-DB-19` | Kiểm tra `legacy audit` tách đúng phần `safe fixes` và `manual review` khi DB có cart thiếu `paid_at`, purchase thiếu timestamp raw, phiếu `ordered` thiếu NCC, và purchase thiếu `source_code`. |
| 98 | `UT-DB-20` | Kiểm tra `apply_safe_legacy_fixes()` backfill được `cart.paid_at` và `purchase.received_at`, đồng thời làm sạch lại số lượng anomaly an toàn trong audit. |
| 99 | `UT-DB-21` | Kiểm tra admin gắn lại `receipt_code` cho purchase legacy `paid` đang thiếu receipt và record biến mất khỏi nhóm repair lỗi tương ứng. |
| 100 | `UT-DB-22` | Kiểm tra admin gắn lại `cart_id` nguồn cho purchase legacy thiếu `source_code` và record biến mất khỏi nhóm review link nguồn. |
| 101 | `UT-PROC-01` | Kiểm tra kỳ gom nhập batch chỉ có một lock active và chỉ owner hiện tại mới kết thúc được lock. |
| 102 | `UT-PROC-02` | Kiểm tra planner batch gom nhu cầu đơn nháp/chốt theo sản phẩm và chặn tạo nhiều phiếu nhập mở cho cùng một sản phẩm thiếu. |
| 103 | `UT-PROC-03` | Kiểm tra backend tạo batch nhiều dòng và gom các sản phẩm chọn cùng NCC vào một phiếu nhập batch draft. |
| 104 | `UT-PROC-04` | Kiểm tra user không giữ khóa batch bị chặn sửa phiếu nhập `draft/ordered`, không được nhận phiếu batch hay phiếu thường phát sinh sau lock, nhưng vẫn được đi tiếp `received/paid` với phiếu không phải batch đã `ordered` từ trước lúc kỳ gom bắt đầu, kể cả khi owner đã sửa lại phiếu sau đó làm `updated_at` thay đổi; action theo từng phiếu không bị chặn bởi các phiếu batch khác. |
| 105 | `UT-PROC-05` | Kiểm tra assignment batch tự release khi phiếu batch bị hủy hoặc đã chuyển sang trạng thái `received`. |
| 106 | `UT-PROC-06` | Kiểm tra backend chặn `Bắt đầu kỳ gom nhập` nếu đang có nhiều phiếu nhập mở cover cùng một sản phẩm, đặc biệt khi có phiếu nguồn từ đơn hàng chồng lấn với phiếu khác. |
| 107 | `UT-PROC-07` | Kiểm tra backend tạo được purchase batch mixed lines `shortage + extra`, vẫn gom đúng theo NCC và chỉ tạo assignment cho dòng shortage. |
| 108 | `UT-PROC-08` | Kiểm tra extra row cùng sản phẩm với shortage row sẽ merge vào đúng phiếu batch/NCC đang xử lý và không tạo thêm assignment ngoài shortage. |
| 109 | `UT-AUTH-04B` | Kiểm tra user thường có permission `procurement_batch_manage` được bắt đầu kỳ gom nhập nhưng vẫn bị chặn chỉnh tồn trực tiếp vì không có `inventory_adjust_manage`. |
| 110 | `IT-PROC-01` | Kiểm tra UI planner khi bị chặn `Bắt đầu kỳ gom` sẽ hiện danh sách conflict và cho bấm mở đúng các phiếu nhập mở liên quan để dọn. |
| 111 | `IT-PROC-02` | Kiểm tra user không giữ khóa batch vào màn `Nhập hàng` sẽ bị khóa create/edit cấu trúc phiếu `draft/ordered`; với `EnableMultiuserConflictCheck=true`, phiếu batch không còn nút `Nhập kho`, còn phiếu thường đã `ordered` từ trước lúc batch bắt đầu vẫn được `Nhập kho` rồi `Đã thanh toán`, kể cả khi owner đã sửa ghi chú sau lúc batch mở. Xác minh batch lock vẫn active qua API manager vì user thường không có quyền mở procurement planner. Các thao tác theo từng phiếu không flush collection `purchases` có thể chứa phiếu batch khác đang khóa. |
| 112 | `IT-PROC-03` | Kiểm tra batch owner thêm được extra product có badge `Ngoài nhu cầu đơn`, tạo phiếu batch mixed lines thành công và review chung với shortage row cùng NCC. |
| 113 | `IT-PROC-04` | Kiểm tra owner đang ở flow batch khi bấm sang màn ngoài flow sẽ thấy dialog nhắc kết thúc kỳ gom; nếu không kết thúc thì app hỏi tiếp để chọn `ở lại` hoặc `đi tiếp mà vẫn giữ batch mode`, còn `OK` ở dialog đầu sẽ finish batch, release lock rồi mới điều hướng. |
| 122 | `IT-PROC-05` | Kiểm tra màn `Xử lý nhập thiếu` chặn thao tác `Gộp đơn` khi user chọn lẫn phiếu nhập và phiếu xuất trong cùng một lần thao tác. |
| 114 | `UT-ORD-17` | Kiểm tra backend tạo nhiều đơn ở mode `commit_valid` chỉ commit các đơn đủ hàng, giữ đơn lỗi ở `draft`, ghi audit batch và replay an toàn theo `request_id`. |
| 115 | `UT-AUTH-09` | Kiểm tra route `/api/orders/bulk-create` tách rõ quyền `bulk_order_create` và `bulk_order_commit`: user chỉ có quyền tạo được lưu nháp nhưng bị chặn chốt nhiều đơn. |
| 116 | `ACC-ORD-17` | Kiểm tra màn `Tạo nhiều đơn` trên mobile giữ giao diện card theo khách, cho tiếp tục sửa card sau khi `Lưu nháp` hoặc `Chốt đơn`, action `Chốt đơn hợp lệ` chỉ commit các đơn đủ điều kiện còn đơn lỗi giữ lại để sửa, và khi lỗi do thiếu hàng thì khối kết quả mở được luồng nhập hàng tương ứng. |
| 123 | `UT-ORD-18` | Kiểm tra backend approval request của màn `Xuất nhanh` giữ request ở `pending_approval`, replay an toàn theo `request_id`, chặn request trùng cho tới khi request cũ được `processed`, rồi mới cho đi tiếp. |
| 124 | `UT-AUTH-10` | Kiểm tra user có `order_batch_manage` và quyền chốt nhiều đơn bị cảnh báo duplicate request active ở route `/api/orders/bulk-create`, nhưng vẫn có thể override khi gửi lại với cờ xác nhận. |
| 125 | `UT-AUTH-11` | Kiểm tra route approval của màn `Xuất nhanh` cho manager xem request chung, `approve/reject`, lưu lý do reject và cho owner xử lý request đã `approved`. |
| 126 | `ACC-ORD-18` | Kiểm tra UI `Xuất nhanh` cho user thường gửi request chờ duyệt, user quản lý thấy badge pending để approve, rồi owner reload lại và xử lý tiếp request đã duyệt thành đơn thật. |
| 127 | `UT-ORD-19` | Kiểm tra store ghi timeline cho `bulk_order_request` và `cart`, bao gồm các mốc tạo request, approve, process, tạo đơn, đổi trạng thái, sửa địa chỉ giao và sửa dòng hàng. |
| 128 | `UT-AUTH-12` | Kiểm tra các route history của `Xuất nhanh` trả đúng audit timeline cho cả request approval và detail đơn đã tạo. |
| 129 | `ACC-ORD-19` | Kiểm tra popup `Lịch sử` mở được từ request `Xuất nhanh` và từ detail đơn, đồng thời hiện đúng các mốc audit chính trên mobile. |
| 130 | `UT-ORD-20` | Kiểm tra store cho xóa request `pending_approval`, mở lại duplicate-check để tạo request mới, và vẫn chặn xóa request đã `approved`. |
| 131 | `UT-AUTH-13` | Kiểm tra route xóa request `Xuất nhanh` chỉ cho owner hoặc user có `order_batch_manage`; user khác bị chặn và manager xóa được request của staff. |
| 132 | `ACC-ORD-20` | Kiểm tra mobile UI `Xuất nhanh` hiện nút `Xóa` cho request `pending_approval`, cho owner tự xóa request tạo nhầm và cho manager xóa request của user khác. |
| 133 | `UT-ORD-21` | Kiểm tra `Xuất nhanh` khi lưu lại card đã có cart `draft/committed` sẽ cập nhật đúng cart cũ, không tạo cart mới và không làm tụt trạng thái đơn đã chốt. |
| 134 | `UT-SYNC-06` | Kiểm tra backend cập nhật thanh toán đơn giản persist đúng `payment_status`, `paid_at`, `payment_method`, `payment_note` cho đơn hàng và phiếu nhập. |
| 135 | `IT-PAY-01` | Kiểm tra màn `Thanh toán` lọc đúng phiếu chưa thanh toán, cập nhật được thông tin thanh toán cho cả tab khách hàng và nhà cung cấp, rồi mở lại được phiếu gốc để đối chiếu. |
| 136 | `UT-MOV-01` | Kiểm tra backend lịch sử biến động trả summary rỗng đúng cho sản phẩm chưa có giao dịch nhập/xuất. |
| 137 | `UT-MOV-02` | Kiểm tra backend lịch sử biến động tính đúng cho sản phẩm chỉ có giao dịch nhập. |
| 138 | `UT-MOV-03` | Kiểm tra backend lịch sử biến động tính đúng cho sản phẩm chỉ có giao dịch xuất. |
| 139 | `UT-MOV-04` | Kiểm tra backend lịch sử biến động tính đúng tồn đầu kỳ, tổng nhập/xuất, running balance và link mã chứng từ liên quan. |
| 140 | `UT-MOV-05` | Kiểm tra backend cảnh báo chênh lệch khi lọc làm lệch tồn tính toán và bỏ so sánh với tồn hiện tại khi `to_date` là ngày quá khứ. |
| 141 | `UT-MOV-06` | Kiểm tra backend bỏ qua dữ liệu chưa ảnh hưởng tồn kho và chặn khoảng ngày không hợp lệ ở lịch sử biến động sản phẩm. |
| 142 | `UT-AUTH-14` | Kiểm tra route `GET /api/product-movements` yêu cầu đăng nhập, trả đúng lịch sử của sản phẩm đã chọn và báo lỗi `400` khi khoảng ngày không hợp lệ. |
| 143 | `IT-MOV-01` | Kiểm tra từ card sản phẩm ở màn `Tồn kho`, nút `Xem lịch sử` mở đúng màn `Lịch sử biến động sản phẩm` và chọn sẵn sản phẩm tương ứng. |
| 144 | `IT-MOV-02` | Kiểm tra màn `Lịch sử biến động sản phẩm` vẫn giữ layout card gọn, không tràn ngang trên mobile sau khi tải summary và danh sách biến động. |
| 144A | `IT-MOV-03` | Kiểm tra màn `Lịch sử biến động sản phẩm` mặc định hiển thị giao dịch mới hơn trước theo `Ngày giảm dần` và cho đổi sang `Ngày tăng dần` mà không làm sai list. |
| 144B | `IT-MOV-04` | Kiểm tra user có quyền điều chỉnh tồn nhìn thấy nút `Phiếu DC` ngay trên màn `Lịch sử biến động sản phẩm`, bấm vào sẽ quay lại màn tồn kho và mở sẵn phiếu điều chỉnh cho đúng sản phẩm đang xem. |
| 145 | `UT-QUICK-01` | Kiểm tra backend `Xử lý nhanh nhập hàng` khi chọn `Chỉ đặt hàng` sẽ tạo phiếu `ordered`, gắn `created_mode = quick_import` và không cộng tồn kho. |
| 146 | `UT-QUICK-02` | Kiểm tra backend `Xử lý nhanh nhập hàng` khi chọn `Đã nhập hàng + Đã thanh toán luôn` sẽ tạo phiếu `paid`, cộng tồn, ghi stock movement `IN`, payment record và history có marker `Tạo bằng Xử lý nhanh nhập hàng`. |
| 147 | `UT-QUICK-03` | Kiểm tra backend `Xử lý nhanh xuất hàng` khi chọn `Chỉ chốt đơn` sẽ tạo phiếu `committed`, gắn `created_mode = quick_export` và không trừ tồn kho. |
| 148 | `UT-QUICK-04` | Kiểm tra backend `Xử lý nhanh xuất hàng` khi chọn `Đã xuất hàng + Đã thanh toán luôn` sẽ tạo phiếu `paid`, trừ tồn, ghi stock movement `OUT`, payment record và history có marker `Tạo bằng Xử lý nhanh xuất hàng`. |
| 149 | `UT-QUICK-05` | Kiểm tra backend chặn thiếu khách/NCC, thiếu mặt hàng, số lượng không hợp lệ và xuất vượt tồn trong các route `Xử lý nhanh`. |
| 150 | `UT-AUTH-12B` | Kiểm tra API `/api/purchases/quick-create` và `/api/orders/quick-create` yêu cầu đăng nhập, tạo đúng chứng từ `quick_import/quick_export` và trả được history tương ứng ngay sau khi tạo. |
| 151 | `UT-AUTH-15` | Kiểm tra user có `inventory_adjust_manage` được gọi `POST /api/transactions` và `POST /api/adjustments/inventory` nhưng vẫn bị chặn ở route `Master Admin`. |
| 152 | `UT-CANCEL-01` | Kiểm tra duyệt yêu cầu hủy đơn `Đã xuất hàng` sẽ hoàn tồn theo đúng lô đã xuất, chuyển đơn sang `cancelled`, reset cờ thanh toán trực tiếp và net doanh thu/giá vốn của đơn về `0` trong báo cáo. |
| 153 | `UT-CANCEL-02` | Kiểm tra duyệt yêu cầu hủy phiếu nhập `Đã nhập kho/Đã thanh toán` sẽ rút lại đúng lượng tồn từ lô gốc, chuyển phiếu sang `cancelled` và net chi nhập của phiếu về `0` trong báo cáo. |
| 154 | `UT-CANCEL-03` | Kiểm tra backend chặn tạo yêu cầu hủy phiếu nhập nếu hàng của lô gốc đã bị dùng mất một phần để tránh âm kho hoặc đảo sai giá vốn. |
| 155 | `UT-CANCEL-04` | Kiểm tra từ chối yêu cầu hủy chỉ cập nhật trạng thái request sang `rejected`, còn đơn/phiếu nguồn giữ nguyên trạng thái và tồn kho không đổi. |
| 156 | `UT-AUTH-12C` | Kiểm tra route `cancel-request/approve/reject` yêu cầu đúng permission `document_cancel_approve`, cập nhật `document_cancel_requests` trong `/api/state`, và vẫn trả về trạng thái mail notification khi mail bị tắt. |
| 157 | `ACC-CANCEL-01` | Kiểm tra mobile UI cho user gửi `Yêu cầu hủy` với lý do từ order `completed` và purchase `received`, manager thấy badge chờ duyệt, duyệt ngay trong detail, rồi state cuối cùng chuyển cả hai chứng từ sang `cancelled` và tồn kho quay về giá trị mong đợi. |
| 158 | `ACC-QUICK-06` | Kiểm tra UI `Xử lý nhanh xuất/nhập hàng` sau khi lưu thành công sẽ khóa form, đổi nút lưu thành `Đã tạo phiếu`, giữ CTA `Tiếp tục xuất/nhập nhanh`, và không tạo duplicate chứng từ từ cùng một form đã lưu. |
| 159 | `IT-UI-01` | Kiểm tra toast/thông báo lỗi không phải confirm vẫn nổi trên `loading overlay`, không bị lớp chờ lưu che mất khi app đang bận. |
| 160 | `IT-INV-02` | Kiểm tra shortcut `Tồn kho -> Nhập` khi đang mở sẵn một phiếu `Đã đặt` vẫn phải mở/tạo phiếu nháp phù hợp, không được chèn thêm mặt hàng vào phiếu `ordered` đang active. |
| 161 | `UT-SYNC-02B` | Kiểm tra backend bỏ qua kiểm tra xung đột đồng thời sửa đổi dữ liệu (Multiuser Sync Conflict) nếu tùy chọn cấu hình `EnableMultiuserConflictCheck` bị tắt. |
| 162 | `UT-ORD-19` | Kiểm tra backend `ship_cart_order()` nhận và lưu chính xác mốc thời gian ngày xuất tùy chỉnh vào `completed_at` của đơn và `created_at` của giao dịch xuất kho. |
| 163 | `UT-PUR-02` | Kiểm tra backend `receive_purchase()` nhận và lưu chính xác mốc thời gian ngày nhập tùy chỉnh vào `received_at` của phiếu nhập và lô hàng `inventory_batches`. |
| 164 | `UT-QUICK-06` | Kiểm tra backend `create_quick_purchase()` xử lý đúng khi truyền `target_purchase_id` (kể cả ID nháp client chưa lưu vào DB), lưu đầy đủ các trường quy đổi đơn vị (`input_quantity`, `input_unit`, `conversion_factor`) và giảm giá vào `purchase_items`. |
| 165 | `ACC-QUICK-07` | Kiểm tra UI `Xử lý nhanh nhập hàng` thao tác nút `Lấy từ phiếu đang mở`, hiển thị banner liên kết phiếu, lưu cập nhật thành công vào phiếu đang mở và đổi trạng thái nút thành `Đã cập nhật`. |
| 166 | `IT-PURSUP-08` | Kiểm tra chọn và nhập nhà cung cấp khi tạo mới đơn nhập hàng: ô nhập NCC và nút danh bạ NCC không bị khóa khi xem phiếu đã nhận/đã thanh toán/đã hủy, hỗ trợ Enter/chọn NCC tự tạo/mở phiếu nháp mới và nút tạo phiếu tạo phiếu nháp trắng để chọn NCC. |
| 167 | `IT-LIST-01` | Kiểm tra nút xóa nhanh (clear button) tự động hiển thị khi gõ chữ và xóa trắng ô nhập khi bấm trên tất cả các ô nhập dạng list input (có liên kết datalist). |
| 168 | `IT-INV-03` | Kiểm tra nút `Xuất tất cả` ở form Chỉnh tồn trực tiếp màn Tồn kho: yêu cầu quyền Admin, báo lỗi khi chưa chọn sản phẩm hoặc sản phẩm hết hàng, hiển thị confirm dialog và xuất toàn bộ tồn kho để giảm tồn về 0 sau khi xác nhận. |
| 177 | `UT-BASEUNIT-01` | Kiểm tra backend `change_product_base_unit()` chuyển đổi đơn vị cơ sở: quy đổi tồn kho, đơn giá nhập/bán, ngưỡng tồn, số lượng và giá vốn các lô hàng `inventory_batches`, phân bổ lô `inventory_batch_allocations`, dòng phiếu kho `inventory_receipt_items` và thêm đơn vị cũ vào bảng quy đổi đơn vị phụ. |
| 178 | `UT-BASEUNIT-02` | Kiểm tra backend tự động nhân hệ số quy đổi của các đơn vị phụ hiện có với tỷ lệ $K$ tương ứng để bảo toàn lượng quy đổi sau khi đổi đơn vị cơ sở. |
| 179 | `UT-BASEUNIT-03` | Kiểm tra trường hợp đơn vị mới trùng với một đơn vị quy đổi phụ đã có: backend vô hiệu hóa dòng đơn vị phụ cũ và cập nhật đơn vị cơ sở mới. |
| 180 | `UT-BASEUNIT-04` | Kiểm tra các giỏ hàng chờ xuất (`cart_items`) và phiếu chờ nhập (`purchase_items`) được quy đổi số lượng cơ sở và hệ số mà vẫn bảo toàn số lượng hiển thị và thành tiền nhập liệu của người dùng. |
| 181 | `UT-BASEUNIT-05` | Kiểm tra tính bảo toàn hai chiều (reversibility): chuyển từ đơn vị A sang B rồi từ B ngược về A thì tồn kho, giá và hệ số quy đổi quay về trạng thái ban đầu. |
| 182 | `UT-BASEUNIT-06` | Kiểm tra các điều kiện validation: chặn tỷ lệ <= 0, chặn tên đơn vị rỗng hoặc trùng đơn vị hiện tại, chặn sản phẩm không tồn tại. |
| 183 | `UT-BASEUNIT-07` | Kiểm tra API endpoint `POST /api/products/<id>/change-base-unit`: yêu cầu quyền Admin (chặn user thường hoặc chưa đăng nhập), xử lý chuyển đổi thành công và trả về summary cùng thông tin sản phẩm mới. |
| 184 | `IT-ORDER-01` | Khách gửi đơn public mới thì header backend hiện chuông và số chưa xem; trạng thái này còn sau khi tải lại trang và được xóa khi mở màn `Đơn hàng`. |
| 185 | `IT-ADM-EDIT-01` | Tạo phiếu nhập và đơn đã xử lý qua API quick-create để có ledger thật; Master Admin sửa ghi chú, xác nhận trước lưu nêu rõ quyền Admin Edit và kiểm tra response cùng dữ liệu đã lưu trên API state. |
| 186 | `UT-ADM-EDIT-01..05` | Backend kiểm tra role/lý do/trạng thái, điều chỉnh tăng/giảm tồn theo dòng hàng, thêm/xóa/thay mặt hàng, khóa giảm lượng đã tiêu thụ, giữ nguyên khách/NCC và bảo toàn khả năng hủy phiếu nhập sau chỉnh sửa. |
| 187 | `UT-AUTH-18` | Kiểm tra API đọc/sửa cấu hình mail yêu cầu Master Admin, không trả mật khẩu, giữ mật khẩu hiện có khi payload để trống và nhận mật khẩu mới; endpoint test mail dùng cấu hình vừa lưu và mock SMTP. |
| 188 | `ACC-ADM-04` | Kiểm tra màn Master Admin tải cấu hình và báo môi trường, tải lại cấu hình, không điền mật khẩu đã lưu, cho lưu mật khẩu mới, hỏi xác nhận gửi và hiện kết quả cùng diagnostics từ response mock; test không gửi email thật. |
| 189 | `UT-WEB-01` | Dùng `admin_path` tùy chỉnh, xác nhận route đó phục vụ form admin, `/` tiếp tục phục vụ giao diện public và `/admin` không tự được coi là route admin. |
| 190 | `UT-WEB-02` | Tạo hai app factory với DB và admin path riêng; xác nhận mỗi app chỉ mở route admin được cấu hình và không dùng chung DB. |
| 191 | `UT-WEB-03` | Xác nhận app ở `testing=True` từ chối đường dẫn DB runtime `data/inventory.db`. |
| 192 | `UT-WEB-04` | Kiểm tra route Flask `GET /api/public/products`: giữ schema catalog/lunar/settings, chỉ trả sản phẩm public và dùng config được inject vào app. |
| 193 | `UT-WEB-05` | Xác nhận factory ở test mode bắt buộc nhận config test tường minh thay vì tự đọc config runtime. |
| 194 | `UT-WEB-06` | Kiểm tra `GET /api/public/orders` giữ lỗi 400 và schema thông báo khi thiếu cả số điện thoại lẫn Zalo ID. |
| 195 | `UT-WEB-07` | Kiểm tra runtime factory yêu cầu module config loader đọc đúng `CONFIG_PATH` đã chọn theo `APP_ENV`, với DB/manifest test tạm. |
| 196 | `UT-WEB-08` | Xác nhận exception ngoài ý muốn được ghi qua `qltpchay.logger` với `exc_info=True`, trả JSON 500 ổn định và không lộ chi tiết exception. |
| 197 | `UT-WEB-09` | Xác nhận mọi DB trong `data/` đều bị chặn ở test mode, không chỉ đúng `inventory.db`. |
| 198 | `UT-WEB-10` | Kiểm tra asset URL dưới configured admin prefix (ví dụ `/backoffice/static/...`) vẫn trả đúng nội dung như URL gốc. |
| 199 | `UT-WEB-11` | Kiểm tra admin login qua admin prefix, cookie port-scoped, session status và logout/clear cookie theo contract hiện hành. |
| 200 | `UT-WEB-12` | Xác nhận normal user bị từ chối ở admin login nhưng vẫn đăng nhập được qua session login với permissions. |
| 201 | `UT-WEB-13` | Chạy Flask WSGI app qua loopback server thật; xác nhận admin path trả form admin và `/` vẫn trả trang public. |
| 202 | `UT-WEB-14` | So sánh nguyên response JSON `GET /backoffice/api/session/status` giữa Flask test client và HTTP handler cũ với cùng config/session. |
| 203 | `UT-WEB-15` | Xác nhận `POST /api/public/orders` tạo đơn online qua `InventoryStore` và trả status 201 cùng cart đã lưu. |
| 204 | `UT-WEB-16` | Xác nhận yêu cầu Zalo của `POST /api/public/orders` được đọc từ config injected và trả lỗi 400 nếu thiếu Zalo ID. |
| 205 | `UT-WEB-17` | Xác nhận lỗi validation giỏ hàng từ `InventoryStore` được ánh xạ thành JSON 400. |
| 206 | `UT-WEB-18` | Xác nhận lỗi bất ngờ khi tạo đơn được log với `exc_info=True`, trả JSON 500 chung và không lộ chi tiết nội bộ. |
| 207 | `UT-WEB-19` | Xác nhận `POST /api/public/orders` vẫn hoạt động qua alias dưới `admin_path` được cấu hình. |
| 208 | `UT-WEB-20` | Kiểm tra `GET /api/products` trả danh sách sản phẩm và summary theo schema legacy. |
| 209 | `UT-WEB-21` | Kiểm tra `GET /api/products` trả 401 với response đăng nhập legacy khi `EnableLogin` bật và thiếu session. |
| 210 | `UT-WEB-22` | Kiểm tra `GET /api/products` chấp nhận session hợp lệ đã đăng nhập qua endpoint Flask. |
| 211 | `UT-WEB-23` | Xác nhận `X-Session-Activity: passive` cho `GET /api/products` không gia hạn thời gian hoạt động của session. |
| 212 | `UT-WEB-24` | Kiểm tra `GET /api/products/deleted` trả sản phẩm soft-delete với schema legacy. |
| 213 | `UT-WEB-25` | Kiểm tra `GET /api/products/history` giữ bộ lọc actor/limit và các trường history của sản phẩm. |
| 214 | `UT-WEB-26` | Kiểm tra `GET /api/product-movements` chuyển đầy đủ bộ lọc và giữ nguyên response từ `InventoryStore`. |
| 215 | `UT-WEB-27` | Kiểm tra `GET /api/product-movements` trả 400 khi product ID không hợp lệ. |
| 216 | `UT-WEB-28` | Kiểm tra `GET /api/receipts/history` chuyển limit, loại phiếu và khoảng ngày tới store, giữ wrapper `history`. |
| 217 | `UT-WEB-29` | Kiểm tra `GET /api/transactions` chuyển limit và giữ wrapper `transactions`. |
| 218 | `UT-WEB-30` | Kiểm tra lịch sử đơn hàng trả cart cùng history theo limit đã yêu cầu. |
| 219 | `UT-WEB-31` | Kiểm tra lịch sử đơn hàng trả 400 nếu cart không tồn tại. |
| 220 | `UT-WEB-32` | Kiểm tra lịch sử phiếu nhập trả purchase cùng history theo limit đã yêu cầu. |
| 221 | `UT-WEB-33` | Kiểm tra lịch sử phiếu nhập trả 400 nếu purchase không tồn tại. |
| 222 | `UT-WEB-34` | Kiểm tra `GET /api/runtime-version` kết hợp runtime version với app/debug/pagination metadata. |
| 223 | `UT-WEB-35` | Kiểm tra `GET /api/reports/monthly` chuyển bộ lọc tháng/ngày tới store và giữ payload. |
| 224 | `UT-WEB-36` | Kiểm tra `GET /api/reports/monthly` trả lỗi 400 chuẩn khi months không hợp lệ. |
| 225 | `UT-WEB-37` | Kiểm tra trạng thái procurement giữ config, quyền quản lý batch và nhận diện đúng chủ khóa. |
| 226 | `UT-WEB-38` | Kiểm tra `GET /api/procurement/status` yêu cầu session khi `EnableLogin` bật. |
| 227 | `UT-WEB-39` | Kiểm tra procurement planner chuyển scope/timeout và trả config/quyền của người đang giữ khóa. |
| 228 | `UT-WEB-40` | Kiểm tra planner từ chối khi batch mode yêu cầu login nhưng `EnableLogin` đang tắt. |
| 229 | `UT-WEB-41` | Kiểm tra planner trả 400 cho scope không hợp lệ theo lỗi của `InventoryStore`. |
| 230 | `UT-WEB-42` | Kiểm tra `/api/state` giữ aggregate response và chuyển `transaction_limit` tới store. |
| 231 | `UT-WEB-43` | Kiểm tra `/api/state` yêu cầu session khi `EnableLogin` bật. |
| 232 | `UT-WEB-44` | Kiểm tra `POST /api/products` tạo sản phẩm qua store và trả product cùng summary với status 201. |
| 233 | `UT-WEB-45` | Kiểm tra `PUT /api/products/<id>` cập nhật sản phẩm và bảo toàn `is_public=false` được gửi tường minh. |
| 234 | `UT-WEB-46` | Kiểm tra `DELETE /api/products/<id>` soft-delete sản phẩm và trả summary sau khi xóa. |
| 235 | `UT-WEB-47` | Kiểm tra lỗi validation khi tạo sản phẩm được ánh xạ thành JSON 400. |
| 236 | `UT-WEB-48` | Kiểm tra endpoint giá nhập cập nhật sản phẩm và trả summary theo contract legacy. |
| 237 | `UT-WEB-49` | Kiểm tra endpoint giá bán cập nhật sản phẩm và trả summary theo contract legacy. |
| 238 | `UT-WEB-50` | Kiểm tra `POST /api/products/<id>/restore` khôi phục sản phẩm đã soft-delete. |
| 239 | `UT-WEB-51` | Kiểm tra đổi đơn vị cơ sở vẫn yêu cầu Master Admin khi `EnableLogin` tắt. |
| 240 | `UT-WEB-52` | Kiểm tra API đổi đơn vị cơ sở từ chối session của staff. |
| 241 | `UT-WEB-53` | Kiểm tra Master Admin đổi đơn vị cơ sở thành công qua alias admin prefix và giữ tính toán giá theo tỷ lệ. |
| 242 | `UT-WEB-54` | Kiểm tra API xóa hẳn yêu cầu đăng nhập hệ thống khi `EnableLogin` bật. |
| 243 | `UT-WEB-55` | Kiểm tra API xóa hẳn từ chối staff dù đã có session. |
| 244 | `UT-WEB-56` | Kiểm tra Master Admin xóa hẳn sản phẩm và response giữ nguyên contract legacy. |
| 245 | `UT-WEB-57` | Kiểm tra upload ảnh raw binary lưu file vào image root tạm và URL trả về đọc được. |
| 246 | `UT-WEB-58` | Kiểm tra upload qua admin prefix cấu hình và extension không hợp lệ được chuẩn hóa về `.jpg`. |
| 247 | `UT-WEB-59` | Kiểm tra lịch sử yêu cầu xuất nhanh giữ wrapper và chuyển đúng limit xuống store. |
| 248 | `UT-WEB-60` | Kiểm tra lịch sử yêu cầu hủy trả 400 khi request ID không tồn tại. |
| 249 | `UT-WEB-61` | Kiểm tra admin config đọc cần Master Admin, dùng được admin prefix và che mật khẩu mail. |
| 250 | `UT-WEB-62` | Kiểm tra admin legacy audit trả nguyên payload từ store sau khi xác thực. |
| 251 | `UT-WEB-63` | Kiểm tra export master JSON giữ nguyên payload và header download. |
| 252 | `UT-WEB-64` | Kiểm tra export master CSV giữ thứ tự cột, UTF-8 BOM và serialize trường ảnh. |
| 253 | `UT-WEB-65` | Kiểm tra export master từ chối format ngoài JSON/CSV. |
| 254 | `UT-WEB-66` | Kiểm tra tải backup yêu cầu Master Admin và trả file attachment đúng content type. |
| 255 | `UT-WEB-67` | Kiểm tra ghi state yêu cầu session khi `EnableLogin` bật. |
| 256 | `UT-WEB-68` | Kiểm tra PUT state chuyển đúng actor/role và trả metadata cùng dữ liệu store. |
| 257 | `UT-WEB-69` | Kiểm tra sync conflict trả 409 cùng state key và timestamp mong đợi/hiện tại. |
| 258 | `UT-WEB-70` | Kiểm tra PUT state từ chối JSON không phải object với status 400. |
| 259 | `UT-WEB-71` | Kiểm tra transaction create vẫn yêu cầu session có quyền dù login toggle đang tắt. |
| 260 | `UT-WEB-72` | Kiểm tra transaction create từ chối staff không có quyền điều chỉnh tồn. |
| 261 | `UT-WEB-73` | Kiểm tra transaction create chuyển actor/batch data và trả status 201 cùng summary. |
| 262 | `UT-WEB-74` | Kiểm tra transaction create ánh xạ product ID không hợp lệ thành 400. |
| 263 | `UT-WEB-75` | Kiểm tra checkout chuyển đầy đủ order payload và trả order/summary với status 201. |
| 264 | `UT-WEB-76` | Kiểm tra quick-create giữ actor, payment flags, quick summary và response collections. |
| 265 | `UT-WEB-77` | Kiểm tra commit order ánh xạ cart không hợp lệ thành status 400. |
| 266 | `UT-WEB-78` | Kiểm tra bulk create không login dùng direct store path và giữ camelCase request fields. |
| 267 | `UT-WEB-79` | Kiểm tra bulk create từ chối user thiếu permission khi login bật. |
| 268 | `UT-WEB-80` | Kiểm tra user có quyền tạo nhưng không quản lý batch gửi request chờ duyệt. |
| 269 | `UT-WEB-81` | Kiểm tra mode `commit_valid` yêu cầu permission `bulk_order_commit`. |
| 270 | `UT-WEB-82` | Kiểm tra duplicate bulk request trả conflict code/details và quyền tiếp tục. |
| 271 | `UT-WEB-83` | Kiểm tra approve bulk request từ chối tài khoản thiếu quyền manager. |
| 272 | `UT-WEB-84` | Kiểm tra Master Admin duyệt bulk request và trả queue mới. |
| 273 | `UT-WEB-85` | Kiểm tra reject bulk request chuyển lý do và actor của manager tới store. |
| 274 | `UT-WEB-86` | Kiểm tra owner xóa request bulk của mình và store nhận cờ manager=false. |
| 275 | `UT-WEB-87` | Kiểm tra user khác owner không được xóa request bulk. |
| 276 | `UT-WEB-88` | Kiểm tra owner xử lý bulk request đã duyệt và response trả inventory summary. |
| 277 | `UT-WEB-89` | Kiểm tra xử lý bulk request không tồn tại trả 400. |
| 278 | `UT-WEB-90` | Kiểm tra cancel request từ chối khi `EnableLogin` tắt. |
| 279 | `UT-WEB-91` | Kiểm tra order cancel request lưu actor/request và trả message mail sent. |
| 280 | `UT-WEB-92` | Kiểm tra purchase cancel request vẫn trả 201 kèm warning khi mail gửi lỗi. |
| 281 | `UT-WEB-93` | Kiểm tra document cancel approval yêu cầu bật login và permission chuyên biệt. |
| 282 | `UT-WEB-94` | Kiểm tra approve document cancel trả dữ liệu đồng bộ và summary mới. |
| 283 | `UT-WEB-95` | Kiểm tra reject document cancel chuyển actor/reason và trả request cập nhật. |
| 284 | `UT-WEB-96` | Kiểm tra ship order yêu cầu session khi `EnableLogin` bật. |
| 285 | `UT-WEB-97` | Kiểm tra ship order chuyển actor/ngày giao và trả summary. |
| 286 | `UT-WEB-98` | Kiểm tra receive purchase chuyển actor/role/ngày nhận và trả status 201. |
| 287 | `UT-WEB-99` | Kiểm tra receive purchase ánh xạ lỗi nghiệp vụ thành status 400. |
| 288 | `UT-WEB-100` | Kiểm tra quick-create purchase giữ actor/role, payment flags và response summary. |
| 289 | `UT-WEB-101` | Kiểm tra mark-paid chuyển payment data cùng actor admin và trả purchase mới. |
| 290 | `UT-WEB-102` | Kiểm tra purchase payment ánh xạ lỗi validation của store thành 400. |
| 291 | `UT-WEB-103` | Kiểm tra cart item sync conflict trả 409 và flag conflict legacy. |
| 292 | `UT-WEB-104` | Kiểm tra cart payment chuyển actor/role và trả cart/carts cập nhật. |
| 293 | `UT-WEB-105` | Kiểm tra cập nhật HSD dòng phiếu nhập chuyển mode/ngày/actor và trả summary. |
| 294 | `UT-WEB-106` | Kiểm tra repair phiếu nhập giữ actor và danh sách receipt bị tách. |
| 295 | `UT-WEB-107` | Kiểm tra điều chỉnh tồn yêu cầu session có quyền chuyên biệt. |
| 296 | `UT-WEB-108` | Kiểm tra user có quyền điều chỉnh tồn tạo receipt và chuyển actor/reason. |
| 297 | `UT-WEB-109` | Kiểm tra phiếu trả khách chuyển source fields và actor fallback. |
| 298 | `UT-WEB-110` | Kiểm tra phiếu trả NCC ánh xạ validation error thành status 400. |
| 299 | `UT-WEB-111` | Kiểm tra procurement mutation yêu cầu bật login và quyền manager. |
| 300 | `UT-WEB-112` | Kiểm tra bắt đầu kỳ gom nhập chuyển actor/role và trả lock status. |
| 301 | `UT-WEB-113` | Kiểm tra conflict khi bắt đầu kỳ gom nhập giữ code và danh sách lỗi. |
| 302 | `UT-WEB-114` | Kiểm tra kết thúc kỳ và gia hạn lock giữ actor, timeout, message. |
| 303 | `UT-WEB-115` | Kiểm tra tạo phiếu nhập đơn giữ actor, scope và response. |
| 304 | `UT-WEB-116` | Kiểm tra tạo phiếu nhập hàng loạt giữ danh sách tạo/bỏ qua và actor. |
| 305 | `UT-WEB-117` | Kiểm tra cập nhật cấu hình mail chỉ cho Master Admin. |
| 306 | `UT-WEB-118` | Kiểm tra cấu hình mail lưu file, giữ password khi để trống và không trả secret. |
| 307 | `UT-WEB-119` | Kiểm tra validation người nhận, cổng SMTP và chế độ TLS/SSL. |
| 308 | `UT-WEB-120` | Kiểm tra cấu hình Public Web được merge, normalize và persist. |
| 309 | `UT-WEB-121` | Kiểm tra test mail success trả diagnostics không lộ credential. |
| 310 | `UT-WEB-122` | Kiểm tra test mail ánh xạ kết quả skipped/failure và không lộ lỗi SMTP. |
| 311 | `UT-WEB-123` | Kiểm tra các thao tác legacy audit từ chối user thường. |
| 312 | `UT-WEB-124` | Kiểm tra safe-fix trả message, số lượng sửa và audit. |
| 313 | `UT-WEB-125` | Kiểm tra liên kết receipt chuyển purchase/receipt code và actor. |
| 314 | `UT-WEB-126` | Kiểm tra liên kết source ánh xạ validation error thành status 400. |
| 315 | `UT-WEB-127` | Kiểm tra sửa chứng từ đã khóa từ chối tài khoản không phải Master Admin. |
| 316 | `UT-WEB-128` | Kiểm tra sửa đơn đã khóa có feature gate và giữ payload/lý do/actor. |
| 317 | `UT-WEB-129` | Kiểm tra sửa phiếu nhập đã khóa ánh xạ lỗi nghiệp vụ thành status 400. |
| 318 | `UT-WEB-130` | Kiểm tra hard-delete khách hàng từ chối user không phải Master Admin. |
| 319 | `UT-WEB-131` | Kiểm tra hard-delete khách hàng chuyển actor và response từ store. |
| 320 | `UT-WEB-132` | Kiểm tra hard-delete nhà cung cấp ánh xạ lỗi validation thành 400. |
| 321 | `UT-WEB-133` | Kiểm tra danh sách nhóm Zalo giữ quyền truy cập legacy không cần đăng nhập. |
| 322 | `UT-WEB-134` | Kiểm tra tạo nhóm Zalo sinh ID và yêu cầu tên nhóm. |
| 323 | `UT-WEB-135` | Kiểm tra xóa nhóm Zalo giữ kết quả thành công và lỗi đang được sử dụng. |
| 324 | `UT-WEB-136` | Kiểm tra master data import từ chối user không phải Master Admin. |
| 325 | `UT-WEB-137` | Kiểm tra import JSON giữ entity type, actor và summary. |
| 326 | `UT-WEB-138` | Kiểm tra import CSV parse đúng trường số của sản phẩm. |
| 327 | `UT-WEB-139` | Kiểm tra import từ chối format, danh sách rỗng và CSV thiếu header. |
| 328 | `UT-WEB-140` | Kiểm tra restore giải mã backup, trả tên backup trước và báo thiếu file. |
| 329 | `UT-WEB-141` | Kiểm tra Zalo login yêu cầu App ID trừ khi bật mock mode. |
| 330 | `UT-WEB-142` | Kiểm tra mock OAuth redirect, customer upsert và callback HTML. |
| 331 | `UT-WEB-143` | Kiểm tra OAuth redirect URI theo proxy prefix và PKCE cookie. |
| 332 | `UT-WEB-144` | Kiểm tra callback gọi token/profile APIs và lưu customer qua network mock. |
| 333 | `UT-WEB-145` | Kiểm tra callback báo thiếu code và thiếu cấu hình Zalo. |
| 334 | `UT-WEB-146` | Kiểm tra CLI mặc định chọn Flask và vẫn hỗ trợ chọn legacy để rollback. |
| 335 | `UT-WEB-147` | Kiểm tra Waitress giữ subpath prefix cấu hình và hỗ trợ `SCRIPT_NAME` khi proxy strip prefix. |
| 336 | `UT-WEB-148` | Kiểm tra `APP_URL_PREFIX` được chuẩn hóa và chuyển vào Waitress khi khởi chạy. |
| 337 | `IT-REL-450` | Kiểm tra luồng release tổng hợp `v4.5.0` trên môi trường thật: lọc nguồn đơn, tìm kiếm thanh toán, xuất nhanh biếu/tặng `0đ`, bill Zalo, thanh toán từng phần, chi phí & lãi ròng, kiểm kê lô. |
| 338 | `IT-ORD-10` | Kiểm tra hiển thị badge nguồn đơn (`Online` / `Hệ thống`) trên thẻ đơn hàng, trong `Detail`, và bộ lọc nguồn đơn (`Tất cả nguồn / Đơn online / Đơn hệ thống`). |
| 339 | `IT-PAY-02` | Kiểm tra tìm kiếm và bộ lọc đa điều kiện trên màn `Thanh toán` (từ khóa mã/tên, trạng thái, phương thức, khoảng ngày). |
| 340 | `IT-QUICK-08` | Kiểm tra checkbox `Biếu/tặng 0đ` trong khối `Xử lý nhanh` màn `Tạo đơn xuất hàng`, giữ nguyên giá `0đ` sau khi lưu và không tự điền lại giá niêm yết. |
| 341 | `IT-ORD-11` | Kiểm tra nút `Bill Zalo` trên card đơn hàng và trong `Detail` mở modal xem trước nội dung hóa đơn và cho phép copy text gửi Zalo. |
| 342 | `IT-PAY-03` | Kiểm tra nhập số tiền `Thanh toán từng phần` và bảng `Tổng hợp công nợ` theo Khách hàng / Nhà cung cấp trên màn `Thanh toán`. |
| 343 | `IT-REP-02` | Kiểm tra ghi nhận `Chi phí vận hành` (ship, bao bì, khác) và hiển thị thẻ `Lãi ròng` trên màn `Báo cáo`. |
| 344 | `IT-INV-04` | Kiểm tra khối `Cảnh báo lô sắp hết hạn` và luồng `Kiểm kê lô` (chọn lô, nhập tồn thực tế, tạo phiếu kiểm kê điều chỉnh) trên màn `Tồn kho`. |

