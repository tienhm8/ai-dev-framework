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
│       ├── db-design/ db-migration/    ◄ Thiết kế & migration database
│       ├── postgresql/ mongodb/ redis/ ◄ Skill theo database engine của dự án
│       ├── authentication/ authorization/ owasp/   ◄ Bảo mật, chỉ load khi cần
│       ├── code-review/ pr-review/     ◄ Review diff / review PR (kèm template)
│       ├── testing/ code-generation/
│       ├── task-break/                 ◄ Chia SRS raw ➜ task Backend/Frontend/Fullstack theo 4 bước: trích SRS theo heading, đối chiếu prototype (hành động N/L/G/X/K), task kèm tiêu chí nghiệm thu, truy vết (kèm template)
│       ├── project-context/            ◄ Điền tech/modules/integrations từ repo và SRS (kèm script phân tích)
│       ├── pr-update/                  ◄ Cập nhật mô tả PR của mình và xử lý comment review (kèm template)
│       └── commit/                     ◄ Commit theo Angular + Gitflow, message bằng tiếng Việt
├── templates/                          ◄ File mẫu được script init/sync copy vào dự án
│   ├── CLAUDE.md.tpl                   ◄ Hướng dẫn AI cấp dự án
│   ├── project.yaml.tpl                ◄ Định danh dự án và các repo FE/BE mà dự án tham gia
│   └── context/                        ◄ File mẫu rỗng có sẵn cấu trúc bảng/mục
│       ├── tech.md
│       ├── modules.md
│       └── integrations.md
├── scripts/                            ◄ Công cụ tự động hóa
│   ├── init-project.py                 ◄ Khởi tạo cấu trúc dự án mới (không clone repo code)
│   ├── sync-srs.py                     ◄ Phân tích .xlsx ➜ .md + trích ảnh vào raws/assets/
│   └── sync-framework.py               ◄ Đẩy skill & template mới từ framework xuống các dự án
└── projects/                           ◄ Chứa toàn bộ dự án thật (framework gitignore thư mục này)
    └── fin-acc/                        ◄ Ví dụ: dự án Tài chính - Kế toán (mở thư mục này trong VSCode)
        ├── CLAUDE.md                   ◄ Sinh từ template, chứa rule riêng của dự án
        ├── project.yaml                ◄ Khai báo các repo đã clone: be_repo / fe_repo (điền sau khi clone)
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
            │   └── context/            ◄ Tài liệu kỹ thuật cốt lõi (thay cho thư mục qa)
            │       ├── tech.md
            │       ├── modules.md
            │       └── integrations.md
            └── designs/                ◄ Thiết kế database do lệnh "db:" viết ra
                └── db_3.6.md
```

### Load skill theo prompt

Hook `UserPromptSubmit` đọc `.claude/hooks/skill-routing.json` bắt buộc Claude load skill khi prompt khớp mẫu bên dưới. Hook quét **mọi** prefix trong prompt để sử dụng skill tự động phù hợp

| Prompt | Skill |
|---|---|
| `commit` / `push`, `tạo commit`, `tạo branch` / `tạo nhánh`, `push code` / `đẩy nhánh` | `commit` |
| `hotfix`, `rebase`, `cherry-pick`, `resolve conflict`, `merge develop`, `tạo release` / `tạo tag` | `commit` (mở `references/gitflow.md`; AI không merge, không tạo tag) |
| `tạo pr` / `tạo mr` / `tạo pull request` / `tạo merge request` | `pr-create` (PR/MR của chính mình, luôn ở trạng thái Draft) |
| `be:` | `be` |
| `fe:` | `fe` |
| `review:` / `review code` / `review diff` / `review thay đổi` / `review nhánh` / `review <URL>` / `review pr` / `review mr` / `review pull request` / `review merge request` | `code-review` (+ `pr-review` nếu prompt nhắc đến PR/MR hoặc có link `/pull/`, `/merge_requests/`; cụm `tạo PR` không tính) |
| `db:` / `database:` | `db-design` + skill của database engine (`postgresql` / `mongodb` / `redis`) |
| `task:break <scr_*_raw.md>` / `task:break:<scr_*_raw.md>` (đường dẫn hoặc chỉ tên file) | `task-break` |
| `cập nhật mô tả PR` / `cập nhật PR` / `xử lý` hoặc `sửa theo comment review` (PR/MR của chính mình) | `pr-update` (không bao giờ đánh dấu Ready, approve, resolve thread hay merge) |
| `context:` / `điền tech.md` / `cập nhật modules.md` / `cập nhật integrations.md` | `project-context` (chỉ ghi ba file context; repo chỉ đọc) |
| `test:` | `testing` |
| `migration:` / `migrate:` | `db-migration` + skill của database engine |
| `security:` / `sec:` / `security review` / `rà soát bảo mật` | `owasp` (chỉ thêm `authentication` / `authorization` khi phạm vi chạm tới chúng) |
| `code: TASK-<code>-<NN>` / `implement: TASK-<code>-<NN>` / `implement TASK-<code>-<NN>` / `triển khai TASK-...` | `code-generation` (đọc task trước; dừng lại và báo dòng Block nếu task có) |

## Đề xuất

Cấu hình model và effort nên dùng cho từng lệnh:

| Lệnh | Model | Effort |
|---|---|---|
| `task:break` | Opus | medium |

## Cách dùng script

### Quy trình thường dùng

```bash
# 1. Tạo dự án
python3 scripts/init-project.py --name "Tài chính - Kế toán" --slug fin-acc

# 2. Clone repo code theo vai trò bạn tham gia vào projects/fin-acc/ (xem mục init-project.py)

# 3. Đặt SRS (.xlsx) và prototype.html vào projects/fin-acc/docs/inputs/

# 4. Phân tích SRS
python3 scripts/sync-srs.py projects/fin-acc

# 5. Về sau, khi framework có skill/rule mới
python3 scripts/sync-framework.py projects/fin-acc --apply
```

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