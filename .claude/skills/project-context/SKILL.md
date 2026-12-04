---
name: project-context
description: "Fill or refresh a project's docs/outputs/context files (tech.md, modules.md, integrations.md) from the real repos and the SRS integration sheet, with a source path for every line and 'Chưa kiểm chứng' where nothing was read. Use when the user types context: or asks to fill or update tech.md, modules.md, or integrations.md. Read-only on the repos; writes only the three context files."
---

# Skill: project-context

Triggered by `context:` or a request to fill or update `tech.md`, `modules.md`, `integrations.md`. Hard limits: [git-workflow.md](../../rules/git-workflow.md); how to report checks: [validation-evidence.md](../../rules/validation-evidence.md).

**Why these files matter.** The `db:` / `migration:` hook picks the database engine from `tech.md`; `task-break` and `plan` read all three to decide "already exists" versus "new". Empty files make every task assume nothing exists, and `db:` asks every time. A wrong line is worse than an empty one: it becomes a false "already exists".

## Rules
- Run inside the project folder (`projects/<slug>`). From the framework root, ask which project.
- Write only `docs/outputs/context/{tech,modules,integrations}.md`. The repos are read-only: no install, no build, no running the app, no network call.
- Never open `.env*`, keys, or secrets (`settings.json` denies them anyway, including `.env.example`). Configuration variable names come from the code's config module, never their values.
- Every line ends with its source, a path relative to the project: `- PostgreSQL 15 (nguồn: <repo>/docker-compose.yml)`. Nothing read for it: write `Chưa kiểm chứng`. Do not fill from what such projects usually use; a framework default (the base uses NestJS) is not evidence for this repo.
- The repo must be declared in `project.yaml` (`be_repo` / `fe_repo`) and exist on disk. None declared: write only what the SRS states, mark the rest, and tell the user to clone the repo and declare it.
- Keep lines a person wrote. Replace one only when the code contradicts it, and show both in the report. Docs and code disagree: write what the code does and note the discrepancy.

## tech.md (bullets)
| Read | Yields |
|---|---|
| `package.json` and the lockfile (the locked version, not the range), `.nvmrc`, `engines` | Language and runtime, framework, UI library, ORM, test runner |
| `docker-compose*.yml`, `Dockerfile`, CI config | Database engines and versions, cache, queue, object storage, base images |
| The module or ORM setup in code | Which adapter is actually bound, and for what purpose |

**The `db:` hook matches the words `postgres`, `mongo`, `redis` anywhere in `tech.md`.** List a database only if it is used, and never write one you do not use, even negated: "không dùng MongoDB" made the hook report several databases (measured on a temporary copy). A database used for part of the system says so in its bullet (`MongoDB 6: chỉ AuditLog`); Redis says its purpose (cache, queue, leader election).

## modules.md (bullets)
One bullet per **enabled** module with a one-line purpose and its path. Backend: the imports in `src/app.module.ts` and the modules registered in `src/config/module/config.ts`; a folder that exists but is not imported is not enabled (see [backend module map](../be/references/backend-module-map.md)). Frontend: the top-level routes in `config/routes.ts` and the pages they point to. Report duplicates and modules that are imported but unused.

## integrations.md (table)
1. Rows come from the SRS sheet, mechanically: `python3 -I .claude/skills/project-context/scripts/ref-to-integrations.py docs/outputs/raws/ref_nguon_du_lieu_tich_hop_raw.md` prints the table to stdout and writes nothing. Do not retype rows by hand.
2. Merge by `Mã`: add new `DS-xx`; update the SRS-derived columns of existing rows; a code that left the SRS is marked `Đã bỏ khỏi SRS`, not deleted. Keep the `API` and `Mock API` cells a person filled unless the repo contradicts them.
3. `API` and `Mock API` come only from the repo: search the controllers and routes for the storage table or path of that source. Found: the route and file. Searched and absent: `Không có trong repo (đã tìm: <paths>)`. Not searched: `Chưa kiểm chứng`. The SRS only says how data is proposed to arrive (`đề xuất`); that is not an existing API.

## Procedure
1. Resolve the project; read `project.yaml`; list the declared repos and whether each exists.
2. Read the three existing files and keep the human lines.
3. Collect from the sources above; record what you could not read.
4. Write the files in the existing template style (bullets for `tech.md` and `modules.md`, the table for `integrations.md`).
5. Self-check: every line has a source or `Chưa kiểm chứng`; no secret, credential, or URL with a token; no database named that is not used; the module list matches the imports.

## Handover
Report: files changed with a before/after summary; lines marked `Chưa kiểm chứng` and why; discrepancies between docs and code; what is needed to go further (a repo to clone and declare); the number of `DS-xx` rows and how many have an API found in the repo. A Tech Lead confirms `tech.md` before tasks and plans rely on it.
