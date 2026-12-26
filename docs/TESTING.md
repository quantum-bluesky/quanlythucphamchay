# Hướng dẫn test

## Mục tiêu

Project có các lớp test:

- `unit test` cho logic backend nhỏ
- `integration test` cho toàn bộ giao diện và API theo luồng nghiệp vụ thật (chạy trên fixture DB tạm local)
- `remote / staging test` cho kiểm thử trực tiếp trên server thật/môi trường staging/LAN (`smoke`, `readonly`, `full`)

Ngoài ra có thêm `acceptance checklist` để kiểm soát case bàn giao:

- checklist: `docs/ACCEPTANCE_CHECKLIST.md`
- automation bundle: `npm run test:acceptance`
- mapping mã test: `docs/TEST_CASE_INDEX.md`
- mô tả ngắn test case: `docs/TEST_CASE_DESCRIPTIONS.md`
- hướng dẫn test staging/remote: mục [2.3. Test trên môi trường Staging / Remote Server](#23-test-trên-môi-trường-staging--remote-server)

## 0. Setup tool trước khi test

Máy mới nên chạy script setup chung của repo:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup-windows.ps1
```

Script sẽ kiểm tra và cài nếu thiếu:

- `Python 3.11+`
- `PyYAML` cho tooling Python như Git Issue / `quick_validate.py`
- `Node.js LTS + npm`
- `Git`
- `GitHub CLI (gh)` cho workflow GitHub
- `Playwright Chromium`

Có thể chạy lại nhiều lần. Nếu chỉ muốn xem máy còn thiếu gì:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup-windows.ps1 -CheckOnly
```

## 1. Unit test

### Flask migration factory

Các test mới cho app factory Flask nằm trong `tests/test_flask_app.py` và chạy cùng
`unittest`. Cài dependencies theo `requirements.txt` vào đúng Python environment
trước khi chạy; không cài vào Python global chỉ để chạy test. Factory nhận DB,
system config và asset manifest tường minh. Test dùng DB/manifest/thư mục ảnh ở
`tempfile`; `testing=True` sẽ từ chối các đường dẫn runtime trong `data/` và bắt
buộc nhận system config test tường minh. Runtime factory chỉ đọc config theo
`APP_ENV` khi được gọi. Test admin dùng `admin_path` riêng và xác nhận trang admin
khác trang public root.
Session/admin login, port-scoped cookie, status payload và logout hiện có test Flask
riêng; admin login phải từ chối tài khoản user thường.
`UT-WEB-13` cũng gửi HTTP request qua WSGI server loopback thật để kiểm tra
admin/public routing ngoài Flask test client.
`UT-WEB-147` kiểm tra Waitress với prefix được cấu hình rõ và WSGI
`SCRIPT_NAME` khi reverse proxy đã strip prefix; test dùng DB trong thư mục tạm.
`UT-WEB-148` xác nhận `APP_URL_PREFIX` được chuẩn hóa rồi chuyển vào Waitress.
`UT-WEB-14` so sánh nguyên payload session status của Flask với legacy HTTP
handler trên cùng config và session manager.
Route `GET /api/public/products` đã có kiểm tra schema, lọc sản phẩm public,
thông tin âm lịch và settings lấy từ config injected. `GET /api/public/orders` có
kiểm thử contract cho phản hồi 400 khi thiếu thông tin tra cứu. Exception Flask
được kiểm tra dùng `qltpchay.logger` với stack trace trong server log, còn response
500 không chứa chi tiết nội bộ.
`POST /api/public/orders` kiểm tra tạo đơn online qua `InventoryStore`, yêu cầu
Zalo theo config injected, ánh xạ lỗi validation sang 400, lỗi bất ngờ sang JSON
500 an toàn và hỗ trợ alias theo admin prefix.
`GET /api/products` giữ response gồm danh sách và summary, áp dụng `EnableLogin`
và nhận session qua cookie hiện hành; request passive không gia hạn session.
`GET /api/products/deleted` và `GET /api/products/history` dùng cùng auth gate,
giữ schema response và bộ lọc actor/date/limit hiện có.
`GET /api/product-movements` giữ các bộ lọc ngày/loại/keyword và ánh xạ đầu vào
không hợp lệ thành status 400.
`GET /api/receipts/history` và `GET /api/transactions` giữ wrapper JSON và chuyển
limit cùng các bộ lọc lịch sử sang `InventoryStore`.
`GET /api/orders/<id>/history` và `GET /api/purchases/<id>/history` giữ response
document/history, giới hạn truy vấn và status 400 nếu chứng từ không tồn tại.
`GET /api/runtime-version` bổ sung app/debug/pagination metadata hiện hành;
`GET /api/reports/monthly` chuyển các bộ lọc tháng/ngày và trả 400 nếu tham số
tháng không hợp lệ.
`GET /api/procurement/status` giữ lock timeout, config công khai, quyền quản lý
batch và nhận diện lock owner từ session hiện tại.
`GET /api/procurement/planner` giữ scope, yêu cầu `EnableLogin` theo config,
kiểm tra quyền quản lý và ánh xạ scope không hợp lệ thành 400.
`GET /api/state` tổng hợp metadata, sản phẩm, giao dịch, procurement, request
pending và sync collections; test xác nhận `transaction_limit` và auth gate.
`POST /api/products`, `PUT /api/products/<id>` và `DELETE /api/products/<id>`
chuyển CRUD sản phẩm qua Flask, giữ response tạo/cập nhật/xóa mềm, actor session,
trạng thái public rõ ràng và ánh xạ validation thành 400.
Các endpoint `PUT /api/products/<id>/price`,
`PUT /api/products/<id>/sale-price` và `POST /api/products/<id>/restore` giữ
cập nhật riêng giá nhập/giá bán và khôi phục sản phẩm đã xóa mềm.
`POST /api/products/<id>/change-base-unit` chỉ cho Master Admin, kể cả khi
`EnableLogin` tắt; hỗ trợ cả admin prefix cấu hình và alias `/api/admin`.
`DELETE /api/admin/products/<id>/hard` giữ auth gate login + Master Admin và
response xóa hẳn trực tiếp từ `InventoryStore`.
`POST /api/products/images/upload` giữ hợp đồng raw binary, lọc extension,
ghi dưới image root của app và trả URL dùng được qua static image route.
`GET /api/orders/bulk-requests/<id>/history` và
`GET /api/document-cancel-requests/<id>/history` giữ payload request/history,
limit và status 400 khi không tìm thấy request.
Admin read routes cho public web config, mail config và legacy audit bắt buộc
Master Admin; mail config chỉ trả cờ `has_password`, tuyệt đối không lộ mật khẩu.
`GET /api/admin/export/<entity>` giữ JSON/CSV download contract, UTF-8 BOM cho
CSV, tên file attachment và validation format.
`GET /api/admin/backup` yêu cầu Master Admin và trả file từ backup service dưới
dạng attachment `application/octet-stream`.
`PUT /api/state` áp dụng login gate, actor/role session, contract metadata trong
response, conflict payload `409`, validation payload `400` và admin prefix alias.
`POST /api/transactions` luôn yêu cầu session admin hoặc quyền
`inventory_adjust_manage`, giữ actor username, các trường batch/expiry và response
201; lỗi đầu vào từ chối bằng 400.
`POST /api/orders/checkout`, `/api/orders/quick-create` và `/api/orders/commit`
giữ response tạo/chốt đơn, quick summary, actor username và lỗi validation 400.
`POST /api/orders/bulk-create` giữ permission riêng cho create/commit, luồng
approval request, alias camelCase, duplicate response `409` và allow-duplicates.
Các endpoint approve/reject yêu cầu `order_batch_manage`, giữ actor/reason và
response request cùng queue cập nhật.
Các endpoint delete/process bulk request giữ quy tắc owner hoặc manager, auth
gate khi bật login và inventory summary sau khi xử lý.
Cancel request của đơn/phiếu nhập yêu cầu `EnableLogin`, lưu actor/reason trước,
gửi mail qua boundary mockable và giữ response 201/warning khi SMTP lỗi.
Approve/reject document-cancel request yêu cầu `document_cancel_approve`, giữ
response sync state + summary khi approve và actor/reason khi reject.
Ship order/receive purchase áp dụng auth gate hệ thống, giữ actor/role, ngày giao
dịch, response schema và status khác nhau; lỗi nghiệp vụ trả 400.
Quick purchase, mark-paid và purchase payment giữ response/actor/role, payment
metadata và validation status.
Cart item updates preserve conflict `409`, cart payment passes session actor/role,
and received purchase expiry preserves date/actor fields in its response.
Purchase repair preserves detached receipt details, inventory adjustment requires
its dedicated permission, and customer/supplier returns preserve source/error data.
Procurement mutations require the configured batch manager gate and preserve lock
actor, conflict payload, draft scope, and created/skipped purchase results.
Master Admin mail and Public Web configuration writes persist through the injected
config path, preserve secrets and existing fields; test-mail mocks SMTP and checks
sent/skipped/failure diagnostics without exposing credentials in the response.
Legacy audit repair and purchase receipt/source linking remain Master Admin-only
and preserve actor, audit entries, updated purchase lists, and validation errors.
Locked order/purchase edits require Master Admin and the feature gate, then pass the
locked document snapshot and edit reason through to the store with actor context.
Hard-delete customer/supplier endpoints require Master Admin and preserve actor,
store deletion results, and validation errors.
Zalo group list/create/delete preserve the legacy unauthenticated API contract,
custom admin-prefix aliases, generated IDs, and deletion validation errors.
Master import accepts JSON/CSV with entity/header/record validation; database restore
forwards decoded backup bytes to the store and remains covered with a temporary test
app and mocked restore boundary.
Zalo OAuth start/callback preserves redirect URI, PKCE cookie, mock mode, customer
upsert and callback HTML; token/profile HTTP calls are mocked in tests.

Chạy riêng nhóm này:

```powershell
python -m unittest tests.test_flask_app
```

### Cách chạy nhanh gọn (Khuyến nghị để tiết kiệm token và giữ console sạch)

Chạy qua wrapper summary (toàn bộ log chi tiết được tự động lưu vào `logs/test-unit-<timestamp>.log`, chỉ in kết quả tóm tắt và lỗi cốt lõi ra console):

```powershell
python scripts/run_tests_summary.py unit
# hoặc qua npm:
npm run test:unit:summary
```

Khi cần chạy 1 file hoặc case cụ thể qua summary runner:

```powershell
python scripts/run_tests_summary.py unit tests/test_global_id.py
python scripts/run_tests_summary.py unit tests.test_app.InventoryStoreTests.test_ut_db_01_create_product_and_stock_summary
```

### Cách chạy truyền thống (in toàn bộ log ra console)

```powershell
python -m unittest discover -s tests
```

Quy ước mã case unit:

- `UT-DB-*`: case dữ liệu / DB / receipt ledger
- `UT-NORM-*`: case migration / bảng quan hệ chuẩn hóa
- `UT-SYNC-*`: case sync state / conflict
- `UT-AUD-*`: case audit
- `UT-HIS-*`: case history filter
- `UT-MOV-*`: case lịch sử biến động sản phẩm
- `UT-QUICK-*`: case xử lý nhanh nhập/xuất hàng một màn

Tên method đã được chuẩn hóa theo mã case ở đầu, ví dụ:

- `test_ut_db_01_create_product_and_stock_summary`
- `test_ut_sync_02_save_sync_state_rejects_stale_expected_updated_at`

Phù hợp khi sửa:

- logic `InventoryStore`
- validate dữ liệu
- tính tồn kho / báo cáo
- luồng `Xử lý nhanh nhập hàng` / `Xử lý nhanh xuất hàng`, bao gồm validation, payment một lần, audit/history và stock movement
- quản lý tồn theo lô, FEFO theo HSD thật và phân bổ lô khi xuất/trả hàng
- sync state `purchases`, đặc biệt rule không lưu phiếu nhập nháp nếu chưa có mặt hàng
- workflow phiếu nhập: thiếu NCC thì không được `Đã đặt hàng` hoặc `Nhập kho`
- workflow gom nhập batch: chỉ một user giữ khóa, user có permission batch không có quyền chỉnh tồn trực tiếp, và một sản phẩm thiếu chỉ được gán vào một phiếu nhập batch mở
- lock màn `Nhập hàng` trong Batch mode: user không giữ khóa không được tạo/sửa phiếu `draft/ordered`, nhưng vẫn đi tiếp được các bước hậu cần như `received/paid`
- lock workflow của `giảm giá khuyến mại` trước/sau thanh toán ở đơn xuất và phiếu nhập
- audit actor cho import master và message diff chi tiết ở lịch sử sản phẩm

## 2. Integration test

Integration test dùng `Playwright`.

Playwright và integration server dùng chung cấu hình test tại `tests/integration/test_runtime_config.json`. Server integration không đọc config runtime test/production; nó khởi tạo config fixture riêng, dùng tài khoản test, bật mock Zalo và ghi SQLite cùng manifest asset JS vào thư mục tạm. Khi đổi admin path, sửa cấu hình test này hoặc truyền `TEST_ADMIN_PATH` cho cả runner; không sửa URL admin rải rác trong từng test. UI test phải dùng `openAdminPage(page)` trong `tests/integration/support/ui.js`, helper này xác nhận form admin tải thành công trước khi test login.

### Cài dependency test

```powershell
npm ci
npx playwright install chromium
```

hoặc:

```powershell
npm install
npx playwright install chromium
```

### Chạy toàn bộ suite

Playwright mặc định chạy server fixture bằng backend legacy để giữ đường đối chứng. Để chạy cùng suite trên Flask/Waitress, đặt biến môi trường trước lệnh:

```powershell
$env:PLAYWRIGHT_BACKEND = "flask"
npm run test:integration
Remove-Item Env:PLAYWRIGHT_BACKEND
```

Runner tạo SQLite fixture riêng trong thư mục tạm cho cả hai backend; không dùng `data/inventory.db`.

#### Cách chạy nhanh gọn (Khuyến nghị để tiết kiệm token context cho Agent và giữ console sạch)

Toàn bộ raw log tiến trình browser và server được tự động chuyển vào `logs/test-integration-<timestamp>.log`:

```powershell
python scripts/run_tests_summary.py integration
# hoặc qua npm:
npm run test:integration:summary
```

Chạy với bộ lọc grep qua summary runner:

```powershell
python scripts/run_tests_summary.py integration --grep "ACC-SALE"
```

Chạy toàn bộ cả Unit test lẫn Integration test tuần tự:

```powershell
python scripts/run_tests_summary.py all
# hoặc qua npm:
npm run test:summary
```

#### Cách chạy truyền thống (in chi tiết từng case ra console)

Trên Linux/dev server đã có virtualenv `.venv`, activate trước để `playwright.config.js` tìm được lệnh `python` đúng:

```bash
source .venv/bin/activate
npm run test:integration
```

```powershell
npm run test:integration
```

Quy ước mã case integration/acceptance:

- `ACC-*`: acceptance case hoặc regression đang map trực tiếp với checklist bàn giao
- `IT-*`: integration regression bổ sung ngoài checklist chính
- Các case login/switch user nằm trong `tests/integration/login.spec.js`; ví dụ `IT-LOG-04` kiểm tra dropdown tài khoản nhanh và rule switch user phải nhập lại mật khẩu.

Tên test Playwright đã được chuẩn hóa với mã ở đầu title để có thể lọc bằng `--grep`/`--grep-invert`.

### Chạy acceptance automation theo checklist

```powershell
npm run test:acceptance
```

### Chạy acceptance có giao diện browser

```powershell
npm run test:acceptance:headed
```

### Chạy có giao diện browser

```powershell
npm run test:integration:headed
```

## 2.1. Chạy theo mã test case

### Chạy 1 case Playwright

```powershell
npm run test:integration -- --grep "ACC-SALE-01"
```

### Chạy nhiều case Playwright

```powershell
npm run test:integration -- --grep "ACC-SALE-01|ACC-PUR-01|ACC-PUR-03|ACC-SYNC-01"
```

### Loại trừ một nhóm case Playwright

Ví dụ bỏ toàn bộ case Phase D:

```powershell
npm run test:integration -- --grep-invert "IT-PHD-"
```

### Chạy 1 unit case cụ thể

```powershell
python -m unittest tests.test_app.InventoryStoreTests.test_ut_db_01_create_product_and_stock_summary
```

## 2.2. Script chuẩn để include / exclude theo mã

Repo có thêm script:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\run-test-cases.ps1
```

Hoặc gọi qua npm:

```powershell
npm run test:cases -- -Target all
```

Ví dụ:

### Chỉ chạy nhóm sync

```powershell
npm run test:cases -- -Target all -IncludeCode UT-SYNC,ACC-SYNC
```

### Chạy integration nhưng loại trừ Phase D

```powershell
npm run test:cases -- -Target integration -ExcludeCode IT-PHD
```

### Chạy unit nhưng loại trừ toàn bộ case DB

```powershell
npm run test:cases -- -Target unit -ExcludeCode UT-DB
```

### Chạy toàn bộ trừ nhóm DB

```powershell
npm run test:cases -- -Target all -ExcludeCode UT-DB
```

## 2.3. Test trên môi trường Staging / Remote Server

Ngoài việc chạy test trên server fixture tạm local (`127.0.0.1:8130`), hệ thống hỗ trợ chạy kiểm thử trực tiếp lên server thật: **Staging**, **Pre-production**, **Remote Server** (qua domain/reverse proxy như Nginx, SWAG, duckdns), hoặc **máy khác trong mạng LAN**.

### Cơ chế hoạt động

- Khi truyền URL từ xa, Playwright sẽ tự động tắt `webServer` local tạm (`webServer: undefined`) và dùng URL đó làm `PLAYWRIGHT_BASE_URL`.
- Runner `scripts/run-remote-tests.js` tự động gửi request đến `<URL>/api/session/status` để lấy cấu hình `admin_path` thực tế của server đích (ví dụ: `admin`, `qlht`,...), sau đó truyền biến môi trường `TEST_ADMIN_PATH` vào Playwright test.
- Hỗ trợ đầy đủ các môi trường triển khai dưới subpath (ví dụ: `https://qts-home.duckdns.org/qltp/` hoặc `https://domain.com/ttchay/`).

### Các cấp độ test (Test Levels)

| Cấp độ (Level) | Mục đích | Bộ test thực thi | Mức an toàn dữ liệu |
| :--- | :--- | :--- | :--- |
| **`smoke`** | Kiểm tra khói / Health-check giao diện nhanh sau khi deploy | `public-product-list.spec.js`, `login.spec.js` | **100% An toàn** (không ghi DB) |
| **`readonly`** | Kiểm tra toàn bộ UI đọc dữ liệu, cuộn, overlay, phân trang, sort | `public-product-list.spec.js`, `login.spec.js`, `detail-scroll.spec.js`, `ui-feedback-layering.spec.js`, `inventory-sort.spec.js`, `pagination-settings.spec.js` | **100% An toàn** (chỉ đọc, không tạo/sửa chứng từ) |
| **`full`** | Kiểm thử hồi quy toàn bộ nghiệp vụ (Phase A, B, C, gom đơn, duyệt hủy, thanh toán...) | Toàn bộ integration test suite (`tests/integration/*.spec.js`) | **Chỉ dùng cho server test/staging** (sẽ tạo/sửa dữ liệu nghiệp vụ) |

### Cú pháp lệnh chạy

Cú pháp tổng quát:
```powershell
npm run test:staging:<level> -- <URL> [playwright-options]
# hoặc dùng alias
npm run test:remote:<level> -- <URL> [playwright-options]
```

#### 1. Kiểm tra nhanh (Smoke test)
Chạy kiểm tra trang public và luồng đăng nhập tài khoản:
```powershell
npm run test:staging:smoke -- https://qts-home.duckdns.org/qltp/
# Hoặc alias
npm run test:remote:smoke -- https://qts-home.duckdns.org/qltp/
```

#### 2. Kiểm tra chỉ đọc (Readonly test - Khuyến nghị cho Staging/Production)
Kiểm tra chi tiết hiển thị, cuộn, sắp xếp, phân trang mà không lo làm bẩn hay sai lệch dữ liệu:
```powershell
npm run test:staging:readonly -- https://qts-home.duckdns.org/qltp/
# Hoặc alias
npm run test:remote:readonly -- https://qts-home.duckdns.org/qltp/
```

#### 3. Chạy có giao diện trình duyệt (Headed mode)
Thêm cờ `--headed` vào cuối lệnh để quan sát trực tiếp browser thao tác trên màn hình:
```powershell
npm run test:staging:readonly -- https://qts-home.duckdns.org/qltp/ --headed
```

#### 4. Lọc chạy theo mã test case cụ thể (--grep)
Ví dụ chỉ chạy các test kiểm tra đăng nhập (`IT-LOG`):
```powershell
npm run test:staging:readonly -- https://qts-home.duckdns.org/qltp/ --grep "IT-LOG"
```
Hoặc kiểm tra sắp xếp tồn kho:
```powershell
npm run test:staging:readonly -- https://qts-home.duckdns.org/qltp/ --grep "IT-INV-SORT"
```

#### 5. Kiểm thử máy trong mạng LAN (Máy B test vào Máy A)
- **Trên máy A (chạy server)**: Cho phép lắng nghe từ mạng ngoài:
  ```powershell
  python app.py --host 0.0.0.0 --port 4000
  ```
- **Trên máy B (chạy test)**: Trỏ test vào IP của máy A:
  ```powershell
  npm run test:remote:smoke -- http://192.168.1.10:4000/
  npm run test:remote:readonly -- http://192.168.1.10:4000/
  ```

### Lưu ý quan trọng khi test Remote / Staging

1. **Dấu slash `/` ở cuối URL**:
   - Khi server chạy với subpath (như `/qltp/` hay `/ttchay/`), **bắt buộc phải có dấu gạch chéo `/` ở cuối URL**.
   - Đúng: `https://qts-home.duckdns.org/qltp/`
   - Sai: `https://qts-home.duckdns.org/qltp` (có thể khiến trình duyệt phân giải sai đường dẫn API tương đối như `./api/...` về root domain).
2. **Chứng chỉ SSL / HTTPS**:
   - Runner đã cấu hình `rejectUnauthorized: false` khi gọi API detect `admin_path`, và Playwright tự động hỗ trợ chứng chỉ SSL tự ký hoặc domain DuckDNS mà không bị chặn lỗi chứng chỉ.
3. **Xem kết quả & Báo cáo lỗi**:
   - Kết quả từng test case (PASS / FAIL / TIMEOUT) hiển thị ngay trên màn hình dòng lệnh.
   - Khi có case bị lỗi (FAIL), Playwright tự động lưu ảnh chụp màn hình (screenshot) và execution trace vào thư mục:
     ```text
     test-results/playwright/
     ```
   - Có thể mở file trace để xem chi tiết từng action:
     ```powershell
     npx playwright show-trace test-results/playwright/<tên_thư_mục_test>/trace.zip
     ```

## Integration suite đang kiểm tra gì

Suite hiện tại chạy trên `fixture DB` tạm, không đụng vào `data\inventory.db` thật.
Mỗi lần chạy Playwright sẽ tự khởi động lại test server fixture mới; không tái dùng server cũ để tránh state tạm từ lượt fail trước làm bẩn kết quả.

Các nhóm kiểm tra chính:

- `Tồn kho -> Nhập hàng -> Xuất hàng -> Sản phẩm`
- `Xử lý nhanh nhập/xuất hàng`: hiện tại có unit/API coverage cho các nhánh `ordered/received/paid` của phiếu nhập và `committed/completed/paid` của phiếu xuất, kèm validation thiếu đối tượng, thiếu mặt hàng, số lượng không hợp lệ và chặn xuất vượt tồn
- `Tồn kho -> Lịch sử biến động sản phẩm`: mở từ shortcut hoặc từ card sản phẩm, mặc định hiện giao dịch theo ngày giảm dần nhưng đổi được sang tăng dần, có CTA `Phiếu DC` cho tài khoản đủ quyền để mở sẵn phiếu điều chỉnh của sản phẩm đang xem, tính đúng `Tồn đầu kỳ / Tổng nhập / Tổng xuất / Tồn cuối kỳ / Chênh lệch`, và giữ layout card ổn định trên mobile
- `Tạo đơn xuất hàng`: chốt đơn hoàn chỉnh, cho phép chốt khi phần thiếu đã được phiếu nhập `Đã đặt` cover đủ, còn với thiếu hàng chưa đặt đủ thì user thường có confirm trước khi tạo/cập nhật phiếu nhập và không tạo trùng khi đã có phiếu mở liên quan
- `Tạo đơn xuất hàng -> Tạo đơn mới`: khi user chủ động tách đơn mới, app phải hỏi confirm nếu đang có dữ liệu/preview cũ, rồi mở một draft trắng riêng mà không reuse draft đang có
- `Tạo đơn xuất hàng -> Ghi chú phiếu xuất`: user tạo draft mới, nhập ghi chú ở form, mở `Detail` để xem/sửa lại, và ghi chú phải còn tồn tại trong DB sau khi reload dữ liệu
- `Tạo nhiều đơn mobile-first`: mỗi khách là một card riêng, `Lưu nháp` giữ lại card thành công để sửa tiếp trên cùng màn, `Chốt đơn hợp lệ` chỉ commit các đơn đủ hàng, đơn lỗi giữ lại để sửa tiếp, và khi lỗi do thiếu hàng phải có CTA sang luồng nhập hàng phù hợp
- `Thanh toán`: màn `Thanh toán` phải lọc đúng phiếu chưa thanh toán, cho cập nhật `ngày / phương thức / ghi chú`, rồi mở lại được phiếu gốc từ cả tab khách hàng và tab nhà cung cấp
- `Yêu cầu hủy chứng từ đã khóa`: user thường tạo request có lý do cho đơn `Đã xuất hàng` hoặc phiếu nhập `Đã nhập kho/Đã thanh toán`, manager/Admin duyệt hoặc từ chối, mail notify được xử lý theo cấu hình và báo cáo phải loại trừ tác động của chứng từ đã bị hủy duyệt
- `Approve request xuất nhanh`: user thường gửi request `pending_approval`, user quản lý duyệt/từ chối, owner có thể xử lý tiếp request đã `approved`, và UI vẫn nhìn thấy trạng thái chung để tránh tạo trùng
- `Audit log đơn xuất nhanh`: popup `Lịch sử` phải đọc đúng timeline của request và đơn, hiển thị mới nhất trước và không làm chậm list vì chỉ fetch khi user mở popup
- `Reload số lượng sau đổi trạng thái`: sau `Xuất kho` hoặc `Nhập kho`, các màn `Tồn kho`, `Xuất hàng`, `Nhập hàng` phải nạp lại dữ liệu server mới mà không cần F5
- `Xử lý nhập thiếu batch`: bật batch mode từ user có quyền, kiểm tra planner gom cả đơn nháp/đơn chốt, chặn bắt đầu kỳ gom khi đang có conflict phiếu nhập mở, và không cho tạo trùng phiếu nhập cho cùng sản phẩm thiếu
- `Conflict đầu kỳ gom`: khi app chặn `Bắt đầu kỳ gom`, màn planner phải hiện danh sách conflict có thể bấm mở thẳng các phiếu nhập liên quan
- `Extra rows trong planner batch`: batch owner thêm được mặt hàng `Ngoài nhu cầu đơn`, gom chung theo NCC với shortage rows, nhưng không tạo assignment shortage
- `Khóa màn Nhập hàng theo batch owner`: user không giữ khóa phải bị khóa create/edit `draft/ordered`; ngoại lệ duy nhất là vẫn được `Nhập kho` rồi `Đã thanh toán` với phiếu không phải batch đã `Đã đặt` từ trước lúc kỳ gom hiện tại bắt đầu, kể cả khi owner có sửa lại phiếu sau đó hoặc dữ liệu legacy còn thiếu `ordered_at`
- `Thoát flow batch khi còn khóa`: owner rời `Xử lý nhập thiếu` sang màn ngoài flow phải thấy dialog hỏi kết thúc kỳ gom; nếu không kết thúc thì app hỏi tiếp để chọn `ở lại` hoặc `đi tiếp mà vẫn giữ batch mode`, còn nếu `OK` ngay từ dialog đầu thì release lock rồi mới điều hướng
- `Confirm đổi trạng thái/xóa chứng từ`: trước khi `Xuất`, `Đã thanh toán`, `Đã đặt hàng`, `Nhập kho`, `Hủy`, `Xóa` và trước khi bấm `Giá chung` để cập nhật giá mặc định theo dòng nhập/xuất, app phải hiện dialog confirm
- `Version cache-busting client JS`: HTML entrypoint và các module import phải được serve kèm query `?v=version-chính.N`, counter phải tăng đúng khi file `.js` đổi nội dung và không tăng nếu chỉ đổi line ending `CRLF/LF`
- `Đơn hàng -> Khách hàng -> Nhà cung cấp -> Báo cáo -> Lịch sử & khôi phục`
- `Xuất lại / Nhập lại`: từ đơn đã `Đã xuất hàng` tạo được đơn nháp mới cùng nội dung, và từ phiếu đã `Đã nhập kho` tạo được phiếu nháp mới cùng NCC/nội dung nhưng reset metadata lô
- `Nhập hàng -> NCC mới`: mở form nhà cung cấp từ phiếu nhập, lưu xong quay lại áp vào phiếu
- `Nhập hàng theo NCC`: mỗi NCC chỉ có 1 phiếu nháp riêng; chọn lại cùng NCC phải mở nháp sẵn có và không được tạo trùng khi đổi qua lại giữa các NCC
- `Nhập hàng -> nháp tạm`: phiếu nháp còn trống phải xóa được ngay trên UI, và nút `NCC` vẫn phải cho đổi sang NCC khác khi phiếu còn `Nháp`
- `Nhập hàng -> gợi ý NCC`: phiếu chưa có NCC phải tự chọn NCC nếu mặt hàng chỉ có 1 NCC từng nhập thực tế; nếu có nhiều NCC thì datalist NCC phải ưu tiên NCC nhập nhiều hơn nhưng không tự điền
- `Nhập hàng -> cảnh báo nhiều NCC`: khi một mặt hàng đang nằm ở phiếu `draft/ordered` của NCC khác, màn `Nhập hàng` phải cảnh báo, mở được danh sách phiếu liên quan để review, và vẫn cho giữ nguyên hiện trạng nếu user chấp nhận
- `Nhà cung cấp có lịch sử phiếu đã thanh toán`: sửa NCC không được làm vỡ sync hay đụng vào phiếu nhập lịch sử đã khóa
- `Phiếu nhập legacy`: purchase `received/paid` thiếu timestamp vẫn phải hiển thị được ngày xử lý fallback để không kẹt flow thanh toán
- `Master Admin -> Legacy Audit`: phải quét ra đúng phần `fix an toàn` và `review thủ công`; apply safe fix xong thì số anomaly tương ứng phải giảm ngay
- `Legacy manual repair`: gắn lại `receipt_code` hoặc `đơn nguồn` xong thì record phải biến mất khỏi khối review thủ công sau khi refresh
- `Giảm giá khuyến mại`: đơn đã chốt chưa thanh toán và phiếu đã nhập kho chưa thanh toán phải sửa được tổng giảm giá, đồng thời báo cáo và bản in phải phản ánh số net sau khuyến mại
- `Báo cáo`: nút shortcut `Audit` phải tự cuộn xuống khung `Audit chứng từ` để xem ngay lịch sử chứng từ
- `Audit chứng từ`: phải tra cứu được theo mã phiếu và mã tham chiếu nguồn trong kỳ đang xem
- `Điều hướng mở phiếu/detail`: khi mở giỏ nháp hoặc phiếu nhập từ danh sách, viewport phải tự cuộn lên khối thông tin của phiếu vừa mở
- `Menu PC/tablet`: nút `Mở menu` phải bung menu, menu tự thu gọn khi rê chuột hoặc bấm ra ngoài, và chiều rộng menu không bị bung quá rộng
- `Điều hướng sau khi xoay màn hình`: đổi giữa dọc/ngang vẫn phải bấm được menu nghiệp vụ để sang màn khác
- `Tablet touch sau login`: vừa đăng nhập xong vẫn phải tap được nút `Mở menu` và item menu nghiệp vụ, không bị header menu chặn touch
- `Input Tablet + bàn phím ảo`: khi viewport chỉ đổi chiều cao vì bàn phím bật/tắt, ô input đang nhập vẫn phải giữ focus và nhập tiếp được
- `Phân trang PC/tablet`: list tự lấy số mục mặc định theo thiết bị và cho đổi nhanh `25/50/100` trên thanh phân trang
- `Sắp xếp tồn kho`: dropdown sort nằm trong phân trang đầu list, không nằm trong search toolbar, và sắp đúng theo tồn, giá trị tồn, ưu tiên, hạn còn lại
- `Đăng nhập hệ thống`: header `Login/Logout`, user thường, user có `inventory_adjust_manage`, admin, timeout session, role-based access; user thường vẫn xem được detail tồn kho nhưng không thấy panel chỉnh tồn trực tiếp hay action `Phiếu DC` / sửa giá, user được cấp quyền chỉ thấy nhánh chỉnh tồn còn admin vẫn có đủ control quản trị
- `Master Admin`: login admin, export/import file master (`JSON` + `CSV`), backup, restore
- `CLI legacy-audit`: `python app.py legacy-audit` và `python app.py legacy-audit --apply-safe-fixes` phải chạy được trên DB thật mà không cần package ngoài
- `Phase B API`: phiếu điều chỉnh tồn, phiếu trả hàng khách, phiếu trả NCC
- `Phase B UI`: tạo phiếu điều chỉnh trên màn tồn kho, tạo phiếu trả khách từ detail đơn cũ, tạo phiếu trả NCC từ detail phiếu nhập cũ, và không còn form trả hàng độc lập ngoài list
- `Phase B.4 report/audit`: báo cáo tháng tách riêng hoàn khách, trả NCC, điều chỉnh tồn và API tra cứu lịch sử chứng từ
- `Lot/FEFO`: nhập nhiều lô cho cùng sản phẩm, hiển thị lô còn hàng ở tồn kho và trừ kho đúng theo HSD thật hoặc đúng batch chỉ định
- `UI mobile floating`: menu nổi, tìm kiếm nhanh và cụm nút điều hướng auto-hide vào mép màn hình rồi mở lại an toàn

Ngoài click thao tác, suite còn kiểm tra:

- refresh lại ngay trên từng màn
- lỗi runtime kiểu `... is not defined`
- toast lỗi đồng bộ hoặc lỗi JS
- đối chiếu lại stock / order / transaction sau khi chạy case nghiệp vụ chính

## File chính của suite

- Config Playwright: `playwright.config.js`
- Server test riêng: `tests/integration/run_test_server.py`
- Helper UI/runtime: `tests/integration/support/ui.js`
- Spec chính:
  - `tests/integration/core-workflows.spec.js`
  - `tests/integration/management-screens.spec.js`
  - `tests/integration/detail-scroll.spec.js`
  - `tests/integration/orders-actions.spec.js`
  - `tests/integration/reports-shortcuts.spec.js`
  - `tests/integration/purchase-supplier-flow.spec.js`
  - `tests/integration/pagination-settings.spec.js`
  - `tests/integration/inventory-sort.spec.js`
  - `tests/integration/login.spec.js`
  - `tests/integration/mobile-floating-ui.spec.js`
  - `tests/integration/admin.spec.js`
  - `tests/integration/acceptance-checklist.spec.js`
  - `tests/integration/acceptance-sales-phase-b.spec.js`
  - `tests/integration/procurement-batch-lock.spec.js`
  - `tests/integration/workflow-phase-b.spec.js`
  - `tests/integration/cross-client-sync.spec.js`
  - `tests/integration/workflow-phase-a.spec.js`
  - `tests/integration/workflow-phase-c.spec.js`
  - `tests/integration/payments-management.spec.js`

Case mới cho Phase A:

- `ACC-PUR-03`: phiếu nhập nháp phải được đặt hàng trước khi nhập kho, phiếu đã đặt hàng vẫn còn chỉnh sửa được trước khi nhận hàng gồm cả thêm mặt hàng mới vào đúng phiếu đang mở, và tồn kho phải cập nhật ngay trên màn `Tồn kho` sau khi nhập kho mà không cần F5
- `IT-PUR-01`: card gợi ý ở màn `Nhập hàng` cho đổi nhanh ô `SL` trước khi bấm `+ Phiếu`; nếu mặt hàng có cảnh báo nhiều NCC thì test chọn giữ hiện trạng, và phiếu nháp vẫn phải nhận đúng số lượng vừa nhập
- `IT-PURSUP-01`: tạo nhà cung cấp từ màn nhập hàng rồi quay lại phiếu nhập vẫn giữ được giá trị NCC trên UI, nhưng phiếu nháp rỗng không còn persist
- `IT-PURSUP-05`: kiểm tra gợi ý NCC khi thêm hàng vào phiếu nhập chưa có NCC sẽ tự chọn nếu chỉ có 1 NCC lịch sử
- `IT-PURSUP-06`: kiểm tra gợi ý NCC khi có nhiều NCC lịch sử sẽ ưu tiên thứ tự datalist nhưng không tự điền NCC
- `IT-PURSUP-07`: kiểm tra cảnh báo khi một mặt hàng đang nằm ở phiếu mở của NCC khác, cho mở danh sách phiếu liên quan để review và vẫn giữ được hiện trạng nếu user muốn
- `IT-PURSUP-08`: kiểm tra `Nhập lại` từ phiếu `Đã nhập kho` tạo được phiếu nháp mới cùng NCC/nội dung nhưng reset `Mã lô` / `HSD` / `NSX`
- `IT-PURSUP-09`: kiểm tra phiếu nhập `Đã nhập kho` vẫn sửa được `Ghi chú` tới trước khi `Đã thanh toán`, rồi khóa lại sau khi trả tiền
- `IT-PURSUP-10`: kiểm tra chỉ gộp được phiếu nhập `Nháp/Đã đặt` cùng NCC, báo lỗi khi khác NCC, và `Hủy` preview sẽ quay lại đúng danh sách
- `IT-PURSUP-11`: kiểm tra màn nhập hàng có thể `Đặt hàng` hàng loạt cho các phiếu đã chọn, chỉ chuyển các phiếu nháp hợp lệ sang `Đã đặt hàng` và giữ nguyên phiếu lỗi để user xử lý tiếp
- `IT-ORD-03`: kiểm tra `Xuất lại` từ đơn `Đã xuất hàng` tạo được đơn nháp mới cùng khách hàng, địa chỉ giao, giảm giá và các dòng hàng
- `IT-ORD-04`: kiểm tra `Xuất lại` khi khách đã có đơn nháp sẽ hỏi có dồn thêm vào nháp hiện có hay không; nếu chọn dồn thì app merge vào đúng đơn nháp đang có
- `IT-ORD-05`: kiểm tra đơn nháp có `Cần thanh toán` thấp hơn tổng `giá nhập mặc định` sẽ hiện cảnh báo bổ sung trước khi `Chốt đơn`
- `IT-ORD-01`: kiểm tra màn đơn hàng mở detail được, đánh dấu `Đã thanh toán` được, checkbox `Hiện đơn đã thanh toán` hoạt động độc lập, và vẫn mở lại được giỏ nháp cũ
- `IT-ORD-08`: kiểm tra màn `Tạo đơn xuất hàng` có thể bấm `Tạo đơn mới` để mở một draft trắng riêng, không reuse đơn nháp đang mở và không làm mất đơn cũ
- `IT-ORD-09`: kiểm tra ghi chú phiếu xuất lưu được từ form tạo đơn và sửa/xem lại được trong `Detail` của màn đơn hàng
- `IT-ORD-07`: kiểm tra màn đơn hàng có thể `Chốt đơn` hàng loạt cho các phiếu đã chọn, chỉ chốt các đơn nháp hợp lệ và giữ nguyên phiếu lỗi để user xử lý tiếp
- `IT-ORD-06`: kiểm tra chỉ gộp được phiếu xuất `Nháp/Chốt đơn` cùng khách, báo lỗi khi khác khách, và `Hủy` preview sẽ quay lại đúng danh sách
- `IT-ORD-07`: kiểm tra màn đơn hàng có thể `Chốt đơn` hàng loạt cho các phiếu đã chọn, chỉ chốt các đơn nháp hợp lệ và giữ nguyên phiếu lỗi để user xử lý tiếp
- `ACC-ORD-17`: màn `Tạo nhiều đơn` trên mobile phải giữ card UI theo khách, cho sửa tiếp card đã lưu/chốt, chỉ commit các đơn hợp lệ, và khi còn đơn thiếu hàng phải mở được luồng nhập hàng từ khối kết quả
- `UT-ORD-18`: backend request approval của màn `Xuất nhanh` phải chặn request trùng cho tới khi request cũ được `processed`
- `UT-AUTH-10`: user có `order_batch_manage` và quyền chốt nhiều đơn phải nhận cảnh báo duplicate request nhưng vẫn được phép override khi xác nhận
- `UT-AUTH-11`: route approval của màn `Xuất nhanh` phải cho manager approve/reject và cho owner xử lý request đã `approved`
- `ACC-ORD-18`: UI `Xuất nhanh` phải cho user thường gửi request chờ duyệt, manager approve, rồi owner xử lý tiếp sau khi đã duyệt
- `UT-ORD-19`: store phải ghi history cho request approval và cho cart khi có tạo mới, đổi trạng thái, sửa địa chỉ giao hoặc sửa dòng hàng
- `UT-AUTH-12`: route history phải trả đúng timeline cho cả request `Xuất nhanh` và order detail
- `ACC-ORD-19`: popup `Lịch sử` phải mở được từ request `Xuất nhanh` và từ detail đơn, đồng thời hiện các mốc audit chính
- `UT-ORD-20`: store phải cho xóa request `pending_approval`, giải phóng duplicate-check để tạo lại request mới, và vẫn chặn xóa request đã qua bước duyệt
- `UT-AUTH-13`: route xóa request `Xuất nhanh` chỉ cho owner hoặc user có `order_batch_manage`
- `ACC-ORD-20`: UI `Xuất nhanh` phải hiện nút `Xóa` cho request `pending_approval` và cho phép owner hoặc manager xóa ngay trên mobile
- `UT-ORD-21`: store phải cập nhật lại đúng cart cũ khi card `Xuất nhanh` đã từng `Lưu nháp` hoặc đã `Chốt đơn`, không tạo cart mới và không làm tụt `committed -> draft`
- `UT-DB-11`: backend chặn `draft -> received`, cho phép `ordered` chỉnh tiếp kể cả thêm dòng hàng mới rồi mới chuyển sang `received`
- `UT-DB-12`: backend chỉ cho xóa phiếu nhập `draft`, cho hủy phiếu `draft/ordered`, và chặn xóa trực tiếp phiếu `ordered`
- `UT-DB-16`: backend tự tính HSD của phiếu nhập theo `ngày nhập kho + thời gian bảo quản` hoặc `ngày sản xuất + thời gian bảo quản`
- `UT-DB-17`: backend cho cập nhật lại HSD/NSX của dòng phiếu `received`, đồng thời đồng bộ lại `purchase_items`, `inventory_batches`, `inventory_receipt_items`
- `UT-SYNC-04`: backend chặn `draft -> paid` ở đơn hàng, cho `draft -> cancelled`, cho `completed -> paid`, rồi khóa hẳn nhánh mở lại/hạ trạng thái sau khi đã `cancelled/paid`
- `UT-SYNC-05`: backend khóa `customerId/customerName` từ lúc đơn ở `committed`, vẫn cho sửa `ship_address` và thêm dòng hàng trước khi xuất, đồng thời chặn đổi `committed -> completed` qua sync thẳng
- `UT-ORD-15`: backend `commit_cart_order()` không trừ kho, còn `ship_cart_order()` mới trừ kho và chuyển đơn sang `completed`
- `UT-ORD-19`: backend `ship_cart_order()` nhận và lưu chính xác mốc thời gian ngày xuất tùy chỉnh vào `completed_at` của đơn và `created_at` của giao dịch xuất kho
- `UT-PUR-02`: backend `receive_purchase()` nhận và lưu chính xác mốc thời gian ngày nhập tùy chỉnh vào `received_at` của phiếu nhập và lô hàng `inventory_batches`
- `UT-ORD-17`: backend bulk order chỉ commit các đơn hợp lệ, giữ đơn lỗi ở `draft`, lưu audit batch và replay an toàn theo `request_id`
- `UT-AUTH-09`: phân quyền route bulk order phải tách rõ giữa quyền `tạo nhiều đơn` và quyền `chốt nhiều đơn`
- `UT-DB-18`: backend nhận diện phiếu nhập `ordered` nhưng thiếu NCC là dữ liệu lỗi có thể repair để không khóa chết UI trên DB cũ
- `UT-DB-19`: backend legacy audit tách đúng `safe fixes` và `manual review`
- `UT-DB-20`: apply safe legacy fixes backfill được `cart.paid_at` và `purchase.received_at`
- `UT-DB-21`: admin attach lại `receipt_code` cho purchase legacy `paid` đang thiếu receipt
- `UT-DB-22`: admin attach lại `source_code` cho purchase legacy sinh từ đơn thiếu hàng
- `UT-PROC-01`: backend chỉ cho một người giữ khóa kỳ gom nhập active
- `UT-PROC-02`: backend planner gom nhu cầu thiếu và chặn một sản phẩm thiếu bị gán vào nhiều phiếu nhập batch mở
- `UT-PROC-03`: backend tạo batch nhiều dòng và gom các mặt hàng cùng NCC vào một phiếu nhập batch draft
- `UT-PROC-04`: backend khóa tạo/sửa phiếu `draft/ordered` trên màn `Nhập hàng` cho user không giữ khóa batch, nhưng vẫn cho tiếp bước `received/paid` với phiếu thường đặt trước batch; đồng thời kiểm tra action theo từng phiếu không bị xung đột với collection sync.
- `IT-PROC-02`: giao diện cho user không giữ khóa nhận rồi thanh toán phiếu thường đã đặt trước batch; test khẳng định `EnableMultiuserConflictCheck=true`, phiếu batch khác không chặn hai action này, và xác minh batch lock còn hoạt động qua API manager (user thường không có quyền mở planner).
- `UT-PROC-05`: assignment batch tự release khi phiếu batch bị hủy hoặc đã chuyển sang `received`
- `UT-PROC-07`: batch create hỗ trợ mixed lines `shortage + extra`, vẫn gom đúng theo NCC và chỉ tạo assignment cho dòng shortage
- `UT-PROC-08`: extra row cùng sản phẩm với shortage row phải merge vào cùng phiếu batch/NCC đang xử lý, không tạo extra assignment
- `UT-AUTH-04B`: user thường có permission `procurement_batch_manage` được bắt đầu kỳ gom nhập nhưng vẫn không có quyền chỉnh tồn trực tiếp
- `UT-AUTH-15`: user có `inventory_adjust_manage` được chỉnh tồn trực tiếp và tạo `Phiếu DC` nhưng vẫn không vào được route `Master Admin`
- `UT-CANCEL-01`: duyệt yêu cầu hủy đơn `completed` phải hoàn tồn theo đúng lô, chuyển đơn sang `cancelled` và net báo cáo doanh thu về `0`
- `UT-CANCEL-02`: duyệt yêu cầu hủy phiếu nhập `received/paid` phải rút lại tồn kho, chuyển phiếu sang `cancelled` và net báo cáo chi nhập về `0`
- `UT-CANCEL-03`: backend chặn tạo yêu cầu hủy phiếu nhập khi hàng của lô gốc đã bị dùng mất một phần
- `UT-CANCEL-04`: từ chối yêu cầu hủy không được làm đổi trạng thái chứng từ nguồn
- `UT-AUTH-12C`: route `cancel-request/approve/reject` phải yêu cầu đúng permission `document_cancel_approve`, cập nhật state chung và trả kết quả mail notification
- `ACC-CANCEL-01`: mobile UI cho user gửi `Yêu cầu hủy` từ đơn `Đã xuất hàng` và phiếu `Đã nhập kho`, manager duyệt ngay trên detail, rồi state/tồn kho phải phản ánh đúng sau refresh
- `ACC-QUICK-06`: mobile UI `Xử lý nhanh xuất/nhập hàng` phải khóa form sau khi lưu, đổi nút lưu thành `Đã tạo phiếu`, giữ CTA `Tiếp tục xuất/nhập nhanh` và không tạo duplicate từ cùng một form đã lưu
- `IT-PROC-03`: batch owner thêm extra product trong planner, thấy badge `Ngoài nhu cầu đơn`, tạo phiếu thành công và review chung với shortage row cùng NCC
- `IT-PROC-05`: từ `Xử lý nhập thiếu`, chọn lẫn phiếu nhập và phiếu xuất trong khối phiếu liên quan rồi bấm `Gộp đơn` phải bị chặn và giữ nguyên màn planner

Case mới cho Phase B.4:

- `ACC-PHB-04`: báo cáo tháng và audit chứng từ phản ánh đúng `phiếu trả khách`, `phiếu trả NCC`, `phiếu điều chỉnh tồn`, với phiếu nhập nguồn được seed ở trạng thái `ordered` rồi mới gọi API `Nhập kho`
- `UT-REP-01`: backend report tách riêng sale/purchase với customer return / supplier return / adjustment
- `UT-AUD-03`: receipt history trả về source link và audit message cho 3 loại phiếu Phase B
- `UT-NORM-04`: sync state không persist phiếu nhập nháp rỗng, chỉ lưu draft khi đã có ít nhất một mặt hàng
- `UT-SYNC-03`: chỉ cho sửa `giảm giá khuyến mại` trước thanh toán, và khóa lại sau khi chứng từ đã được đánh dấu thanh toán
- `UT-SYNC-04`: đơn hàng chỉ được thanh toán sau khi đã `Đã xuất hàng`, vẫn cho hủy khi còn `draft`, và khóa luôn nhánh mở lại/hạ thanh toán sau khi đã `cancelled/paid`
- `UT-SYNC-05`: đơn `Chốt đơn` khóa khách hàng nhưng còn sửa được `Địa chỉ giao` và dòng hàng; sync thẳng không được phép tự đổi sang `Đã xuất hàng`
- `UT-SYNC-06`: backend cập nhật thanh toán đơn giản phải persist đúng `payment_status`, `paid_at`, `payment_method`, `payment_note` cho đơn hàng và phiếu nhập
- `UT-ORD-15`: test trực tiếp API backend cho flow `draft -> committed -> completed`
- `IT-PAY-01`: màn `Thanh toán` phải lọc đúng phiếu chưa thanh toán, đánh dấu đã thanh toán cho cả đơn xuất và phiếu nhập, rồi mở lại được phiếu gốc
- `IT-STS-01`: sau `Chốt đơn -> Xuất hàng`, test chuyển sang `Tồn kho` và kiểm tra số lượng mới hiển thị ngay, đồng thời vẫn bắt confirm cho các action trạng thái/xóa/hủy và cho thao tác `Giá chung` ở cả đơn xuất lẫn phiếu nhập

Case regression UI báo cáo:

- `IT-REP-01`: click shortcut `Audit` ở màn `Báo cáo` phải scroll xuống đúng khối `Audit chứng từ`

Case regression điều hướng/detail:

- `IT-NAV-01`: mở giỏ nháp hoặc phiếu nhập từ list phải tự scroll đến khối thông tin của phiếu vừa mở

Case regression feedback UI:

- `IT-UI-01`: toast/thông báo lỗi không phải confirm phải luôn nằm trên `loading overlay`, không bị lớp chờ lưu che mất

Case regression shortcut tồn kho:

- `IT-INV-02`: từ màn `Tồn kho`, bấm `Nhập` khi đang có phiếu nhập `Đã đặt` mở sẵn vẫn phải mở/tạo phiếu nháp phù hợp, không chèn mặt hàng vào phiếu `ordered` đang active

Case regression danh mục công khai:

- `UT-AUTH-16`: API public phải trả cờ `is_low_stock` theo ngưỡng tồn của sản phẩm.
- `UT-AUTH-17`: bỏ bật `is_public` qua API cập nhật phải lưu được trạng thái và loại sản phẩm khỏi danh mục công khai.
- `IT-PUB-01`: Public ProductList phải nạp JS kèm version cache-busting và phân biệt đúng `Có sẵn / Sắp hết / Sắp về / Hết hàng`.
- `IT-PUB-02`: sửa chi tiết sản phẩm phải bỏ chọn/lưu được `Hiển thị trên Web (Public)`, ẩn khỏi danh mục public và đọc lại đúng checkbox.
- `IT-PUB-03`: Public ProductList phải xác định đúng trạng thái hết hàng khi tồn kho nhỏ hơn đơn vị nhỏ nhất (theo quy đổi hoặc cơ sở).
- `UT-LUN-01` đến `UT-LUN-03`: chuyển đổi ngày âm lịch Việt Nam qua ngày Tết, tháng nhuận và kiểm tra input không hợp lệ.
- `IT-PUB-04`: danh mục công khai hiển thị lời nhắc ngày âm lịch và giữ lời nhắc trong viewport khi cuộn.
- `IT-PUB-05`: API danh mục công khai trả ngày âm lịch, ngày mục tiêu mùng 1/15 và cờ hiển thị nhất quán với số ngày còn lại.
- `IT-PUB-06`: danh mục công khai ẩn dải nhắc khi còn hơn 7 ngày tới mùng 1 hoặc 15 âm lịch.
- `UT-LUN-04` và `UT-LUN-05`: bộ tính ngày mục tiêu trả đúng số ngày đến mùng 1/15, bao gồm trường hợp mục tiêu là hôm nay, và từ chối input không hợp lệ.

Case hồi quy thông báo đơn online:

- `IT-ORDER-01`: khách gửi đơn mới qua API public thì backend tự đồng bộ, hiện số chưa xem ở chuông; số báo còn sau khi tải lại và được xóa khi mở danh sách `Đơn hàng`.

Case mới cho Issue 70:

- `UT-INVSORT-01`: product metadata hạn dùng/bảo quản và metric ưu tiên tồn kho được chuẩn hóa đúng, không tính nhầm trả NCC hoặc điều chỉnh tồn vào demand
- `UT-INVSORT-02`: master CSV và seed pipe-format hỗ trợ `shelf_life_days` / `storage_life_days`, đồng thời vẫn nhận file cũ
- `IT-INV-SORT-01`: dropdown sort nằm trong pagination mobile và sắp đúng theo tồn, giá trị tồn, ưu tiên, hạn còn lại
- `IT-INV-SORT-02`: dropdown sort vẫn nằm trong pagination desktop cùng page-size picker
- `IT-PROD-LIFE-01`: màn `Sản phẩm` lưu được metadata hạn dùng/bảo quản bằng inline edit và render lại đúng nhãn

Case mới cho Issue 153 (Tách cấu hình check multiuser conflict):

- `UT-SYNC-02B`: bỏ qua kiểm tra xung đột đồng thời khi `EnableMultiuserConflictCheck` cấu hình tắt (`False`)

Case mới cho Issue 174 (Nút xóa nhanh cho các ô list input):

- `IT-LIST-01`: kiểm tra nút xóa nhanh (clear button) tự động hiển thị khi gõ chữ và xóa trắng ô nhập khi bấm trên các ô nhập dạng list input (có liên kết datalist).

Case mới cho Issue 175 (Nút Xuất tất cả ở màn Tồn kho):

- `IT-INV-03`: kiểm tra nút `Xuất tất cả` ở form Chỉnh tồn trực tiếp màn Tồn kho: yêu cầu quyền Admin, báo lỗi khi chưa chọn sản phẩm hoặc sản phẩm hết hàng, hiển thị confirm dialog và xuất toàn bộ tồn kho để giảm tồn về 0 sau khi xác nhận.

## Issue 37: Master Admin sửa chứng từ đã khóa

- `UT-ADM-EDIT-01..05` trong `tests/test_app.py`: quyền/lý do/trạng thái thanh toán; điều chỉnh sổ tồn của đơn đã xuất và phiếu đã nhận; thay mặt hàng; giữ nguyên khách/NCC; chặn giảm hàng đã bị tiêu thụ; xóa mặt hàng nhập còn nguyên tồn và vẫn hủy được phiếu nhập sau đó.
- `IT-ADM-EDIT-01` trong `tests/integration/test-admin-edit.spec.js`: tạo phiếu nhập đã nhận và đơn đã xuất qua API quick-create để sinh ledger hợp lệ, mở đúng route admin bằng `openAdminPage`, sửa ghi chú qua chế độ Master Admin, rồi kiểm tra response và dữ liệu đã lưu qua API state.
- Chạy unit tập trung: `python -m unittest tests.test_app.InventoryStoreTests.test_ut_admin_edit_01_locked_purchase_success_and_ledger_adjustment tests.test_app.InventoryStoreTests.test_ut_admin_edit_02_locked_order_success_and_ledger_adjustment tests.test_app.InventoryStoreTests.test_ut_admin_edit_03_role_and_reason_validation tests.test_app.InventoryStoreTests.test_ut_admin_edit_04_item_changes_and_customer_supplier_immutability tests.test_app.InventoryStoreTests.test_ut_admin_edit_05_remove_unused_received_purchase_item_updates_ledger`.
- Chạy browser integration: `node node_modules/@playwright/test/cli.js test tests/integration/test-admin-edit.spec.js --grep IT-ADM-EDIT-01` (gọi runner cục bộ trực tiếp, không cần `npx` global).

## Lưu ý

- App runtime thật vẫn chỉ cần `Python stdlib + SQLite`
- `Node.js` và `Playwright` chỉ cần cho bộ test integration
- Nếu sửa workflow, label, selector hoặc menu, hãy cập nhật test tương ứng
- Nếu thêm hoặc đổi workflow nghiệp vụ, hãy cập nhật luôn checklist acceptance để người test và agent dùng chung một chuẩn
- Nếu thêm test mới, hãy đặt mã case ở đầu tên test hoặc method name để có thể lọc theo mã
- Nếu thêm/sửa/xóa mã test, hãy cập nhật đồng thời `docs/TEST_CASE_INDEX.md` và `docs/TEST_CASE_DESCRIPTIONS.md`
- Việc bổ sung tài liệu test phải được ghi trực tiếp vào repo để dùng lại cho mọi máy và mọi session, không chỉ nhắc tạm trong một lần làm việc
- Nếu cần điều tra lỗi sync nhiều máy, có thể bật `debug.sync_state=true` trong `data/system_config.json` để xem log `/api/state` ở console server và browser

## Regression Issue 133: đổi đơn vị qua lại

Chạy `npm run test:integration -- tests/integration/unit-quantity-roundtrip.spec.js`.

- `IT-UNIT-01`: giỏ xuất; `IT-UNIT-02`: phiếu nhập. Sau khi chọn 2 đơn vị quy đổi, mỗi ca còn xác nhận UI hiển thị thành tiền bằng 2 × giá của đơn vị quy đổi.
- Cả hai chạy trên viewport mobile và DB fixture tạm: đổi lặp giữa hệ số 1, 20, 3, 0.5; bảo toàn lượng cơ sở khi làm tròn; sửa số lượng rồi đổi tiếp; lưu, tải lại và đổi về đơn vị gốc.
- Kiểm tra API state giữ lượng cơ sở và snapshot đơn vị, kể cả lưu khi số hiển thị là `0.3333`.

### Issue 133: lưu riêng dòng đơn xuất và vị trí nút chuyển trạng thái

- `IT-UNIT-03` trong `tests/integration/unit-quantity-roundtrip.spec.js`: seed đơn nháp và lịch sử đơn đã hủy/đã xuất có khách trống, dòng SL=0; lưu dòng nháp qua `POST /api/carts/item`, kiểm tra không gửi collection `carts`/`purchases` hoặc PUT state. Xác nhận các đơn lịch sử không đổi và API từ chối sửa đơn đã hủy. Kiểm tra editor nằm trong panel đơn, phía trên toolbar trạng thái trên viewport mobile.
- `UT-UNIT-01..07` trong `tests/test_cart_item_update.py`: ngoài kiểm tra lưu riêng dòng và snapshot đơn vị, xác nhận tiền nhập/xuất dùng số lượng theo đơn vị được chọn; tồn kho dùng số lượng cơ sở; giá vốn lô nhập được quy về giá cơ sở.
- Chạy backend tập trung: `python -m unittest discover -s tests -p test_cart_item_update.py`.

### Issue 177: Chuyển đổi đơn vị chính của sản phẩm dành cho Admin

- `UT-BASEUNIT-01..07` trong `tests/test_change_base_unit.py`: kiểm tra chuyển đổi đơn vị cơ sở (Base Unit) của sản phẩm, bao gồm tính toán lại tỷ lệ giá nhập/giá bán, ngưỡng tồn, biến động sổ kho (`transactions`), lô hàng (`inventory_batches`), phân bổ lô (`inventory_batch_allocations`), chi tiết phiếu kho (`inventory_receipt_items`), giỏ hàng chờ xuất (`cart_items`), phiếu nhập chờ (`purchase_items`), thang quy đổi đơn vị phụ (`product_unit_conversion`), bảo toàn tính hai chiều (reversibility), kiểm tra validation và quyền Admin ở API `POST /api/products/<id>/change-base-unit`.
- Chạy backend tập trung: `python -m unittest tests/test_change_base_unit.py`.

### Test email trong Master Admin

- `UT-AUTH-18`: API đọc/sửa cấu hình mail chỉ cho Master Admin gọi, giữ password khi trường nhập trống, cho phép cập nhật password nhưng không trả password; mock SMTP để không gửi email thật.
- `ACC-ADM-04`: test UI trong `tests/integration/admin.spec.js` mock API để xác nhận cấu hình được tải lên form, môi trường tải được báo, nút tải lại nạp lại cấu hình, password được che, lưu cấu hình, confirm, kết quả và thông tin SMTP/người nhận/thời điểm hiển thị; không gửi email thật.

### Suite Release Verification v4.5.0 (`IT-REL-450`)

- `tests/integration/release-v450-ops.spec.js`: kiểm tra gói gọn flow vận hành Issues #186–#189 (`v4.2.0`–`v4.5.0`) trên UI + API (tab tồn kho/cảnh báo hạn/kiểm kê, công nợ partial payment, cập nhật khách hàng, Zalo bill, chi phí vận hành + lãi ròng, đồng bộ đơn vị phụ).
- Chạy: `npx playwright test tests/integration/release-v450-ops.spec.js --reporter=line`
- Verify trên Staging: `python scripts/verify_staging_release_v450.py`

### Phân biệt đơn online và đơn nhập tại hệ thống (`IT-ORD-10`)

- `tests/integration/order-source-badge.spec.js`: kiểm tra nhãn `Online` / `Hệ thống` trên danh sách đơn, row `Nguồn đơn` trong `Detail` và bộ lọc `#orderSourceFilter`.
- Chạy: `npx playwright test tests/integration/order-source-badge.spec.js --reporter=line`

### Lọc và tìm kiếm thông tin thanh toán (`IT-PAY-02`)

- `tests/integration/payments-search-filters.spec.js`: kiểm tra lọc theo trạng thái (`Chưa thanh toán / Thanh toán một phần / Đã thanh toán / Tất cả`), phương thức thanh toán, khoảng ngày (`Từ ngày / Đến ngày`), từ khóa tìm kiếm và nút `Đặt lại`.
- Chạy: `npx playwright test tests/integration/payments-search-filters.spec.js --reporter=line`

### UI Xuất biếu/tặng 0đ (`IT-QUICK-08`)

- `tests/integration/quick-sale-gift-zero.spec.js`: kiểm tra checkbox `Biếu/tặng 0đ` trong Xử lý nhanh xuất hàng tự đặt giá = `0`, gắn nhãn `Biếu 0đ` và lưu đơn `0đ` thành công.
- Chạy: `npx playwright test tests/integration/quick-sale-gift-zero.spec.js --reporter=line`

### UI Nút Bill Zalo (`IT-ORD-11`)

- `tests/integration/order-zalo-bill.spec.js`: kiểm tra nút `Bill Zalo` trên thẻ đơn hàng và panel Detail gọi `GET /api/orders/<id>/zalo-bill` và copy mẫu bill thành công.
- Chạy: `npx playwright test tests/integration/order-zalo-bill.spec.js --reporter=line`

### UI Thanh toán từng phần & Tổng hợp công nợ (`IT-PAY-03`)

- `tests/integration/payments-partial-debts.spec.js`: kiểm tra nhập số tiền trả từng phần (`Lưu trả một phần`), hiển thị số tiền đã trả/còn lại và mở bảng `Tổng hợp công nợ` (`/api/reports/debts`).
- Chạy: `npx playwright test tests/integration/payments-partial-debts.spec.js --reporter=line`

### UI Chi phí vận hành & Lãi ròng (`IT-REP-02`)

- `tests/integration/reports-net-profit-expenses.spec.js`: kiểm tra thêm chi phí vận hành, cập nhật thẻ `Chi phí vận hành` / `Lãi ròng`, và xóa chi phí trên màn `8. Báo cáo`.
- Chạy: `npx playwright test tests/integration/reports-net-profit-expenses.spec.js --reporter=line`

### UI Cảnh báo HSD & Phiếu kiểm kê theo đợt (`IT-INV-04`)

- `tests/integration/inventory-expiry-stocktake.spec.js`: kiểm tra mở cảnh báo lô sắp hết hạn (`/api/inventory/expiring-batches`) và tạo phiếu kiểm kê theo đợt (`/api/inventory/stocktake`) trên màn `1. Tồn kho`.
- Chạy: `npx playwright test tests/integration/inventory-expiry-stocktake.spec.js --reporter=line`

