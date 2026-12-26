# Security finding and report template

One block per finding, fields in this order. Write the text in the team's language (Vietnamese by default); keep identifiers, paths, and standard IDs as they are.

- **Code**: the project's finding code when it has one (a security review file, a ticket); otherwise `SEC-<NN>`, numbered within the report. Never invent a code in someone else's numbering scheme.
- **Where it goes**: an API review of a service writes each block into section 3 of the [service report](security-service-report.md). Any other review (a diff, CI, a pattern across repos) answers in the reply, or in `docs/outputs/security/<scope>_<yyyymmdd>.md` when the user asks to save it. A review file supplied in `docs/inputs/` belongs to its author and is not edited.
- **Evidence** is redacted: no tokens, passwords, keys, personal data, or internal hostnames.

```markdown
### <Mã>: <tiêu đề ngắn>

| Trường | Nội dung |
|---|---|
| Repo | `<repo>` (một dòng cho mỗi repo khi cùng một mẫu lặp lại) |
| Vị trí | `<file>:<line>`; đường đi entry point → sink nếu có nhiều bước |
| Endpoint | `<METHOD> <path>` hoặc `<service>.<rpc>` (nếu có) |
| Thành phần FE | Mỗi bên gọi một dòng: `<repo>` · `<file>:<line>` (hàm service) · trang (đăng nhập / ẩn danh) · component hoặc form; service khác gọi tới cũng ghi ở đây ([callers](../references/api-consumers.md)); "Không tìm thấy (grep)" kèm lệnh đã chạy |
| Mô tả | Sai ở đâu, 1–3 câu |
| Điều kiện kích hoạt | Ai (ẩn danh / mọi người dùng đã đăng nhập / vai trò X) gửi gì tới đâu |
| Tác động | Dữ liệu hoặc năng lực nào bị lộ hay bị thay đổi, phạm vi bao nhiêu |
| Mức độ | Critical / High / Medium / Low / Info, một dòng lý do (khả năng × tác động) |
| Phân loại | `A01:2025` · `API1:2023` (nếu là endpoint) · `CWE-<n>` (tùy chọn) |
| Yêu cầu ASVS | `v5.0.0-<ch>.<sec>.<req>` [L1/L2] chưa đạt; chỉ ghi chương hoặc mục khi không có yêu cầu đơn lẻ phù hợp hoặc chưa đối chiếu được nguyên văn |
| Giải pháp đề xuất | `BE:` và `FE:` (form, trang) tách riêng, dùng cơ chế sẵn có của repo (guard, DTO, pipe, config); phương án đề xuất ghi trước, khi chủ hệ thống phải chọn thì liệt kê các phương án |
| Bên gọi phải sửa | Repo và thay đổi cần làm ở mỗi bên gọi; thứ tự release do chủ hệ thống quyết |
| Tham khảo | Tên Cheat Sheet + link |
| Kiểm thử hồi quy | Ca âm (điều kiện kích hoạt nay bị từ chối) + ca dương (luồng hợp lệ của bên gọi vẫn chạy) |
| Trạng thái | Đã xác minh (lần theo code / tái hiện cục bộ) / Cần xác minh |
| Block | Không / câu hỏi cần chủ hệ thống trả lời |
```

## Report skeleton

For an API review of a service, use the [service report template](security-service-report.md). For any other review:

1. **Phạm vi**: repos and revision of each (`git rev-parse --short HEAD`), paths, endpoints, standards applied, ASVS level (L2 unless stated otherwise).
2. **Tóm tắt**: count by severity; the main risks, one line each.
3. **Phát hiện**: the blocks above, Critical first.
4. **Đề xuất (advisory)**: CI/CD Top 10, SAMM, L3 items, missing security documentation. Not findings.
5. **Chưa rà soát và giả định**: what was out of scope or could not be checked, and why.
