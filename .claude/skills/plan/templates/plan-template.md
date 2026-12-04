# Plan: <screen code> <screen name> (<BE + DB | FE>)

| Field | Value |
|---|---|
| Task source | `docs/outputs/tasks/scr_<code>_tasks.md` |
| Scope | BE + DB / FE |
| Tasks in this plan | TASK-<code>-NN, ... |
| Tasks not planned | TASK-<code>-NN (Blocked Qn / Not planned: reason), or "Không" |
| Repo and commit read | `<repo name>` @ `<short hash>` |
| Read | Context, raw (`Dòng N`), other screens' plans/tasks, main paths in the repo |
| Not read | Empty context file, repo not declared/not cloned, broken image, or "Không" |
| Task confirmation (theo người dùng) | <role, date> or "Chưa" |
| Created | |
| Plan approver | |
| Status | Draft |

## 1. Decisions and open questions
| # | Issue | Options / proposal (pending confirmation) | Blocked step | Decided by |
|---|---|---|---|---|
| D1 | | | `Chờ quyết định` | |

Assumptions used (non-blocking):
- 

## 2. Verified current state
Write "Có" only for a path you have read.

| Needed | Exists? | Evidence (path read) | Decision (reuse / add / modify) |
|---|---|---|---|
| | Có / Không / `Chưa kiểm chứng` | | |

## 3. Contracts
Keep only the subsections in this plan's scope. Each field traces to an SRS `Dòng N` or a question in section 1.

### 3.1 DB
Tables, columns, types, keys, constraints, indexes, seed. Existing data: expand → backfill → contract steps with rollback.

### 3.2 API
| Method / path | Request (fields, constraints) | Response | Errors (code, SRS wording) | Role / data scope |
|---|---|---|---|---|
| | | | | |

### 3.3 FE
Route and menu, model, component structure, API calls, labels / formats / defaults / messages as in SRS sections 4 and 6.

## 4. Plan per task
### TASK-<code>-<NN>: <title>
- Layer, source requirement (`Dòng N`):
- In scope / out of scope:
- Changes:

  | Path | Add / Modify | Change | Reference example read |
  |---|---|---|---|
  | | | | |

- Related contracts: section 3.x
- AC → check:
  - [ ] <AC> → <test level, command, failure/denied case>
- Authorization / sensitive data (where the server enforces it), or "Không":
- Dependencies / pending decisions (Dn, Qn):
- Execution prompt: `be:` / `fe:` / `db:` `TASK-<code>-<NN>` (plan section 4, this task)

## 5. Order, PR slicing, and dependencies
One task, one branch, one PR.

| Order | Task | Planned branch | Waits for | Parallel with |
|---|---|---|---|---|
| 1 | | `<type>/TASK-<code>-<NN>-<description>` | | |

Longest chain:

## 6. Testing
Per the `testing` skill: fake data, the repo's real commands. The plan only lists checks; none has been run.

| Level | Check | Command | Environment |
|---|---|---|---|
| | | | |

## 7. Risks, deployment, and rollback
- Deploy order:
- Rollback:
- Other risks (or "Không" + reason):

## 8. Traceability
| AC (task · item) | Plan step | Check | Notes |
|---|---|---|---|
| | | | |

Self-check before handover: every in-scope task has a section 4 entry or a reason in the header; every AC has a check; every cited path was read or is marked "mới"; every contract field traces to the SRS or a question; no secrets or real data.
