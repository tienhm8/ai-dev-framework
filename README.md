# AI Dev Framework

**Spec-Driven Development Framework**: xây dựng phần mềm từ đặc tả; AI chia đặc tả thành các task trước khi viết bất kỳ dòng code nào.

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

Hook `UserPromptSubmit` đọc `.claude/hooks/skill-routing.json` (nguồn duy nhất của bảng này) và bắt buộc Claude load skill khi prompt khớp một mẫu bên dưới. Hook quét **mọi** prefix trong prompt, nên một prompt có thể load nhiều skill (ví dụ `fe: ...` và `be: ...` cùng lúc). Các prefix `be:`, `fe:`, `review`, `db:`, `task:break`, `context:`, `test:`, `migration:`, `security:`, `code: TASK-...` và `commit` hợp lệ khi đứng đầu prompt, đầu dòng (kể cả sau bullet `-`, `*` hoặc số `1.`), sau `,` `;` `|`, hoặc sau `task`, `và`, `rồi`, `thì`, `xong`, `and`, `then`; nằm giữa văn bản thường (ví dụ `to be: ...`, `src/fe: ...`) thì không tính. Các cụm `tạo commit/branch/nhánh` và `tạo pr/mr/pull request/merge request` (chấp nhận cả `create`, `open`, `mở`) khớp ở bất kỳ vị trí nào trong prompt.

| Prompt | Skill |
|---|---|
| `commit` / `push` (đầu prompt hoặc sau `thì`, `rồi`...), `tạo commit`, `tạo branch` / `tạo nhánh`, `push code` / `đẩy nhánh` | `commit` |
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

Prefix chỉ là lối tắt đảm bảo skill được load, không phải điều kiện bắt buộc. Prompt không có prefix (ví dụ "thêm field email vào DTO, validate cả FE và BE") vẫn chạy bình thường; nếu nội dung nhắc đến tầng backend/frontend/database (tên class `*Service`/`*Controller`/`*Dto`, `nút`, `console`, `thêm cột ... vào bảng`, `query chậm`...), hook thêm **gợi ý có điều kiện** để load `be` / `fe` / `db-design` (mục `inference` của `skill-routing.json`); gợi ý này không bắt buộc. Với tầng database, hook thêm skill engine suy ra từ prompt hoặc `tech.md`, hoặc nhắc Claude hỏi người dùng nếu không xác định được engine. Mục `addons` gợi ý `testing`, `authentication`, `authorization`, `owasp` theo từ khóa, vẫn tuân theo điều kiện trong `.claude/rules/skill-routing.md`. Từ khóa rõ ràng nhưng không chỉ ra tầng (ví dụ "validate", "không được để trống", "tối đa 50 ký tự") khiến hook gợi ý cả hai skill ứng viên (`fallbacks`, gồm cả từ khóa `API`) để Claude tự quyết định tầng nào thực sự thay đổi. Khi chính prompt nêu cả hai tầng bằng chữ in hoa cạnh một từ khóa validation (`validate cả FE và BE`, `FE và BE đều validate`; mục `selected` của `inference`), phân tích là không mơ hồ, nên hook liệt kê `be` + `fe` cùng các reference `be/references/dto-validation.md` và `fe/references/ui-utilities.md` là đã chọn. Đây vẫn là gợi ý, không phải prefix: chỉ áp dụng khi công việc sửa hoặc review code, không áp dụng cho câu hỏi. Nếu không khớp gì, không skill nào được load và prompt chạy bình thường; trong lúc làm, Claude vẫn có thể load thêm skill hoặc reference khi task cần.

**Gợi ý reference.** Với skill `be` / `fe` đã được load hoặc gợi ý, hook so khớp từ khóa và từ đồng nghĩa (tiếng Việt và tiếng Anh) trong phần prompt của skill đó với mục `references` của `skill-routing.json`, rồi in ra mọi file `references/` hoặc `examples/` khớp, không giới hạn số lượng, file khớp nhiều từ khóa nhất đứng đầu (ví dụ "validate", "độ dài", "định dạng" ➜ `dto-validation.md` cho `be`, `ui-utilities.md` cho `fe`). Khi có prefix, phần prompt của một skill kéo dài từ prefix đó đến prefix kế tiếp, nên từ khóa của `be:` không kéo theo reference của `fe` và ngược lại. Đây chỉ là gợi ý: bảng "Load more" trong `SKILL.md` vẫn là chuẩn, và chỉ mở những file mà công việc này thực sự thay đổi.

Skill bảo mật chỉ được load khi thay đổi chạm tới: đăng nhập/token (`authentication`); phân quyền/tenant (`authorization`); hoặc (`owasp`) input không tin cậy đi tới một sink mới (upload/import, HTML/URL do người dùng nhập, filter từ client đưa vào query, đường dẫn file), dữ liệu nhạy cảm, cấu hình/bảo mật và dependency, hoặc yêu cầu review bảo mật. Validation DTO/form thông thường ở FE và BE không cần `owasp`. Chi tiết: `.claude/rules/skill-routing.md`. Muốn đổi prefix hoặc skill, sửa `skill-routing.json`.

## Đề xuất

Cấu hình model và effort nên dùng cho từng lệnh:

| Lệnh | Model | Effort |
|---|---|---|
| `task:break` | Opus | medium |
