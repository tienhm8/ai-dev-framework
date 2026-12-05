# Context của dự án

> Mục đích: mô tả cấu trúc thư mục context và ý nghĩa của từng file. Đây là mẫu rỗng. Khi tạo dự án mới, sao chép thư mục này vào `projects/<slug>/docs/outputs/context/` rồi điền.

## 1. Kiến trúc

Thư mục context gồm ba file, mỗi file trả lời một câu hỏi về dự án:

| File | Trả lời câu hỏi | Dạng |
|---|---|---|
| `tech.md` | Dự án dùng công nghệ gì? | Bullet |
| `modules.md` | Dự án có những module nào đang bật? | Bullet |
| `integrations.md` | Dự án nhận và gửi dữ liệu với hệ thống nào? | Bảng |

Luồng sử dụng:

- **Nguồn dữ liệu:** các file được điền từ repo thật (`package.json`, `docker-compose*.yml`, `src/app.module.ts`, `config/routes.ts`, …) và từ sheet "Nguồn dữ liệu & tích hợp" trong SRS. Skill `project-context` thực hiện việc này.
- **Người dùng của các file:**
  - Hook `db:` / `migration:` đọc `tech.md` để chọn engine database.
  - Skill `task-break` đọc cả ba file để xác định phần nào "đã có" và phần nào "mới".
- **Quy tắc:**
  - Mỗi dòng phải có nguồn (đường dẫn tương đối trong dự án) hoặc ghi `Chưa kiểm chứng`.
  - Không ghi công nghệ không dùng, kể cả ở dạng phủ định.
  - Tech Lead xác nhận `tech.md` trước khi task và kế hoạch dựa vào file này.

## 2. Thông tin

### tech.md

Liệt kê công nghệ dùng trong dự án, dạng bullet. Gồm ngôn ngữ và runtime, framework, thư viện UI, ORM, test runner, database và cache (kèm mục đích sử dụng), và hạ tầng chạy.

Ví dụ:

```markdown
- PostgreSQL 15: database chính, dùng cho mọi module trừ AuditLog (nguồn: docker-compose.yml)
- MongoDB 6: chỉ dùng cho AuditLog (nguồn: docker-compose.yml)
```

### modules.md

Liệt kê các module đang bật trong dự án, dạng bullet. Mỗi bullet gồm tên module, mục đích một dòng và đường dẫn.

- Backend: các module được import trong `src/app.module.ts` và đăng ký trong `src/config/module/config.ts`. Thư mục có tồn tại nhưng không được import thì không tính là đang bật.
- Frontend: các route cấp cao nhất trong `config/routes.ts` và trang mà chúng trỏ tới.

Ví dụ:

```markdown
- AuditLog: ghi nhật ký thao tác người dùng (`src/modules/audit-log/`)
```

### integrations.md

Bảng các hệ thống và nguồn dữ liệu tích hợp. Tên cột khớp với sheet "Nguồn dữ liệu & tích hợp" trong SRS.

| Cột | Ý nghĩa |
|---|---|
| Mã (Code) | Mã nguồn dữ liệu, dạng `DS-xx` |
| Dữ liệu (Data) | Loại dữ liệu được cung cấp |
| Đơn vị/Hệ thống cung cấp (Providing unit/system) | Đơn vị hoặc hệ thống gửi dữ liệu |
| Trường dữ liệu chính (Key fields) | Các trường dữ liệu quan trọng |
| Bảng lưu (Storage table) | Bảng nơi dữ liệu được lưu |
| Kiểm tra khi nhận (Checks on receipt) | Các kiểm tra khi nhận dữ liệu |
| API | Route và file triển khai trong repo, hoặc `Không có trong repo (đã tìm: <đường dẫn>)`, hoặc `Chưa kiểm chứng` |
| Mock API | Mock tương ứng, cùng quy ước ghi như cột API |

Cột SRS sinh từ script `ref-to-integrations.py`, không gõ tay. Cột API và Mock API lấy từ repo. Lưu ý: SRS chỉ ghi cách dữ liệu được đề xuất gửi đến (`đề xuất`), điều đó không có nghĩa là API đã tồn tại.
