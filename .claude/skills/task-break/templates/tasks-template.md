# Task breakdown: <screen code> <screen name>

| Field | Value |
|---|---|
| Mode | SRS + prototype / SRS only / Prototype only |
| SRS source | `docs/outputs/raws/<file>_raw.md` (SRS: `<.xlsx file name>`), or "Không (chỉ prototype)" |
| Screen type | List / Form / Approval / Detail / Other |
| Prototype | `docs/inputs/<file>.html#<screen code>` or "Không" |
| Additional reading | Prototype greps, ref `DS-xx`, target raws read (and which Dòng), 9.2, context |
| Not read | Empty or missing files, broken images, or "Không" |

## 1. Tasks
### <#>. <work item>

#### TASK-<code>-01
- **Type:** Backend / Frontend / Fullstack
- **Source:** `B1` · `<file> · Dòng N`; `<target file> · Dòng N`  <!-- Prototype only: `def('<code>')` · `<file>.html · L<n>` -->
- **Description:**
- **Business rules:**
  - <rule> (`<code>` · Dòng N)
- **Input:**

  | Field | Type | Required | Format / range | Source |
  |---|---|---|---|---|
  | | | | | Dòng N |
- **Output:** <data, record state, message "<SRS wording>" (position, duration), next screen>
- **Exceptions:**
  - <condition> → <handling, message "<SRS wording>"> (`TH<n>` · Dòng N)
- **UI behavior:** <control, popup, navigation, UI states>, or "Không"
- **Acceptance criteria:**
  1. Khi <action / condition> thì <result> (Dòng N)
- **Depends on:** Không
- **Scope:** <tables / API purpose and method / screen and route / module>
- **Block:** Không

<!-- A blocked task: one Block line per gap -->
- **Block:** `<file> · Dòng N` và `<other file> · Dòng N`: <what is missing or conflicts>

## 2. Tracking and reconciliation
Supporting tables for tracking and reconciliation: what the SRS requires, how it maps to tasks, and what is left out.

### 2.1. Requirements (step 1)
One row per bullet of the raw. Kind: Mục tiêu / Phân quyền / Trạng thái / Luồng / Trường dữ liệu / Quy tắc / Công thức / Validate / Ngoại lệ / Message / Dữ liệu.

| ID | Code · Source | Kind | Requirement (as the SRS states it) | Prototype (step 2) |
|---|---|---|---|---|
| R01 | `B1` · Dòng 17 | Luồng | | <control / popup / state>, or "Không có" |

### 2.2. Work items and actions
| # | Heading | Work item | Raw `Dòng` | Tasks |
|---|---|---|---|---|
| 1 | Logic B1 | <step text> | 17 | TASK-<code>-NN |
| 2 | Bảng dữ liệu | <tables> | 24–28 | TASK-<code>-NN |
| 3 | Nguồn dữ liệu | <DS-xx> | 31 | TASK-<code>-NN |
| 4 | Giao diện | Dựng màn theo prototype | 35, 79–… | TASK-<code>-NN |
| 5 | Hành động = <X> | <N / L / G / X / K> → <target screen or "tại màn"> | 95, 106 | TASK-<code>-NN or "Link trong TASK-<code>-NN" |

| Action | Shown when (status · role) | Section 5 / 6 `Dòng` | Prototype (`data-go` / `data-toast`, popup) | Target shows row data? | Type | Target check (entry condition, role) |
|---|---|---|---|---|---|---|
| <X> | <status · role> | <Dòng> | `data-go="<target>"` | Có / Không: <what> | N / L / G / X / K | OK, or Block: <file · Dòng> |

### 2.3. Traceability (step 4)
| Requirement | Tasks |
|---|---|
| R01 | TASK-<code>-01, TASK-<code>-03 |

Not planned (requirements with no task). Write "Không" if there are none.

| Requirement | Reason |
|---|---|
| | |

Điểm SRS chưa quy định (not blocking; tasks do not fill them in). Write "Không" if there are none.

| Source (file · Dòng) | What is missing | Proposal (đề xuất, chờ BA xác nhận) |
|---|---|---|
| | | |

Prototype có, SRS không quy định (not built). Write "Không" if there are none.

| Prototype element | SRS line that is silent |
|---|---|
| | |

### 2.4. Parallel
Computed from `Depends on` only: the repo is not read at this stage, so tasks that change the same file are not detected. A task with a `Block`, or that depends on one, is not in a wave.

| Wave | Tasks (can start together) | Starts after |
|---|---|---|
| 1 | TASK-<code>-NN, TASK-<code>-NN | Không |

Not runnable yet: TASK-<code>-NN (`<file> · Dòng N`), or "Không".
Longest chain: TASK-<code>-NN → TASK-<code>-NN → TASK-<code>-NN

### 2.5. Screens to break separately
Targets of type N actions and plain navigation that have their own raw, and targets of type L whose UI is not built here. Write "Không" if there are none.
- `task:break:<target screen file>`

Self-check before handover: every requirement has a task or a "Not planned" row; every heading has a work item and every action a row; every task has all fields and a Source; every acceptance criterion cites a line; no value the SRS does not state; every Block cites a file and Dòng; every task is in a wave or under "Not runnable yet"; no secrets or real data.
