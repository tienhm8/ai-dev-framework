---
name: code-generation
description: "Implement one approved task by following its plan in docs/plans: check the task, plan, and branch first, load the layer skills (db / be / fe), write the change and its tests within the plan's file list, verify read-only, and hand over evidence and deviations. Use when the user types code: or implement TASK-<code>-<NN>, or asks to implement a planned task."
---

# Skill: code-generation

Triggered by `code: <TASK-ID>`, `implement: <TASK-ID>`, or `implement TASK-<code>-<NN>`. Turns **one** task into code by following its plan. This skill sequences the work; how to write code in a layer lives in the layer skills, so do not restate it here. Hard limits: [git-workflow.md](../../rules/git-workflow.md). How to report checks: [validation-evidence.md](../../rules/validation-evidence.md).

Where it sits: `task:break` → [`plan:`](../plan/SKILL.md) → **`code:`** → `tạo commit` → `tạo pr`. Project rule: no code before a plan in `docs/plans/` and a task in `docs/outputs/tasks/`.

## Gate: stop and ask if any check fails
1. **Task.** The argument is `TASK-<code>-<NN>` (or a tasks file plus an ID). Open its block in `docs/outputs/tasks/scr_<code>_tasks.md`: AC, scope, dependencies. Missing ID, not found, or several matches: ask; do not guess. One run covers one task.
2. **Status.** `Blocked (Qn)`, `Superseded`, or a dependency on an unanswered question: do not implement; report the question. AI does not change a task status.
3. **Plan.** The task must have a section in `docs/plans/plan_<code>_be_db.md` or `plan_<code>_fe.md`. No plan: stop and suggest `plan: <tasks file>`. If the plan is `Draft` with no approver, ask whether the Tech Lead approved it, and record the answer as "theo người dùng"; do not write it as approved. A plan item marked `Chờ quyết định` is not implemented.
4. **Dependencies.** Each task or contract this one needs (a table, an API, a mock) must exist in the repo or be a done task. Check the repo, not the task table. If the code is missing, stop and name it.
5. **Branch and tree.** `git branch --show-current` must be `<type>/<TASK-ID>-<description>`. On `master`, `develop`, or `release/*`, stop and tell the user to run `tạo branch` (skill `commit`); do not edit files there. Run `git status`; unrelated uncommitted changes are reported, not mixed in.
6. **Repo.** The layer's repo must be declared in `project.yaml` and exist on disk. Otherwise stop for that layer.

## Load the layer skills
Load only the skills for the layers the task changes (see [skill-routing.md](../../rules/skill-routing.md)):

| Task layer | Load |
|---|---|
| `DB` | `db-design`, plus the engine skill from `tech.md` (ask if unknown). Add `db-migration` only when the schema or data already exists |
| `BE` | [`be`](../be/SKILL.md); open its references only for the question the change raises |
| `FE` | [`fe`](../fe/SKILL.md); same rule |
| any with tests | [`testing`](../testing/SKILL.md) |
| Login or token, roles or data scope, untrusted input at a new sink, sensitive data, security configuration or a new dependency | `authentication` / `authorization` / `owasp` as the table in [skill-routing.md](../../rules/skill-routing.md) says. A routine CRUD change needs none |

A layer skill's rules win over habit; this skill adds the task and plan discipline below.

## Implement
1. Re-read the task's AC and the plan's change list, contracts, and AC → check table. The SRS wins over the prototype; the plan wins over your preference.
2. Before writing, open the neighbouring module or screen the plan names as the reference, and the call sites you will change. Follow its structure, naming, and error contract; do not invent a parallel pattern.
3. Make the smallest change that meets the AC, in the plan's order. Touch only files in the plan's change list. A needed file that is not listed is a deviation: make it only if it is required for the AC and small, and record it; otherwise stop and ask.
4. Write the tests the plan lists **with** the code, not after: each AC gets a check, with the failure, denied, and empty cases the plan names. Use synthetic data and local, disposable services only.
5. Handle errors at the boundary with the SRS message text. Do not log or return secrets, tokens, or personal data.
6. Contracts are fixed: do not change a field name, status code, route, or message that another task or layer depends on. If the plan is wrong or the repo contradicts it, **stop**, say what differs and what you would change, and let the user decide. Never silently rewrite the plan or the task.
7. Out of scope stays out: no unrelated refactors, no dependency upgrades, no formatter runs over untouched files. Changes to rules, skills, workflows, CI, or permissions are a separate Task and PR. A good idea that is out of scope goes to the handover as a suggestion.

## Verify
Run what the layer skills and the plan list, starting with the targeted checks, then the related suite. Use read-only forms: the base's `npm run lint` and `yarn lint` write files, so follow the layer skill's guidance instead. A command that writes files must be reported as such.
- Record each command, its result (passed, failed, skipped), and the environment. Say which planned checks did not run and why.
- Never delete, skip, or weaken a test to get a pass; fix the code or report the failure.
- A migration runs only against a disposable local database. Never run migrations, imports, deploys, or bulk operations against a shared or real environment.
- A green build proves it compiles, not that the behavior is right. State only what you exercised.

## Self-review before handover
Compare `git diff --stat` and the diff with the plan: every changed file is in the change list or listed as a deviation; every AC has evidence or is marked not verified; no `.env*`, secret, real data, debug output, or commented-out code; no AI attribution lines in code or comments.

## Handover
Do **not** commit, push, or open a PR here. Report:
- Task, plan section, branch, and the files changed (added or modified) against the plan's list.
- Per AC: the check that shows it, with command and result, or "not verified" and why.
- Checks run, failed, and not run, with the environment.
- Deviations from the plan, decisions made, and questions that need a person; for a change in a service boundary or contract, say so plainly.
- Suggested next step: `tạo commit` for `<TASK-ID>`, then `tạo pr`.

The task stays as it was: the Tech Lead decides when it is done, and a human reviews and approves the PR.
