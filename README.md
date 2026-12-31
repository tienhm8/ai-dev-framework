# AI Dev Framework

**Spec-Driven Development Framework**: AI chia đặc tả thành các task trước khi viết bất kỳ dòng code nào.

Framework dùng chung cho các dự án của công ty: skill, command, template và script để khởi tạo và đồng bộ một dự án làm việc với AI.

## Kiến trúc

```
ai-dev-framework/                       ◄ Repo gốc của framework (dùng chung toàn công ty)
├── .claude/                            ◄ Skill, Rule & Hook dùng chung toàn công ty
│   ├── settings.json                   ◄ Đăng ký hook UserPromptSubmit
│   ├── hooks/
│   │   ├── skill-routing.json          ◄ Bảng prefix prompt ➜ skill (nguồn duy nhất)
│   │   └── skill-router.py             ◄ Hook bắt buộc load skill theo prefix
│   ├── rules/
│   │   ├── skill-routing.md            ◄ Điều kiện load thêm skill (database, bảo mật)
│   │   ├── git-workflow.md             ◄ Giới hạn cứng cho git/PR
│   │   └── validation-evidence.md      ◄ Cách ghi nhận và báo cáo kết quả kiểm tra
│   └── skills/                         ◄ Kho kiến thức chuẩn hóa từ các repo Base
│       ├── be/  fe/                    ◄ Base BE (NestJS) / FE (Umi Max), kèm references/
│       ├── aisoft-backend-coding/      ◄ Skill nội bộ lấy từ repo handbook, không commit; cài bằng sync-handbook.py, `be` tự nạp khi có
│       ├── db-design/ db-migration/    ◄ Thiết kế & migration database
│       ├── postgresql/ mongodb/ redis/ ◄ Skill theo database engine của dự án
│       ├── authentication/ authorization/ owasp/   ◄ Bảo mật, chỉ load khi cần: Top 10:2025, API Top 10:2023, ASVS 5.0.0, dữ liệu nhạy cảm, tài chính, service-to-service, leo thang quyền (kèm template báo cáo)
│       ├── code-review/ pr-review/     ◄ Review diff / review PR (kèm template)
│       ├── testing/ code-generation/
│       ├── quick-fix/                  ◄ Sửa lỗi (`fix:`) từ file BUG/ticket hoặc mô tả lỗi (ảnh, màn hình) + kết quả mong muốn; không cần task, SRS hay prototype
│       ├── task-break/                 ◄ Chia SRS raw và/hoặc prototype ➜ task Backend/Frontend/Fullstack theo 4 bước: trích SRS theo heading (hoặc màn prototype khi không có SRS), đối chiếu prototype (hành động N/L/G/X/K), task kèm tiêu chí nghiệm thu, truy vết (kèm template)
│       ├── project-context/            ◄ Điền tech/modules/integrations từ repo và SRS (kèm script phân tích)
│       ├── pr-update/                  ◄ Cập nhật mô tả PR của mình và xử lý comment review (kèm template)
│       └── commit/                     ◄ Commit theo Angular + Gitflow, message bằng tiếng Việt
├── templates/                          ◄ File mẫu được script init/sync copy vào dự án
│   ├── CLAUDE.md.tpl                   ◄ Hướng dẫn AI cấp dự án
│   ├── README.md.tpl                   ◄ README dự án: bảng prompt ➜ skill, đề xuất model/effort
│   ├── project.yaml.tpl                ◄ Định danh dự án và các repo FE/BE mà dự án tham gia
│   └── context/                        ◄ File mẫu rỗng có sẵn cấu trúc bảng/mục
│       ├── tech.md
│       ├── modules.md
│       └── integrations.md
├── scripts/                            ◄ Công cụ tự động hóa
│   ├── init-project.py                 ◄ Khởi tạo cấu trúc dự án mới (không clone repo code)
│   ├── sync-srs.py                     ◄ Phân tích .xlsx ➜ .md + trích ảnh vào raws/assets/
│   ├── sync-handbook.py                ◄ Cài/cập nhật skill aisoft-backend-coding từ repo handbook (private)
│   └── sync-framework.py               ◄ Đẩy skill & template mới từ framework xuống các dự án
└── projects/                           ◄ Chứa toàn bộ dự án thật (framework gitignore thư mục này)
    └── fin-acc/                        ◄ Ví dụ: dự án Tài chính - Kế toán (mở thư mục này trong VSCode)
        ├── CLAUDE.md                   ◄ Sinh từ template, chứa rule riêng của dự án
        ├── README.md                   ◄ Sinh từ template, bảng prompt ➜ skill, đề xuất model/effort
        ├── project.yaml                ◄ Khai báo các repo đã clone: be_repo / fe_repo (điền sau khi clone); bug_sources khi có nhiều file bug
        ├── .claude/                    ◄ Tự động đồng bộ từ framework (không dùng symlink)
        ├── <repo-be>/                  ◄ Source code Backend, clone thủ công, giữ nguyên tên repo thật (chỉ khi dự án tham gia BE)
        ├── <repo-fe>/                  ◄ Source code Frontend, clone thủ công, giữ nguyên tên repo thật (chỉ khi dự án tham gia FE)
        └── docs/                       ◄ Toàn bộ tài liệu dự án
            ├── inputs/                 ◄ Tài liệu gốc từ BA/khách hàng
            │   ├── SRS_FinAcc_v1.xlsx
            │   └── prototype.html
            ├── outputs/                ◄ Tài liệu đã được script & AI xử lý
            │   ├── raws/               ◄ Output của script sync-srs.py
            │   │   ├── assets/         ◄ Ảnh trích từ các sheet Excel
            │   │   └── scr_3.6_hoc_phi_nien_che_raw.md
            │   ├── tasks/              ◄ Output của lệnh "task:break"
            │   │   └── scr_3.6_tasks.md
            │   ├── security/           ◄ Báo cáo rà soát bảo mật theo service (skill owasp, tạo khi rà soát)
            │   │   └── security-<service>.md
            │   └── context/            ◄ Tài liệu kỹ thuật cốt lõi (thay cho thư mục qa)
            │       ├── tech.md
            │       ├── modules.md
            │       └── integrations.md
            └── designs/                ◄ Thiết kế database do lệnh "db:" viết ra
                └── db_3.6.md
```

## Cách dùng script

### Quy trình thường dùng

```bash
# 1. Tạo dự án
python3 scripts/init-project.py --name "Tài chính - Kế toán" --slug fin-acc

# 2. Clone repo code theo vai trò bạn tham gia vào projects/fin-acc/ (xem mục init-project.py)

# 3. Tính năng mới: đặt SRS (.xlsx), prototype (.html) hoặc cả hai vào projects/fin-acc/docs/inputs/
#    Sửa lỗi: không cần bước 3–4, dùng `fix:` với file BUG/ticket hoặc mô tả lỗi + kết quả mong muốn

# 4. Phân tích SRS (chỉ có prototype: script chỉ kiểm tra file, task:break đọc prototype trực tiếp)
python3 scripts/sync-srs.py projects/fin-acc

# 5. Về sau, khi framework có skill/rule mới
python3 scripts/sync-framework.py projects/fin-acc --apply
```

### Đầu vào theo loại việc

| Loại việc | Đầu vào bắt buộc | Lệnh |
|---|---|---|
| Tính năng mới | SRS (`.xlsx`), prototype (`.html`) hoặc cả hai trong `docs/inputs/` | `task:break <scr_*_raw.md>` (hoặc `task:break <mã màn>` khi chỉ có prototype) ➜ `code: TASK-...` |
| Sửa lỗi | File BUG / ticket, **hoặc** mô tả lỗi (ảnh chụp, tên màn hình, hiện tượng) + kết quả mong muốn; mã ticket không bắt buộc; nhiều file bug trùng ID thì khai báo mã cho từng file trong `bug_sources` (`project.yaml`) và gõ kèm mã, VD `fix: KNTT BUG-001` | `fix: ...` (không cần task); lỗi không nhỏ hoặc thực chất là tính năng mới thì AI dừng và hỏi |

### init-project.py

```bash
python3 scripts/init-project.py --name "<tên hiển thị>" --slug <slug>
```

| Tham số | Bắt buộc | Mô tả |
|---|---|---|
| `--name` | Có | Tên hiển thị của dự án |
| `--slug` | Có | Tên thư mục; chỉ gồm chữ cái, chữ số, `-`, `_` |

### sync-srs.py

```bash
python3 scripts/sync-srs.py projects/<slug>
```

### sync-framework.py

```bash
python3 scripts/sync-framework.py projects/<slug>            # chạy thử, không ghi gì
python3 scripts/sync-framework.py projects/<slug> --apply    # ghi thay đổi
python3 scripts/sync-framework.py projects/<slug> --apply --overwrite
```

| Tham số | Mô tả |
|---|---|
| `--apply` | Ghi thay đổi; mặc định chỉ chạy thử (dry run) |
| `--overwrite` | Ghi đè các file đã bị sửa tay trong dự án |