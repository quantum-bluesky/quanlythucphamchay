# AGENTS.md

## Quy tắc bắt buộc cho Agent

Trước khi sửa code hoặc chạy test, Agent phải đọc [AGENT_RULES.md](AGENT_RULES.md) và các module rule chi tiết trong `docs/agent-rules/` dưới đây. Việc tách nhỏ giúp mỗi file rule luôn nằm dưới ngưỡng giới hạn đọc (24 KB) và không bị cắt bớt:

- [docs/agent-rules/architecture_and_db.md](docs/agent-rules/architecture_and_db.md): Stack, cấu trúc module, nguồn sự thật nghiệp vụ, logging, quy ước kiểm tra & migration DB thực tế, mobile UX và chuẩn UTF-8.
- [docs/agent-rules/git_and_versioning.md](docs/agent-rules/git_and_versioning.md): Quy ước tạo branch/commit theo Issue, chọn base branch, và quy tắc tăng version `x.y.z` (`data/system_config.json`) + `data/js_asset_versions.json`.
- [docs/agent-rules/testing_and_deploy.md](docs/agent-rules/testing_and_deploy.md): Cách chạy app, kiểm tra bắt buộc (`node --check`, `py_compile`, unit/integration tests), tooling, và quy trình vận hành/deploy Staging & Production.

## Mục tiêu project

Ứng dụng quản lý thực phẩm chay chạy bằng Flask + Waitress + SQLite + SPA frontend (`InventoryStore` xử lý dữ liệu/nghiệp vụ, không dùng ORM; `http.server` legacy giữ làm rollback).

- Giữ app chạy được ngay bằng `python app.py`
- Ưu tiên luồng nghiệp vụ thật cho cửa hàng nhỏ trên mobile
- Thay đổi nhỏ, đúng chỗ, tránh phá dữ liệu đang dùng; không bỏ quên migration trong `_initialize_schema()` và tương thích ngược
- Luôn giữ đồng bộ giữa code, `SCREEN_HELP` trong app và tài liệu người dùng/thiết kế/test
- Khi sửa file client `.js`, giữ cơ chế cache-busting (`version-chính.N` trong `data/js_asset_versions.json`)
- Khi sửa code, comment `#Issue...` hoặc giải thích ý nghĩa trực tiếp trong code; nếu yêu cầu mới làm lệch tài liệu design/business flow, phải confirm rõ với user trước khi sửa

## Quy trình nhận task mới

1. Đọc file liên quan và [AGENT_RULES.md](AGENT_RULES.md).
2. Đọc `docs/SCREEN_DESIGN.md`, `docs/DB_DESIGN.md`, `docs/BUSINESS_FLOW.md` (và `docs/*_DESIGN.md` liên quan) nếu đụng UI / workflow / hiển thị / dữ liệu.
3. Nếu là Issue: áp dụng [docs/agent-rules/git_and_versioning.md](docs/agent-rules/git_and_versioning.md) (tạo đúng branch `codex/{IssueNo}_{IssueName}` trước khi sửa code).
4. Sửa code, giữ thay đổi tối thiểu, đúng nguồn gốc.
5. Chạy kiểm tra cú pháp & test theo [docs/agent-rules/testing_and_deploy.md](docs/agent-rules/testing_and_deploy.md).
6. Cập nhật `SCREEN_HELP`, `README.md`, `docs/*` (gồm `docs/TESTING.md`, `docs/TEST_CASE_INDEX.md`, `docs/TEST_CASE_DESCRIPTIONS.md` nếu đụng test).
7. Tăng version ở `data/system_config.json` (và `data/js_asset_versions.json` nếu có đổi JS) trước khi commit Issue.

## Prompt khởi động nhanh

```text
Read AGENTS.md, AGENT_RULES.md, docs/agent-rules/architecture_and_db.md, docs/agent-rules/git_and_versioning.md, and docs/agent-rules/testing_and_deploy.md first.
Keep changes minimal, preserve mobile UX, and run node --check static/app.js plus python -m py_compile app.py before finishing.
```
