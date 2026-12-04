# Task breakdown: <screen code> <screen name>

| Field | Value |
|---|---|
| SRS source | `docs/outputs/raws/<file>_raw.md` (SRS: `<.xlsx file name>`) |
| Screen type | List / Form / Approval / Detail / Other |
| Prototype | `docs/inputs/<file>.html#<screen code>` or "Không" |
| Additional reading | Prototype greps, ref `DS-xx`, target raws read (and which Dòng), context |
| Not read | Empty or missing files, broken images, or "Không" |

Assumptions used (not blocking):
- 

## Work items
One row per work item found by rules 1–5 of the skill. Every task below belongs to exactly one row.

| # | Rule | Work item | Raw `Dòng` | Tasks |
|---|---|---|---|---|
| 1 | Logic B1 | <step text> | 17 | TASK-<code>-NN, TASK-<code>-NN |
| 2 | Bảng dữ liệu | <tables> | 24–28 | TASK-<code>-NN |
| 3 | Nguồn dữ liệu | <DS-xx> | 31 | TASK-<code>-NN |
| 4 | Giao diện | Dựng màn theo prototype | 35, 79–… | TASK-<code>-NN |
| 5 | Hành động = <X> | <N / L / G / X / K> → <target screen or "tại màn"> | 95, 106 | TASK-<code>-NN or "Link trong TASK-<code>-NN" |

## Actions
Rule 5: each value of the "Hành động" item, linked by name across sections 4, 5, 6 and classified with the prototype.

| Action | Shown when (status · role) | Section 5 / 6 `Dòng` | Prototype (`data-go` / `data-toast`) | Target shows row data? | Type | Target check (entry condition, role) |
|---|---|---|---|---|---|---|
| <X> | <status · role> | <Dòng> | `data-go="<target>"` | Có / Không: <what> | N / L / G / X / K | OK, or Block: <file · Dòng> |

## Tasks
### <#>. <work item>

#### TASK-<code>-01
Task: <db | be | fe>: <trigger> => <validation> => <result: record state, toast "<SRS wording>"> => <next screen>. Trường hợp thất bại: <SRS wording>
Source: `<file> · Dòng N`, `<target file> · Dòng N`
Depends on: Không
Block: Không

#### TASK-<code>-02
Task: <layer>: <flow>
Source: `<file> · Dòng N`
Depends on: TASK-<code>-01
Block: `<file> · Dòng N` và `<other file> · Dòng N`: <what is missing or conflicts>

## Parallel
Computed from `Depends on` only: the repo is not read at this stage, so tasks that change the same file are not detected. A task with a `Block`, or that depends on one, is not in a wave.

| Wave | Tasks (can start together) | Starts after |
|---|---|---|
| 1 | TASK-<code>-NN, TASK-<code>-NN | Không |
| 2 | TASK-<code>-NN | TASK-<code>-NN |

Not runnable yet: TASK-<code>-NN (`<file> · Dòng N`), or "Không".
Longest chain: TASK-<code>-NN → TASK-<code>-NN → TASK-<code>-NN

## Screens to break separately
Targets of type N actions and plain navigation that have their own raw, and targets of type L whose UI is not built here. Write "Không" if there are none.
- `task:break:<target screen file>`

## Not planned
Raw lines in no task's `Source`. Write "Không" if there are none.

| Requirement (`<file> · Dòng N`) | Reason |
|---|---|
| | |

Self-check before handover: every heading of rules 1–5 has a row in "Work items"; every action has a row in "Actions"; every task is in one wave or under "Not runnable yet"; every task has a `Source`; every Block cites a file and Dòng; no secrets or real data.
