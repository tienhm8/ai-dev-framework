# Service security report template

One file per backend service, written by every API security review of that service: `docs/outputs/security/security-<service>.md`. `<service>` is the service name used in the project's API inventory when it has one, otherwise the `be_repo` name in `project.yaml`. The first review creates the file; a later review updates the same file (rows, status, history) and does not create a new one.

- Write the text in the team's language (Vietnamese by default); keep identifiers, paths, and standard IDs as they are. Redact evidence: no tokens, passwords, keys, personal data, or internal hostnames.
- **Public or private.** Public: no authentication guard reaches the route (no `@Authorization()` on the route or controller, a commented-out one, or a guard that lets anonymous requests through). Private: behind a guard; the Guard / Role column copies the decorator and the roles or permission it declares.
- **Every route in scope has a row**, including "Không phát hiện", so the file shows what was covered. Routes outside the scope of this review go to section 5.
- **Thành phần FE**: one line per caller, `<repo>` · `<file>:<line>` (service function) · `<page path>` (đăng nhập / ẩn danh) · `<component or form file>`. Separate several callers with `<br>`. Another service as caller: `<repo>` · `<file>:<line>` (service). Nothing found: "Không tìm thấy (grep `<segment>`)" ([callers of a route](../references/api-consumers.md)).
- **Mức độ**: the shared scale (Critical, High, Medium, Low, Info) in [severity and report](../../code-review/references/severity-and-report.md), the highest finding on the route; `—` when nothing was found.
- **Vấn đề bảo mật**: one short line per problem, prefixed `BE:` or `FE:` (the form or page in the Thành phần FE column); details in section 3.
- **Giải pháp đề xuất**: `BE:` and `FE:` lines, the recommended option first. When the owner must choose (sign-in or a public route with controls; release order), list the options and mark one `(đề xuất)`.
- **Mã**: the project's finding code when it has one, otherwise `SEC-<NN>` numbered within the file ([finding template](security-finding.md)).
- **Trạng thái**: `Cần xác minh` / `Đã xác minh` (traced through code or reproduced locally) / `Đã sửa` (`<repo>` `<commit>`, recorded by a later review) / `Chấp nhận rủi ro` (who decided, date). AI does not close a finding; a human does.

```markdown
# Rà soát bảo mật: <service>

| Mục | Nội dung |
|---|---|
| Repo BE | `<repo>` · nhánh `<branch>` · `<sha>` |
| Repo FE đã đối chiếu | `<repo>` · nhánh `<branch>` · `<sha>` (một dòng cho mỗi repo) |
| Nguồn danh sách route | `<API inventory file>`, hoặc grep controller (`@Controller`, `@Get`, `@Post`...) |
| Chuẩn áp dụng | OWASP Top 10:2025 · API Security Top 10:2023 · ASVS 5.0.0 (mức L2 nếu dự án không đặt mức khác) |
| Lần rà soát gần nhất | <yyyy-mm-dd> |

## Tóm tắt

| Nhóm | Số route | Critical | High | Medium | Low | Info | Không phát hiện |
|---|---:|---:|---:|---:|---:|---:|---:|
| API public | | | | | | | |
| API private | | | | | | | |

Rủi ro chính (Critical và High trước, mỗi dòng một ý):
- ...

## 1. API public

| # | Method | Path | Handler | Thành phần FE | Mức độ | Vấn đề bảo mật | Giải pháp đề xuất | Mã | Trạng thái |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | `<METHOD>` | `<path>` | `<handler>` · `<file>:<line>` | `<repo>` · `<file>:<line>` · `<page>` (ẩn danh) · `<form>` | High | BE: ...<br>FE: ... | BE: ... (đề xuất)<br>FE: ... | `SEC-01` | Cần xác minh |

## 2. API private

| # | Method | Path | Guard / Role | Handler | Thành phần FE | Mức độ | Vấn đề bảo mật | Giải pháp đề xuất | Mã | Trạng thái |
|---:|---|---|---|---|---|---|---|---|---|---|
| 1 | `<METHOD>` | `<path>` | `@Authorization()` · `<role>` | `<handler>` · `<file>:<line>` | `<repo>` · `<file>:<line>` · `<page>` · `<form>` | — | Không phát hiện | — | — | Đã xác minh |

## 3. Chi tiết phát hiện

Một khối cho mỗi mã, theo mẫu phát hiện của skill `owasp` (`templates/security-finding.md`), Critical trước. Một mã áp dụng cho nhiều route thì liệt kê đủ các route đó.

## 4. Đề xuất (advisory)

CI/CD Top 10, SAMM, yêu cầu ASVS L3, hardening, tài liệu bảo mật còn thiếu, vấn đề FE không gắn với route nào của service này. Không phải phát hiện.

## 5. Chưa rà soát và giả định

Route, repo FE hoặc bên gọi chưa xem được và lý do; giả định đã dùng; câu hỏi cho chủ hệ thống.

## 6. Lịch sử rà soát

| Ngày | Phạm vi | Revision BE / FE | Thay đổi so với lần trước |
|---|---|---|---|
| <yyyy-mm-dd> | <API public / private / route cụ thể> | `<sha>` / `<sha>` | Tạo mới |
```
