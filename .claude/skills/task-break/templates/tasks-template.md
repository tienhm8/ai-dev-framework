# Task breakdown: <screen code> <screen name>

| Field | Value |
|---|---|
| SRS source | `docs/outputs/raws/<file>_raw.md` (SRS: `<.xlsx file name>`) |
| Screen type | List / Form / Approval / Detail / Other |
| Reference prototype | `docs/inputs/<file>.html#<screen code>` or "Không" |
| Additional reading | Images, ref `DS-xx`, raws of referenced screens, 9.2, context |
| Not read | Empty or missing files, broken images, or "Không" |

Assumptions used (not blocking):
- 

## Tasks
### TASK-<code>-01
Task: db: <tables to create or adjust, and whether they already exist>
Source: `<file> · Dòng N`
Depends on: Không
Block: Không

### TASK-<code>-02
Task: be: <trigger> => <validation> => <result: record state, toast "<SRS wording>"> => <next screen>. Trường hợp thất bại: <SRS wording>
Source: `<file> · Dòng N`, `<referenced screen file> · Dòng N`
Depends on: TASK-<code>-01
Block: `<file> · Dòng N` và `<other file> · Dòng N`: <what is missing or conflicts>
Block: `<file> · Dòng N`: <a second gap, if any>

## Parallel
Computed from `Depends on` only: the repo is not read at this stage, so tasks that change the same file are not detected. A task with a `Block`, or that depends on one, is not in a wave.

| Wave | Tasks (can start together) | Starts after |
|---|---|---|
| 1 | TASK-<code>-NN, TASK-<code>-NN | Không |
| 2 | TASK-<code>-NN | TASK-<code>-NN |

Not runnable yet: TASK-<code>-NN (`<file> · Dòng N`), or "Không".
Longest chain: TASK-<code>-NN → TASK-<code>-NN → TASK-<code>-NN

## Screens to break separately
Targets of plain navigation that have their own raw. Write "Không" if there are none.
- `task:break:<target screen file>`

## Not planned
Requirements with no task. Write "Không" if there are none.

| Requirement (`<file> · Dòng N`) | Reason |
|---|---|
| | |

Self-check before handover: every task is in one wave or under "Not runnable yet"; every task has a `Source`; every requirement has a task or a row above; every Block cites a file and Dòng; a task taken from another screen's raw cites that raw; no secrets or real data.
