# Kiến trúc, Database, Nghiệp vụ & Encoding

Tài liệu này được tách từ `AGENTS.md` để giữ mỗi file rule dưới ngưỡng 24 KB.

## 1. Stack và cấu trúc chính

- Backend: `app.py` (entrypoint/CLI bootstrap mỏng) + package `qltpchay/` (`InventoryStore` xử lý truy cập dữ liệu/nghiệp vụ, không dùng ORM; Flask + Waitress mặc định, `http.server` legacy giữ làm rollback).
- Frontend: `static/index.html`, `static/app.js`, `static/styles.css`, `static/modules/` (`app-state.js`, `dom.js`, `screen-config.js`, `utils.js`).
- Dữ liệu & cấu hình: `data/inventory.db`, `data/system_config.json`, `data/js_asset_versions.json`, `data/List.txt`, `data/List_price.txt`.
- Tài liệu: `README.md`, `docs/HUONG_DAN_SU_DUNG.md`, `docs/DEPLOY_WINDOWS.md`, `docs/SCREEN_DESIGN.md`, `docs/DB_DESIGN.md`, `docs/BUSINESS_FLOW.md`, `docs/*_DESIGN.md`, `docs/TESTING.md`.
- Test: `tests/` (unit + integration).

### Module backend hiện tại

- `qltpchay/constants.py`: đường dẫn và hằng số hệ thống
- `qltpchay/helpers.py`: parse/format helpers dùng chung
- `qltpchay/config.py`: đọc/ghi config hệ thống
- `qltpchay/auth.py`: session và cookie admin
- `qltpchay/importer.py`: seed/import sản phẩm ban đầu
- `qltpchay/store.py`: logic kho, báo cáo, sync state, import/export
- `qltpchay/http_handler.py`: request handler HTTP legacy
- `qltpchay/flask_app.py`: Flask app factory và route HTTP runtime
- `qltpchay/wsgi_server.py`: Waitress WSGI server wrapper cho Windows

## 2. Nguồn sự thật của nghiệp vụ

Đọc theo thứ tự: `README.md` -> `docs/HUONG_DAN_SU_DUNG.md` -> `docs/SCREEN_DESIGN.md` -> `docs/DB_DESIGN.md` -> `docs/BUSINESS_FLOW.md` -> tài liệu design detail liên quan (ví dụ `docs/PHIEU_DISPLAY_DESIGN.md`) -> `qltpchay/store.py` -> `app.py` -> `static/app.js`. Không giả định từ trí nhớ cũ nếu code hiện tại nói khác.

## 3. Quy ước Logging

- Luôn log action nghiệp vụ quan trọng và exception/lỗi Web App trong backend bằng `qltpchay.logger`.
- Khi gọi `log_error` cho lỗi hệ thống, truyền `exc_info=True`.
- Log luôn hiển thị ở Server Console; nếu `debug.file_logging` bật trong config, log lưu vào `logs/app.YYYY-MM-DD.log` (tự xoay theo ngày, tự xóa log cũ hơn 365 ngày).
- Cấu hình mức log qua `debug.log_level` (`INFO`, `DEBUG`, `WARNING`, `ERROR`).

## 4. Quy ước kiểm tra Database thực tế trước khi viết/sửa code

1. **Bắt buộc đọc tài liệu DB & kiểm tra Schema DB thực tế**: không tự ý phỏng đoán tên cột/cấu trúc bảng; kiểm tra bằng `PRAGMA table_info(table_name)` trên DB thật hoặc `_initialize_schema()` trong `qltpchay/store.py` / `docs/DB_DESIGN.md`.
2. **Đối chiếu & Xác nhận khi có sai lệch**: nếu `docs/DB_DESIGN.md` và DB thực tế khác nhau, confirm rõ và thống nhất trước khi code.
3. **Quy trình Migration & Thử nghiệm trên bản sao DB local**: tách `ALTER TABLE` / `CREATE TABLE` / backfill thành hàm migration schema riêng (không lồng trong vòng lặp sync state/seed có `continue/break`); test trên bản sao `data/inventory.db` và kiểm tra lại bằng `PRAGMA table_info` + dữ liệu mẫu trước khi áp dụng vào DB chính.
4. **Mục đích**: tránh `sqlite3.OperationalError: no such column` hoặc lệch/mất dữ liệu.

## 5. Quy ước nghiệp vụ & UI/UX

- `products.price` là `giá nhập mặc định`; `products.sale_price` là `giá bán mặc định`.
- User thường không được chỉnh tồn kho trực tiếp ở màn `Tồn kho`; luồng tồn kho chuẩn phải đi qua `đơn chờ xuất` hoặc `phiếu chờ nhập`; chỉ `Master Admin` mới được bypass.
- Khi sửa workflow nghiệp vụ, phải cập nhật đồng bộ:
  - `SCREEN_HELP` trong `static/modules/screen-config.js` (hoặc `static/app.js` nếu tham chiếu)
  - `README.md`, `docs/HUONG_DAN_SU_DUNG.md`
  - `docs/SCREEN_DESIGN.md` (nếu đổi layout/field/điều hướng), `docs/DB_DESIGN.md` (nếu đổi schema/migration/ledger/state sync), `docs/BUSINESS_FLOW.md` (nếu đổi workflow/trạng thái/rule), `docs/*_DESIGN.md` liên quan, `docs/DEPLOY_WINDOWS.md` (nếu đổi deploy/config).
- Ưu tiên mobile UX: card/list chỉ để 1-2 hành động chính, hành động phụ gom vào `...`, list dài có phân trang `Trước / Sau`, màn chính có search linh hoạt, popup/help đóng được bằng click ra ngoài hoặc nút đóng.
- Bảo mật & dữ liệu: không hardcode username/password admin từ `data/system_config.json`; cân nhắc tương thích backup/restore `Master Admin`; giữ `state` đồng bộ qua SQLite/server thay vì `localStorage`; nếu đổi semantics giá, kiểm tra `Sản phẩm`, `Tạo đơn xuất hàng`, `Quản lý nhập hàng`, `Báo cáo`.

## 6. Quy định mã hóa ký tự (UTF-8)

- Dự án dùng tiếng Việt chuẩn `UTF-8`, tuyệt đối không dựa trên `cp932` hay bảng mã OEM khác.
- Mọi thao tác đọc/ghi file văn bản (`.py`, `.js`, `.html`, `.css`, `.json`, `.md`, `.txt`, `.sql`, `.db`) bắt buộc chỉ định `encoding="utf-8"`.
- Khi chạy Python CLI/scratch script trên Windows: dùng `PYTHONIOENCODING=utf-8` hoặc `sys.stdout.reconfigure(encoding='utf-8')` / `json.dumps(..., ensure_ascii=True)` để tránh `UnicodeEncodeError`.
