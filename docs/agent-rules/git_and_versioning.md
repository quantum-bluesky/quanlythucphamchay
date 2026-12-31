# Quy ước Git theo Issue & Tăng Version

Tài liệu này được tách từ `AGENTS.md` để giữ mỗi file rule dưới ngưỡng 24 KB.

## 1. Quy ước Git theo Issue

- Mỗi Issue phải có branch riêng và commit riêng; không gộp 2 Issue vào cùng 1 branch hoặc cùng 1 commit.
- Các Issue con `xxx.y` (vd: `155.1`, `155.2`) gom lại vào cùng 1 Issue `xxx`.
- Sau khi xong từng Issue, báo rõ: branch đã tạo, commit hash, các file đã sửa, cách test đã chạy.

### Chọn base branch

- Fix lại/chỉnh sửa bổ sung cho Issue vừa làm xong (chưa có nhánh mới đè lên): tiếp tục checkout và commit trực tiếp trên chính branch của Issue cũ đó, không tạo branch mới.
- Nhiều Issue liên tiếp có chủ đích kế thừa Issue trước: branch mới tạo từ branch Issue gần nhất vừa hoàn thành.
- Issue mới độc lập: branch mới tạo từ branch gốc hiện hành được dùng làm base (vd: `dev`).
- Nếu worktree đang dở dang, conflict hoặc chưa rõ phụ thuộc, phải confirm lại trước khi tạo branch.

### Đặt tên branch

- Format bắt buộc: `codex/{IssueNo}_{IssueName}`
- Chuẩn hóa `IssueName`: thay dấu cách, `,`, `:` bằng `_`; loại ký tự không hợp lệ trong tên branch Git; đổi `_-_` thành `-`; giữ nguyên chữ có dấu nếu Git chấp nhận.
- Ví dụ: Issue `129` `Màn xử lý thiếu: Loại bỏ các mục hiển thị trùng lặp` -> `codex/129_Màn_xử_lý_thiếu_Loại_bỏ_các_mục_hiển_thị_trùng_lặp`.

### Thực thi Git

- Tạo đúng branch của Issue trước khi sửa code.
- Hoàn thành code và test cơ bản xong mới commit cho đúng Issue tương ứng; không amend/nhét thay đổi Issue khác vào commit đã tạo trừ khi user yêu cầu.
- Nếu Issue phụ thuộc branch Issue trước, nêu rõ branch base khi báo cáo.
- Tuyệt đối không tự ý đưa các file untracked/ngoài git đã có sẵn từ trước (không phải do quá trình code sinh ra) vào commit nếu chưa được user xác nhận.

## 2. Quy ước tăng Version theo Issue

- Version runtime chính lưu ở `data/system_config.json` theo format `x.y.z`.
- Version asset JS build quản lý riêng ở `data/js_asset_versions.json` tạo version đầy đủ dạng `x.y.z.n` (`n` tự tăng theo lần đổi nội dung trong cùng version chính, bỏ qua khác biệt `CRLF/LF`, reset về `1` khi version chính đổi).
- Mỗi Issue sau khi fix xong phải tự tăng đúng `version chính` trong `data/system_config.json` và đưa vào commit của chính Issue đó; không dồn nhiều Issue vào 1 lần tăng version.

### Phân loại mức độ Issue

- **Issue nhỏ** (`z -> z+1`): sửa hẹp, ít file, không đổi workflow chính, không đổi schema (`x.y.(z+1)`).
- **Issue trung bình đến khá lớn** (`y -> y+1`, reset `z=0`): đụng nhiều file/lớp backend-frontend-docs-test, đổi workflow đáng kể trong 1 phạm vi chức năng, thêm permission/audit/UI flow/API flow/migration nhỏ tương thích ngược (`x.(y+1).0`).
- **Issue rất lớn** (`x -> x+1`, reset `y=0, z=0`): đổi kiến trúc/workflow lớn trên nhiều domain, migration lớn, thay đổi diện rộng nhiều màn hoặc release cấp major (`(x+1).0.0`).
- Nếu mức độ chưa rõ hoặc tranh luận giữa `z` và `y`, thiên về mức cao hơn để tránh under-version.
- Nếu sửa file `.js`, ngoài tăng `version chính` ở `data/system_config.json`, phải cập nhật đúng manifest `data/js_asset_versions.json`.
- Khi báo cáo xong từng Issue, nêu luôn version trước và version sau. Mỗi branch trong chuỗi tách riêng tự tăng từ base branch thực tế của chính nó.

### Quy tắc khi Rebase nhánh dài hạn (vd: nhánh Phase 2) lên `dev`

- Khi rebase một nhánh đã từng deploy lên Staging/Production (ví dụ `codex/pha2_Manager_Operations_Portal_clean`) để nhận thêm các thay đổi mới từ `dev`:
  1. **Bắt buộc tăng `version` trong `data/system_config.json`** (ít nhất `z -> z+1`, ví dụ `4.6.0` → `4.6.1`) nếu nhánh đó đã từng deploy với version cũ, không giữ lại số version cũ gây trùng `?v=x.y.z.1`.
  2. **Chạy lại `JavaScriptAssetVersionManager(...).refresh_all()` để đồng bộ `data/js_asset_versions.json`** khớp với `version` mới, đảm bảo trình duyệt tự phá cache JS cũ ngay sau khi deploy.
  3. Kiểm tra lại `tests/test_js_asset_versions.py` trước khi push `--force-with-lease`.
