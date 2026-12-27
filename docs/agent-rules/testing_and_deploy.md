# Chạy App, Kiểm tra, Tooling & Deploy Staging/Production

Tài liệu này được tách từ `AGENTS.md` để giữ mỗi file rule dưới ngưỡng 24 KB.

## 1. Cách chạy App

- Test (mặc định `data/system_config.json`): `python app.py` (rollback handler cũ: `python app.py --http-backend legacy` hoặc `APP_HTTP_BACKEND=legacy`).
- Production (`data/system_config.production.json`): `$env:APP_ENV="production"; python app.py` (PowerShell) hoặc `APP_ENV=production python app.py` (Linux/bash).
- Host/port cụ thể: `python app.py --host 0.0.0.0 --port 8000`
- Xem config runtime: `python app.py config`
- Khởi tạo dữ liệu: `python app.py init` hoặc `python app.py init --reset`

## 2. Kiểm tra bắt buộc sau khi sửa

Tối thiểu phải chạy:

```bash
node --check static/app.js
python -m py_compile app.py
```

- Khi sửa backend hoặc schema, chạy unit test qua summary wrapper:
  `python scripts/run_tests_summary.py unit` (hoặc `npm run test:unit:summary`; đầy đủ: `python -m unittest discover -s tests`).
- Khi sửa workflow UI, menu, selector, sync state hoặc điều hướng, chạy thêm integration test:
  `source .venv/bin/activate && npm run test:integration:summary` (hoặc `python scripts/run_tests_summary.py integration`; config ở `playwright.config.js` và `tests/integration/run_test_server.py`).
- Nếu không chạy được test, phải nói rõ lý do trong báo cáo cuối.
- Nếu thêm/sửa test case hoặc test spec, cập nhật ngay `docs/TESTING.md`, `docs/TEST_CASE_INDEX.md`, `docs/TEST_CASE_DESCRIPTIONS.md`.

## 3. Tooling & môi trường

- Không thêm package runtime ngoài nếu chưa thật cần; Flask/Waitress cài từ `requirements.txt`, không cài ORM.
- Nếu phát hiện thiếu tool/dependency (ví dụ `PyYAML` cho workflow Git Issue / `quick_validate.py`), đề xuất bổ sung và cập nhật vào script setup + tài liệu setup/test/deploy để máy khác dùng lại an toàn.
- Trên Windows, nếu thiếu lệnh Unix (`grep`, `tail`, `head`...), ưu tiên dùng tool của Agent (`grep_search`, `view_file`) hoặc PowerShell (`Select-String`, `Get-Content`), đồng thời hướng dẫn user cài Git Bash / GnuWin32 / WSL nếu cần.

## 4. Vận hành & Deploy Staging/Production từ môi trường Agent

- **Thứ tự môi trường**: mọi thao tác dữ liệu và kiểm chứng phải chạy trên **Staging** trước, chỉ đẩy lên **Production** sau khi người dùng xác nhận.
- **Biến môi trường** (cấu hình sẵn trong Antigravity Environments & Network Secrets):
  - Staging (mặc định): `STAGING_APP_URL`, `STAGING_ADMIN_USER`, `STAGING_ADMIN_PASSWORD`
  - Production (chỉ dùng khi `--env prod` / `REMOTE_ENV=prod`): `PROD_APP_URL`, `PROD_ADMIN_USER`, `PROD_ADMIN_PASSWORD`
  - Deploy Staging qua API: `API_DEPLOY_URL` + `DEPLOY_API_TOKEN` (Authorization Bearer qua proxy), `site_id=qltp`.
- **Cách thực thi** (`scripts/remote_ops.py`):
  - Kiểm tra Staging: `python scripts/remote_ops.py status`
  - Kiểm tra Production: `python scripts/remote_ops.py --env prod status`
  - Kiểm tra trạng thái deploy Staging: `python scripts/remote_ops.py deploy-staging --site-id qltp --mode status`
  - Deploy code mới trên `dev` lên Staging: `python scripts/remote_ops.py deploy-staging --site-id qltp --mode stream`
- **Đồng bộ `data/system_config.production.json` khi deploy**:
  - Do `version` và config runtime ở Staging/Production (`APP_ENV=production`) được đọc từ `data/system_config.production.json` trên server đích, khi deploy cần đồng bộ `version` (và các config mới nếu có) trong `data/system_config.production.json` trên server tương ứng với `data/system_config.json`, nhưng **tuyệt đối không đưa `data/system_config.production.json` vào git** (đã ignore bởi `data/*` trong `.gitignore`).
  - Lưu ý: từ môi trường VM của Agent, API `deploy-staging` chỉ thực hiện `git pull` & restart service `qltp`; nếu server Staging bật `APP_ENV=production`, cần đảm bảo script deploy hoặc thao tác trên server đồng bộ trường `version` của `data/system_config.production.json`.
- **Bảo mật**: tuyệt đối không in/log giá trị mật khẩu, token hoặc URL nhạy cảm ra console hay commit vào git.
