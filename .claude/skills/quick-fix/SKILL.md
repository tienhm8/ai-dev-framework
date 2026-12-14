---
name: quick-fix
description: "Fix a small, reproducible bug directly from its ticket, with no task file in docs/outputs/tasks: check eligibility, find the cause in code, make the smallest fix plus a regression test, verify read-only, and hand over a PR-ready summary. Use when the user types fix: or bug: (or sửa lỗi:) with a ticket ID or a bug description. Escalates to task-break / code-generation when the fix is not small."
---

# Skill: quick-fix

Triggered by `fix: <TICKET-ID> [mô tả]`, `bug: ...`, `sửa lỗi: ...`. A shortcut lane for **small** bugs: it skips `task:break` and the task file, not the checks. Hard limits: [git-workflow.md](../../rules/git-workflow.md), [validation-evidence.md](../../rules/validation-evidence.md). Where it sits: **`fix:`** → `tạo commit` → `tạo pr`.

Keep it cheap: read only the code on the bug's path (the failing screen/endpoint, its call sites, its test). Do not read the SRS raw, the tasks file, designs, or whole modules unless the cause leads there.

## Gate: all must hold, otherwise escalate
1. **Ticket.** A ticket/issue ID (`BUG-123`, `#45`, Jira key...) from the prompt, the branch, or the project's bug list. It stands in for the `TASK-ID`. No ID: ask the user once; do not invent one.
2. **Reproducible and expected result known.** The ticket or prompt gives the steps (or a failing input) and the expected result, and the SRS/current code does not contradict it. An unclear expected result is a question for the requester, not a guess.
3. **Small.** One repo, one layer, a few files (as a guide: ≤ 5 files, ≤ ~100 changed lines excluding tests).
4. **No contract or data change.** No schema, migration, or data backfill; no change to an API route, request/response field, or error contract another layer or service uses; no new dependency; no change to auth, permissions, or data scope; no behavior change in a shared component that other screens use.
5. **One obvious fix.** If there are several valid fixes with different behavior, the user chooses first.
6. **Branch.** `git branch --show-current` is `fix/<TICKET-ID>-<description>`. On `master`, `develop`, or `release/*`, stop and tell the user to run `tạo branch` (skill `commit`); do not edit there. Unrelated uncommitted changes are reported, not mixed in.

If any condition fails at the start **or turns out to fail while fixing**, stop: say which one and why, keep what you learned (cause, files), and propose the normal lane (`task:break` or a task written by the Tech Lead, then `code:`). Do not stretch the fix to stay in this lane.

## Fix
1. Load only the layer skill the fix touches (`be` or `fe`, plus `testing` for the test); open their references only for the question the fix raises. Security skills only per [skill-routing.md](../../rules/skill-routing.md).
2. Reproduce first: a failing test (preferred) or a recorded manual step that shows the bug on the current code.
3. Find the cause in code and name it with `file:line`. Fix the cause, not the symptom; follow the surrounding code's patterns.
4. Smallest change: no refactors, renames, formatting of untouched lines, or "while I'm here" fixes. Other bugs you notice go to the handover as suggestions.
5. The regression test from step 2 now passes; add one more only if the fix has a second branch (e.g. empty vs. invalid input).

## Verify
The targeted test, then the related suite and the layer's lint/type check in read-only form (the layer skill says how). Record command, result, environment; list what did not run and why. Never weaken or skip a test to get a pass.

## Handover (replaces the task file for the PR)
Do not commit or push here. Report, short:
- Ticket, branch, files changed.
- Cause (`file:line`) and the fix in one or two sentences.
- Acceptance check: the reproduction from step 2, before (fails) → after (passes), with command and result.
- Checks run / not run; any behavior change beyond the ticket (should be none).
- Next step: `tạo commit` (`TASK-ID: <TICKET-ID>`), then `tạo pr` (title `<TICKET-ID>: <summary>`); `pr-create` fills section 1 of the template from this handover.
