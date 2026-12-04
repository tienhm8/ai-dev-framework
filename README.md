# AI Dev Framework

**Spec-Driven Development Framework**: build software from a specification; the AI produces plans and tasks from the specification before any code is written.

A framework shared across the company's projects: skills, commands, templates, and scripts to bootstrap and sync a project with AI.

## Architecture

```
ai-dev-framework/                       ◄ Framework root repo (shared company-wide)
├── .claude/                            ◄ Company-wide Skills, Rules & Hooks
│   ├── settings.json                   ◄ Registers the UserPromptSubmit hook
│   ├── hooks/
│   │   ├── skill-routing.json          ◄ Prompt prefix ➜ skill table (single source)
│   │   └── skill-router.py             ◄ Hook that forces skill loading by prefix
│   ├── rules/
│   │   ├── skill-routing.md            ◄ Conditions for loading extra skills (database, security)
│   │   ├── git-workflow.md             ◄ Hard limits for git/PR
│   │   └── validation-evidence.md      ◄ How to record and report check results
│   └── skills/                         ◄ Knowledge base standardized from the Base repos
│       ├── be/  fe/                    ◄ Base BE (NestJS) / FE (Umi Max), with references/
│       ├── db-design/ db-migration/    ◄ Database design & migration
│       ├── postgresql/ mongodb/ redis/ ◄ Skills per the project's database engine
│       ├── authentication/ authorization/ owasp/   ◄ Security, loaded only when needed
│       ├── code-review/ pr-review/     ◄ Review a diff / review a PR (with templates)
│       ├── testing/ code-generation/
│       ├── task-break/                 ◄ Break raw SRS ➜ tasks (with template)
│       ├── plan/                       ◄ Write an implementation plan from tasks ➜ docs/plans (with template)
│       ├── project-context/            ◄ Fill tech/modules/integrations from the repos and SRS (with a parsing script)
│       ├── pr-update/                  ◄ Update your own PR description and handle review comments (with template)
│       └── commit/                     ◄ Commit by Angular + Gitflow, message in Vietnamese
├── templates/                          ◄ Template files the init/sync scripts copy into a project
│   ├── CLAUDE.md.tpl                   ◄ Project-level AI instructions
│   ├── project.yaml.tpl                ◄ Project identity and the FE/BE repos it takes part in
│   └── context/                        ◄ Empty template files with the table/section structure
│       ├── tech.md
│       ├── modules.md
│       └── integrations.md
├── scripts/                            ◄ Automation tools
│   ├── init-project.py                 ◄ Bootstrap a new project structure (does not clone code repos)
│   ├── sync-srs.py                     ◄ Parse .xlsx ➜ .md + extract images to raws/assets/
│   └── sync-framework.py               ◄ Push new skills & templates from the framework to projects
└── projects/                           ◄ Holds all real projects (gitignored from the framework)
    └── fin-acc/                        ◄ Example: Finance - Accounting project (open this folder in VSCode)
        ├── CLAUDE.md                   ◄ Generated from the template, holds the project's own rules
        ├── project.yaml                ◄ Declares the cloned repos: be_repo / fe_repo (filled in after cloning)
        ├── .claude/                    ◄ Synced automatically from the framework (no symlinks)
        ├── <repo-be>/                  ◄ Backend source code, cloned by hand, keeps the real repo name (only if the project takes part in BE)
        ├── <repo-fe>/                  ◄ Frontend source code, cloned by hand, keeps the real repo name (only if the project takes part in FE)
        └── docs/                       ◄ All project documents
            ├── inputs/                 ◄ Source documents from the BA/customer
            │   ├── SRS_FinAcc_v1.xlsx
            │   └── prototype.html
            ├── outputs/                ◄ Documents processed by scripts & AI
            │   ├── raws/               ◄ Output of the sync-srs.py script
            │   │   ├── assets/         ◄ Images extracted from the Excel sheets
            │   │   └── scr_3.6_hoc_phi_nien_che_raw.md
            │   ├── tasks/              ◄ Output of the "task:break" command
            │   │   └── scr_3.6_tasks.md
            │   └── context/            ◄ Core technical documents (replaces the qa folder)
            │       ├── tech.md
            │       ├── modules.md
            │       └── integrations.md
            └── plans/                  ◄ Implementation plans written by AI
                └── plan_3.6_be_db.md
```

### Loading skills by prompt

The `UserPromptSubmit` hook reads `.claude/hooks/skill-routing.json` (the single source of this table) and forces Claude to load a skill when the prompt matches a pattern below. The hook scans **every** prefix in the prompt, so one prompt can load several skills (for example `fe: ...` and `be: ...` together). The prefixes `be:`, `fe:`, `review`, `db:`, `task:break`, `plan:`, `context:`, `test:`, `migration:`, `security:`, `code: TASK-...`, and `commit` are valid at the start of the prompt, at the start of a line (including a bullet `-`, `*` or a number `1.`), after `,` `;` `|`, or after `task`, `và`, `rồi`, `thì`, `xong`, `and`, `then`; in the middle of ordinary text (for example `to be: ...`, `src/fe: ...`) they do not count. The phrases `tạo commit/branch/nhánh` and `tạo pr/mr/pull request/merge request` (also accepting `create`, `open`, `mở`) match anywhere in the prompt.

| Prompt | Skill |
|---|---|
| `commit` / `push` (at the start of the prompt or after `thì`, `rồi`...), `tạo commit`, `tạo branch` / `tạo nhánh`, `push code` / `đẩy nhánh` | `commit` |
| `hotfix`, `rebase`, `cherry-pick`, `resolve conflict`, `merge develop`, `tạo release` / `tạo tag` | `commit` (opens `references/gitflow.md`; AI does not merge or tag) |
| `tạo pr` / `tạo mr` / `tạo pull request` / `tạo merge request` | `pr-create` (your own PR/MR, always Draft) |
| `be:` | `be` |
| `fe:` | `fe` |
| `review:` / `review code` / `review diff` / `review thay đổi` / `review nhánh` / `review <URL>` / `review pr` / `review mr` / `review pull request` / `review merge request` | `code-review` (+ `pr-review` if the prompt mentions a PR/MR or a `/pull/`, `/merge_requests/` link; the phrase `tạo PR` does not count) |
| `db:` / `database:` | `db-design` + the skill for the database engine (`postgresql` / `mongodb` / `redis`) |
| `task:break <scr_*_raw.md>` / `task:break:<scr_*_raw.md>` (a path or just the file name) | `task-break` |
| `plan:` / `lập plan` / `viết plan` / `kế hoạch triển khai` (with a `scr_*_tasks.md` file or `TASK-<code>-<NN>`) | `plan` (only writes the plan into `docs/plans/`, no code) |
| `cập nhật mô tả PR` / `cập nhật PR` / `xử lý` or `sửa theo comment review` (your own PR/MR) | `pr-update` (never marks Ready, approves, resolves threads, or merges) |
| `context:` / `điền tech.md` / `cập nhật modules.md` / `cập nhật integrations.md` | `project-context` (writes only the three context files; repos read-only) |
| `test:` | `testing` |
| `migration:` / `migrate:` | `db-migration` + the skill for the database engine |
| `security:` / `sec:` / `security review` / `rà soát bảo mật` | `owasp` (adds `authentication` / `authorization` only when the scope touches them) |
| `code: TASK-<code>-<NN>` / `implement: TASK-<code>-<NN>` / `implement TASK-<code>-<NN>` / `triển khai TASK-...` | `code-generation` (reads the task and plan first; stops and asks if the plan is missing) |

A prefix is only a shortcut that guarantees a skill is loaded; it is not required. A prompt without a prefix (for example "thêm field email vào DTO, validate cả FE và BE") still works normally; if the content mentions the backend/frontend/database layer (class names `*Service`/`*Controller`/`*Dto`, `nút`, `console`, `thêm cột ... vào bảng`, `query chậm`...), the hook adds a **conditional suggestion** to load `be` / `fe` / `db-design` (the `inference` section of `skill-routing.json`); it is not mandatory. For the database layer, the hook adds the engine skill inferred from the prompt or `tech.md`, or reminds Claude to ask the user if the engine cannot be determined. The `addons` section suggests `testing`, `authentication`, `authorization`, `owasp` by keyword, still following the conditions in `.claude/rules/skill-routing.md`. A keyword that is clear but gives no layer (for example "validate", "không được để trống", "tối đa 50 ký tự") makes the hook suggest both candidate skills (`fallbacks`, which also include the keyword `API`) so Claude decides which layer actually changes. When the prompt itself names both layers next to a validation keyword in uppercase (`validate cả FE và BE`, `FE và BE đều validate`; the `selected` section of `inference`), the analysis is unambiguous, so the hook lists `be` + `fe` and the references `be/references/dto-validation.md` and `fe/references/ui-utilities.md` as selected. This is still a suggestion, not a prefix: it applies when the work edits or reviews code, not to a question. If nothing matches, no skill is loaded and the prompt runs normally; while working, Claude may still load other skills or references when the task needs them.

**Reference hints.** For a `be` / `fe` skill that is loaded or suggested, the hook matches keywords and synonyms (Vietnamese and English) in that skill's part of the prompt against the `references` section of `skill-routing.json`, then prints every matching `references/` or `examples/` file, with no cap on the count and the file with the most matching keywords first (for example "validate", "độ dài", "định dạng" ➜ `dto-validation.md` for `be`, `ui-utilities.md` for `fe`). With a prefix, a skill's part of the prompt runs from that prefix to the next one, so the keywords of `be:` do not pull in `fe` references and vice versa. These are only hints: the "Load more" table in `SKILL.md` remains the standard, and open only the files this work actually changes.

Security skills load only when the change touches: login/token (`authentication`); authorization/tenant (`authorization`); or (`owasp`) untrusted input reaching a new sink (upload/import, user HTML/URL, a client filter passed into a query, a file path), sensitive data, configuration/security and dependencies, or a request for a security review. Routine DTO/form validation on FE and BE does not need `owasp`. Details: `.claude/rules/skill-routing.md`. To change a prefix or skill, edit `skill-routing.json`.
