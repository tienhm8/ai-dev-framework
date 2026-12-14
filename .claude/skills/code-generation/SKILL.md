---
name: code-generation
description: "Implement one task from docs/outputs/tasks: check the task, its Block line, and the branch first, load the layer skills (db / be / fe), write the change and its tests, verify read-only, and hand over evidence and deviations. Use when the user types code: or implement TASK-<code>-<NN>, or asks to implement a task."
---

# Skill: code-generation

Triggered by `code: <TASK-ID>`, `implement: <TASK-ID>`, or `implement TASK-<code>-<NN>`. Turns **one** task into code. This skill sequences the work; how to write code in a layer lives in the layer skills, so do not restate it here. Hard limits: [git-workflow.md](../../rules/git-workflow.md). How to report checks: [validation-evidence.md](../../rules/validation-evidence.md).

Where it sits: `task:break` → **`code:`** → `tạo commit` → `tạo pr`. Project rule: no code before a task in `docs/outputs/tasks/`. Exception: a bug, reported by a BUG file / ticket or just a description (screenshot or screen) with the expected result, goes through [`quick-fix`](../quick-fix/SKILL.md) (`fix:`) with no task file.

## Gate: stop and ask if any check fails
1. **Task.** The argument is `TASK-<code>-<NN>` (or a tasks file plus an ID). Read **only that task's block** in `docs/outputs/tasks/scr_<code>_tasks.md`, not the whole file: `grep -n '^#\{2,4\} ' <file>` lists the headings with line numbers; read from the `#### TASK-<code>-<NN>` heading up to the next heading (Read with `offset` / `limit`). The block holds `Type`, `Source`, the business rules, input/output, exceptions, UI behavior, `Acceptance criteria`, `Depends on`, `Scope`, `Block`. The other sections of the file (requirements, traceability, parallel waves) are for the BA and Tech Lead; do not read them. Missing ID, not found, or several matches: ask; do not guess. One run covers one task.
2. **Block.** A task with a `Block` line other than "Không", or whose `Depends on` task has one: do not implement it; report the Block line (file · Dòng). For each `Depends on` task, read only its `Block` lines: `grep -n '\*\*Block:\*\*' <file>` and keep the lines that fall between that task's heading and the next one in the heading list above. AI does not remove a Block or work around it by reading the cited raw lines: the BA's answer goes into the tasks file first (re-run `task:break`).
3. **Source.** Re-read the `Source` lines in the raw md (and the raw of any referenced screen), or in the prototype html when the task came from a prototype-only breakdown (`<file>.html · L<n>`). The SRS wins over the prototype and over the task text; with no SRS, the prototype wins over the task text. If they differ, stop and say where.
4. **Dependencies.** Each task or contract this one needs (a table, an API, a mock) must exist in the repo or be a done task. Check the repo, not the task table. If the code is missing, stop and name it.
5. **Branch and tree.** `git branch --show-current` must be `<type>/<TASK-ID>-<description>`. On `master`, `develop`, or `release/*`, stop and tell the user to run `tạo branch` (skill `commit`); do not edit files there. Run `git status`; unrelated uncommitted changes are reported, not mixed in.
6. **Repo.** The layer's repo must be declared in `project.yaml` and exist on disk. Otherwise stop for that layer.

## Load the layer skills
Load only the skills for the layer the task changes, read from its `Type` and `Scope` (Backend touching tables → `db` + `be`; Fullstack → `be` + `fe`; see [skill-routing.md](../../rules/skill-routing.md)):

| Task layer | Load |
|---|---|
| `db` | `db-design`, plus the engine skill from `tech.md` (ask if unknown). Add `db-migration` only when the schema or data already exists |
| `be` | [`be`](../be/SKILL.md); open its references only for the question the change raises |
| `fe` | [`fe`](../fe/SKILL.md); same rule |
| any with tests | [`testing`](../testing/SKILL.md) |
| Login or token, roles or data scope, untrusted input at a new sink, sensitive data, security configuration or a new dependency | `authentication` / `authorization` / `owasp` as the table in [skill-routing.md](../../rules/skill-routing.md) says. A routine CRUD change needs none |

A layer skill's rules win over habit; this skill adds the task discipline below.

## Implement
1. Turn the task's `Acceptance criteria` into a checklist, adding any rule, exception, or UI state of the task they miss. Each item gets a check. A field marked `SRS chưa quy định` or `Prototype chưa quy định` is not filled in by you: stop and ask.
2. Before writing, open the nearest working module or screen of the same kind, its tests, and the call sites you will change. Follow its structure, naming, and error contract; do not invent a parallel pattern. Record the paths you read and `git rev-parse --short HEAD`.
3. A contract another layer will call (route, field names, error body) is decided by the layer written first, taken from the `Source` lines: field names from SRS section 4, messages from section 6 (prototype only: labels and toast texts as shown, technical field names decided here and recorded). Write it into the handover so the next task reuses it, and do not change it later without telling the user.
4. Make the smallest change that meets the task. Out of scope stays out: no unrelated refactors, no dependency upgrades, no formatter runs over untouched files. Changes to rules, skills, workflows, CI, or permissions are a separate Task and PR. A good idea that is out of scope goes to the handover as a suggestion.
5. Write the tests with the code, not after: one per acceptance criterion (success flow, each validation failure, each exception), and a wrong-role or wrong-status case when the task involves them. Use synthetic data and local, disposable services only.
6. Handle errors at the boundary with the SRS (or prototype) message text. Do not log or return secrets, tokens, or personal data.
7. If the repo contradicts the task, or the SRS (or, with no SRS, the prototype) is silent on something the code needs, **stop**, say what differs and what you would do, and let the user decide. Never silently rewrite the task.

## Verify
Run what the layer skills list, starting with the targeted checks, then the related suite. Use read-only forms: the base's `npm run lint` and `yarn lint` write files, so follow the layer skill's guidance instead. A command that writes files must be reported as such.
- Record each command, its result (passed, failed, skipped), and the environment. Say which checks did not run and why.
- Never delete, skip, or weaken a test to get a pass; fix the code or report the failure.
- A migration runs only against a disposable local database. Never run migrations, imports, deploys, or bulk operations against a shared or real environment.
- A green build proves it compiles, not that the behavior is right. State only what you exercised.

## Self-review before handover
Compare `git diff --stat` and the diff with the task: every changed file serves the flow and has a row in the handover table, and any other file is listed as a deviation; every checklist item has evidence or is marked not verified; no `.env*`, secret, real data, debug output, or commented-out code; no AI attribution lines in code or comments.

## Handover
Do **not** commit, push, or open a PR here. Report:
- Task and branch.
- **Thay đổi và nghiệp vụ xử lý**: one row per file, taken from `git status --short` and `git diff --stat` (never from memory), in the table below. It is what the reviewer reads before the diff, and `pr-create` copies it into section 4 of the PR.

  | File | Loại | Nghiệp vụ xử lý | Nguồn | Vị trí |
  |---|---|---|---|---|
  | `be/src/<module>/<file>.ts` | Thêm / Sửa / Xóa | What business behavior this file now enforces or shows, in one or two Vietnamese sentences (rule, condition, message), not a restatement of the code | `BR-..`, `AC-..`, SRS section/step, or prototype line from the task | `<file>:<line>-<line>` of the relevant code |

  - **Nguồn** cites only a rule, criterion, or `Source` line that exists in the task block. A row with no such source says `Quyết định kỹ thuật` and why, so the reviewer sees what AI decided on its own. A file that serves no task item is listed as a deviation, not given an invented source.
  - A test file names the AC or rule it checks and the case (success, each failure, wrong role or status).
  - A frontend row that only hides or disables a control says so, and names the backend row that enforces the rule, if any.
  - Code comments: add one only where the rule is not evident from the code, citing its source (e.g. `// BR-03 (SRS 3.2 B4): ...`). Do not comment every changed line.
- Per checklist item: the check that shows it, with command and result, or "not verified" and why.
- Checks run, failed, and not run, with the environment.
- Contracts created or used (route, fields, messages), deviations, decisions made, and questions that need a person; for a change in a service boundary or contract, say so plainly.
- Suggested next step: `tạo commit` for `<TASK-ID>`, then `tạo pr`.

The task stays as it was: the Tech Lead decides when it is done, and a human reviews and approves the PR.
