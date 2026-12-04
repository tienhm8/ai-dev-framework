---
name: plan
description: "Turn the tasks of one screen (docs/outputs/tasks) into an implementation plan in docs/plans: verified current state of the repo, contracts, per-task steps, tests, and risks. Use when the user types plan: <tasks file or TASK-ID> or asks to write an implementation plan. Plans only; writes no code."
---

# Skill: plan

Triggered by `plan: <tasks file | TASK-ID>` or a request to write an implementation plan. The result is `docs/plans/plan_<screen code>_<scope>.md`. **Plan only: no code, no branch, no commit, no migration.** Project rule: no code before a plan (`docs/plans/`) and tasks (`docs/outputs/tasks/`).

Where it sits: SRS → `sync-srs.py` → raw md → `task:break` → tasks → **`plan:`** → `db:` / `be:` / `fe:` / `code:` → `commit` → `tạo pr`.

Template: [plan-template.md](templates/plan-template.md). Write the plan content in Vietnamese; keep the template's English headings, section numbers, and status values (`Chờ quyết định`, `Chưa kiểm chứng`, "Không") as written. Hard limits: [git-workflow.md](../../rules/git-workflow.md). How to report checks: [validation-evidence.md](../../rules/validation-evidence.md).

## Input
- The argument is the path or bare file name of `docs/outputs/tasks/scr_<code>_tasks.md` (a bare name is looked up in `docs/outputs/tasks/`), or one or more `TASK-<code>-<NN>` (search the tasks files). Missing, not found, or ambiguous: **stop and ask**.
- One file per screen per scope, so a developer who works on one layer reads one plan:
  - `DB` and `BE` tasks, and the `Test` tasks that verify them → `plan_<code>_be_db.md` (the file `db:` already writes its design to).
  - `FE` tasks and their tests → `plan_<code>_fe.md`.
  - `Khác` tasks (mock API, integration, notification) go with the layer that owns them; ask if unclear.
- If the file exists, update it in place: keep section and task IDs, mark dropped items `Superseded`, and keep what `db:` or a person wrote unless the task changed. Never create a second file.
- Plan only a layer whose repo is declared in `project.yaml` and exists on disk. Otherwise stop for that layer and say what is missing; do not plan from guesses.

## Gate before planning
- `task-break` hands tasks over as `Proposed`, and a person confirms priority, estimate, and dependency before a plan or code. If "Confirmed by" in the tasks file (`Người xác nhận` in files made with the older template) is empty, ask whether that confirmation happened. Record the answer in the plan header as "theo người dùng"; do not write it as approved. If not confirmed, stop.
- A task that is `Blocked (Qn)`, or depends on one, is not planned: list it with the question and the answer it needs. Plan the rest.
- An AC that cannot be verified, or that contradicts the raw md, becomes a question, not an assumption.

## Read first, then cite
Open only what the plan needs.

| Need | Read |
|---|---|
| The requirement behind a task | The task block (AC, `Dòng N`, `Qn`) and the raw lines it cites in `docs/outputs/raws/`. The prototype only for UI flow; the SRS wins |
| Stack, database engine, existing tables / APIs / services | `docs/outputs/context/{tech,modules,integrations}.md`, `project.yaml`. An empty file goes to the "Not read" row |
| Work already planned for other screens | `docs/plans/`, `docs/outputs/tasks/`: reuse their tables and APIs, do not duplicate |
| The real code | The repo, read-only: the nearest working module or screen of the same kind, its tests, schema and migrations, route and menu, shared wrappers. Record paths and the head (`git rev-parse --short HEAD`) |
| Layer conventions | Skills `be` / `fe` (open only the references the design question needs); `db-design` plus the engine skill for DB tasks (engine from `tech.md`; ask if unknown) |

Never write "already exists" or "reuse X" without a file path you read. If you did not read it, say so.

**Model and cheap reading.** Planning uses the session's model; the user picks a strong model with `/model` before typing `plan:` (a skill-level `model:` does not apply when the hook makes Claude load this skill). To keep that model for decisions, the bulk fact-gathering (raw lines with `Dòng N`, referenced screens, the DS-xx row, context files, existing plans and tasks) may be delegated to the `srs-reader` agent (Haiku, read-only) when the Agent tool is available; if it is not, read the files yourself. `srs-reader` returns quotes with paths and never concludes: you decide "exists / conflicts / reuse", you re-read any line a decision depends on, and the repo code you cite is read by you, not delegated.

## What the plan contains
For each planned task:
1. **Change list.** Per file: path, add or modify, the one-line change, and the reference example you read. Real paths; a new file follows the neighbouring pattern.
2. **Contracts**, written once, and cited by every task that depends on them:
   - DB: tables, columns, types, keys, constraints, indexes, seed. Existing data means a separate expand → backfill → contract step with rollback (`db-migration`).
   - API: method and path, request fields with the SRS validation rules, response fields (names from the SRS "Trường dữ liệu chính"), error cases with the SRS message text, status codes, role and data scope.
   - FE: route and menu, model state, component structure, API calls, labels, formats, defaults, and messages exactly as the SRS items (mục 4, 6) state.
   - A contract that FE needs but no BE plan or repo shows becomes a question; do not invent it.
3. **AC → check.** Each AC gets a check with the test level and command, including failure and denied cases (skill `testing`). The plan says what will be run; it never claims a pass.
4. **Access and sensitive data**, only when an AC or the SRS states a role, scope, or sensitive field. Name where the server enforces it (guard, query scope); hiding a button is not enforcement. Load `authentication` / `authorization` / `owasp` only under the conditions in [skill-routing.md](../../rules/skill-routing.md); an ordinary CRUD task needs none.
5. **Order and slicing.** One task = one branch and one PR. Order follows the task dependencies (DB → mock / integration → BE → FE); name what can run in parallel and the longest chain. Rule, skill, and CI changes are a separate Task.
6. **Risks and rollback.** Data change: deploy order and rollback. Contract change: compatibility with the other layer. Otherwise write "Không" with a short reason.

**Decisions for a person.** A change of service boundary or cross-service contract, a new dependency, a schema change on existing data, or a component shared across screens goes in section 1 of the template. Mark the dependent step `Chờ quyết định`; do not choose silently.

## Limits
- No code beyond contract shapes (field lists, signatures). No edits in the repos, no migrations, no calls to shared services. Repo reads are read-only.
- Do not invent requirements. A step that does not trace to a task or AC is removed or becomes a question. Scope creep goes to a question or a new task via `task:break`.
- The plan stays `Draft`. AI does not set `Approved`.

## Procedure
1. Resolve the input, the scope, and the target file; check the repo.
2. Run the gate; list tasks not planned.
3. Read the sources; record what you read and what you could not.
4. Design the contracts, then each task, in dependency order.
5. Write the file from the template.
6. Self-check before handover: every in-scope task has a section or a reason; every AC maps to a check; every cited path was read or is marked new; every contract field traces to an SRS line or a question; no secrets or real data.

## Handover
Report: the file path; tasks planned and not planned (with `Qn`); decisions awaiting a person; assumptions; what was not read (empty context, repo not declared, unreadable image); the checks the plan lists, none of which were run; and for each planned task the prompt to run next (`db:` / `be:` / `fe:` `TASK-<code>-<NN>`, citing the plan section). The plan stays `Draft`: the Tech Lead approves it before implementation starts.
