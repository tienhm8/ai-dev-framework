# Task breakdown: <screen code> <screen name>

| Field | Value |
|---|---|
| SRS source | `docs/outputs/raws/<file>_raw.md` (SRS: `<.xlsx file name>`) |
| Screen type | List / Form / Approval / Detail / Other |
| Reference prototype | `docs/inputs/<file>.html#<screen code>` or "Không" |
| Additional reading | Images, ref `DS-xx`, raws of referenced screens, 9.2, context |
| Sources not read | Name the empty or missing files, or "Không" |
| Created | |
| Confirmed by | |
| Status | Draft |

## 1. Open questions and assumptions
| # | Source (`file · Dòng N`) | Issue / conflict | Proposal (pending BA confirmation) | Blocked tasks | Answered by |
|---|---|---|---|---|---|
| Q1 | | | | | |

Assumptions used (non-blocking):
- 

## 2. Task table
| ID | Parent | Layer | Title | SRS requirement | Dependency | Estimate | Priority | Status |
|---|---|---|---|---|---|---|---|---|
| EPIC-<code> | | | <screen name> | | | | | Proposed |
| TASK-<code>-01 | EPIC-<code> | DB | | Dòng N | | Not estimated | | Proposed |

Layer: `DB` / `BE` / `FE` / `Test` / `Khác`. Status: `Proposed` / `Blocked (Qn)` / `Superseded` (AI never sets `Ready`).

## 3. Other-screen dependencies
Work that belongs to a navigation target screen: do not issue IDs here.

| Screen | What this screen needs | Break prompt |
|---|---|---|
| | | `task:break:<target screen file>` |

## 4. Task details
### TASK-<code>-01: <title>
- Layer / parent function:
- SRS requirement (`Dòng N`, plus the referenced screen if any):
- Purpose, in scope, out of scope:
- Deliverable:
- Acceptance criteria:
  - [ ]
- How to verify (command/scenario, including failure cases):
- Dependency / blocker (Qn):
- Estimate (unit, basis, confidence) or `Not estimated` + reason:
- Execution prompt: `db:` / `be:` / `fe:` `TASK-<code>-01 ...`
- Risk, assumptions, rollback (if data changes):

## 5. Requirement coverage
| Requirement (`Dòng N`) | Summary | Task | Level | Gap |
|---|---|---|---|---|
| | | | `Complete` / `Partial` / `Not planned` / `Cần làm rõ` | |

Self-check before handover: every task traces to the SRS; every requirement has a task or a reason; every `Blocked` task has a question with its source; test and authorization tasks exist where the SRS requires them; work for other screens is in section 3, with no duplicate IDs.
