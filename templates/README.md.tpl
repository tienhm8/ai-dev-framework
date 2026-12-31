# {{PROJECT_NAME}}

Dự án `{{PROJECT_SLUG}}` dùng AI Dev Framework (Spec-Driven Development).

## Load skill theo prompt

Hook `UserPromptSubmit` đọc `.claude/hooks/skill-routing.json` bắt buộc Claude load skill khi prompt khớp mẫu bên dưới. Hook quét **mọi** prefix trong prompt để sử dụng skill tự động phù hợp

| Prompt | Skill |
|---|---|
| `commit` / `push`, `tạo commit`, `tạo branch` / `tạo nhánh`, `push code` / `đẩy nhánh` | `commit` |
| `hotfix`, `rebase`, `cherry-pick`, `resolve conflict`, `merge develop`, `tạo release` / `tạo tag` | `commit` (mở `references/gitflow.md`; AI không merge, không tạo tag) |
| `tạo pr` / `tạo mr` / `tạo pull request` / `tạo merge request` | `pr-create` (PR/MR của chính mình, luôn ở trạng thái Draft) |
| `be:` | `be` (tự nạp thêm `aisoft-backend-coding` nếu đã cài và repo dựng từ aisoft-backend) |
| `fe:` | `fe` |
| `review:` / `review code` / `review diff` / `review thay đổi` / `review nhánh` / `review <URL>` / `review pr` / `review mr` / `review pull request` / `review merge request` | `code-review` (+ `pr-review` nếu prompt nhắc đến PR/MR hoặc có link `/pull/`, `/merge_requests/`; cụm `tạo PR` không tính) |
| `db:` / `database:` | `db-design` + skill của database engine (`postgresql` / `mongodb` / `redis`) |
| `task:break <scr_*_raw.md>` / `task:break:<scr_*_raw.md>` (đường dẫn hoặc chỉ tên file); dự án chỉ có prototype: `task:break <mã màn>` | `task-break` (tính năng mới: cần SRS, prototype hoặc cả hai) |
| `cập nhật mô tả PR` / `cập nhật PR` / `xử lý` hoặc `sửa theo comment review` (PR/MR của chính mình) | `pr-update` (không bao giờ đánh dấu Ready, approve, resolve thread hay merge) |
| `context:` / `điền tech.md` / `cập nhật modules.md` / `cập nhật integrations.md` | `project-context` (chỉ ghi ba file context; repo chỉ đọc) |
| `test:` | `testing` |
| `migration:` / `migrate:` | `db-migration` + skill của database engine |
| `security:` / `sec:` / `owasp:` / `security review` / `security audit` / `rà soát bảo mật` / `kiểm tra bảo mật` / `đánh giá bảo mật` | `owasp` (phân loại theo OWASP Top 10:2025 + API Security Top 10:2023, đối chiếu ASVS 5.0.0, mặc định mức L2, hướng sửa theo Cheat Sheet Series; SAMM và CI/CD Top 10 chỉ là đề xuất. Chỉ thêm `authentication` / `authorization` khi phạm vi chạm tới chúng) |
| `fix: <TICKET-ID hoặc file BUG> [mô tả]` / `fix: <mô tả lỗi + ảnh màn hình> mong muốn: <kết quả>` / `bug:` / `sửa lỗi:` | `quick-fix` (sửa lỗi không cần task, SRS hay prototype; cần nơi xảy ra, hiện tượng và kết quả mong muốn; dừng và hỏi nếu lỗi không nhỏ hoặc thực chất là tính năng mới) |
| `code: TASK-<code>-<NN>` / `implement: TASK-<code>-<NN>` / `implement TASK-<code>-<NN>` / `triển khai TASK-...` | `code-generation` (đọc task trước; dừng lại và báo dòng Block nếu task có) |

## Đề xuất

Cấu hình model và effort nên dùng cho từng lệnh:

| Lệnh | Model | Effort |
|---|---|---|
| `task:break` | Opus | medium |
