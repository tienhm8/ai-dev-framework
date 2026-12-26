# Sensitive data matrix for one service

Written when a service is in scope ([sensitive data, section 6](../references/sensitive-data.md#6-per-service)). Save as `docs/outputs/designs/du-lieu-nhay-cam-<service>.md`. Write the text in the team's language (Vietnamese by default); keep identifiers, paths, and permission names as they are. In section 2, rename or drop caller columns to match the project's roles. Rows the owner has not confirmed carry a `Block` line, and their code waits. Evidence contains field names and paths, never real values.

```markdown
# Dữ liệu nhạy cảm: <service>

- **Repo / revision:** `<repo BE>` @ `<short hash>`; FE liên quan: `<repo FE>` (nếu có)
- **Ngày lập:** <yyyy-mm-dd> · **Người xác nhận nghiệp vụ:** <tên / vai trò> · **Ngày xác nhận:** <yyyy-mm-dd hoặc "Chưa">

## 1. Kiểm kê field

| Field | Entity / schema (`file:line`) | Mức (1–4) | Endpoint trả về (method path · public/private · decorator) | Đầu ra khác (export, in, thông báo, log, queue) |
|---|---|---|---|---|
| `cccd` | `src/modules/.../x.entity.ts:42` | 3 | `GET /x/page` · private · `@Authorization()`, `@AllowSystemRoles(...)` | Export xlsx |

## 2. Ai xem được gì

Giá trị ô: **Đầy đủ** / **Che** / **Không trả** / **Chỉ trạng thái**.

| Field | Chủ thể | Người được ủy quyền | Nhân sự có quyền xem đầy đủ (trong đơn vị) | Nhân sự khác | Người dùng cuối khác | Quản trị kỹ thuật | Đang mạo danh | Public | Service nội bộ |
|---|---|---|---|---|---|---|---|---|---|
| `cccd` | Đầy đủ | Che | Đầy đủ + audit | Che | Không trả | Che | Che | Không trả | Không trả |

- **Quyền xem đầy đủ:** `<quyền hoặc scope, ví dụ xem-nhay-cam>`; export đầy đủ: `<ví dụ xuat-nhay-cam>`. Đã tạo trên hệ thống phân quyền: Có / Chưa.
- **Điều kiện thuộc tính:** <ví dụ: bản ghi thuộc đơn vị / partition của người gọi>.

## 3. API public trả dữ liệu cá nhân

| Endpoint | Người dùng là ai | Có thể chuyển sang private (đăng nhập)? | Yếu tố xác thực (mã tra cứu + thông tin cá nhân / OTP / token tra cứu) | Field trả về (dạng che) | Rate limit · captcha |
|---|---|---|---|---|---|

## 4. Thay đổi cần làm

| # | Việc | Repo | Endpoint / file | Phụ thuộc |
|---|---|---|---|---|

## 5. Chưa xác nhận

- Block: <câu hỏi cho chủ hệ thống>

## 6. Kiểm thử

Theo mục 7 của `sensitive-data.md`: mỗi loại người gọi × field, bẫy `PUT` giá trị che, export, audit "bấm để xem", tra cứu public (sai yếu tố, OTP hết hạn / dùng lại / khóa).
```
