---
name: task-break
description: "Break one screen of a new feature into Backend / Frontend / Fullstack tasks from its SRS raw md, its prototype html, or both: extract every requirement, match it against the prototype, write tasks with source, business rules, acceptance criteria, dependencies and scope, then trace back so nothing is inferred. Use for \"task:break <file or screen code>\" or \"task:break:<file or screen code>\". Writes tasks only; no code."
---

# Skill: task-break

Triggered by `task:break <file>` or `task:break:<file>` (`<file>` may be a prototype screen code when there is no SRS). The output is `docs/outputs/tasks/scr_<screen code>_tasks.md`; **no code**. Project rule: no code before tasks (`docs/outputs/tasks/`).

Where it sits: SRS and/or prototype → `sync-srs.py` → raw md (SRS only) → **`task:break`** → `db:` / `be:` / `fe:` / `code:` → `commit` → `tạo pr`.

Template: [tasks-template.md](templates/tasks-template.md). Write the tasks file in Vietnamese; keep the field labels of the template as written (`code:` reads them).

## Input
A new feature needs an SRS, a prototype, or both. Find out which the project has (`docs/inputs/*.xlsx` → raws in `docs/outputs/raws/`; `docs/inputs/*.html`) and work in the matching mode:

| Mode | Inputs | Argument | Source of truth |
|---|---|---|---|
| **SRS + prototype** | raw md and prototype | `scr_*_raw.md` | The SRS; the prototype shows UI and interaction |
| **SRS only** | raw md, no `.html` | `scr_*_raw.md` | The SRS; skip step 2, UI behavior comes from SRS sections 3–5 only |
| **Prototype only** | `.html`, no SRS | the screen code of a `def('<code>', ...)` in the prototype (e.g. `3.6`), or `<file>.html#<code>` | The prototype; see "Prototype-only mode" |

- `<file>` is a full path or just a file name (e.g. `scr_3.6_hoc_phi_nien_che_raw.md`); with a name only, look in `docs/outputs/raws/`. If it is not found, matches several files, or is not a `scr_*_raw.md`, **stop and ask**. `ref_*` / `00_*` files are reference only.
- A screen code with no raw for it: if the project has an SRS, the screen is missing from the SRS; ask before working from the prototype alone. With no SRS, grep `def('<code>'` in the prototype; not found or several matches: **stop and ask**.
- Neither an SRS nor a prototype: stop. A new feature is not broken into tasks from a chat description; a bug goes to `fix:` (skill `quick-fix`).
- If `docs/outputs/tasks/scr_<screen code>_tasks.md` exists, update it in place (keep issued IDs, mark a dropped task `Superseded`); do not create a second file.

## Ground rules
- **The SRS is the source of truth when there is one.** The prototype shows the UI and how actions behave; it neither replaces nor limits the SRS. A control the SRS names but the prototype lacks is still built; a prototype element the SRS does not define is not built.
- **No inference.** Write only what the SRS states. A value, rule, message, role, transition, or failure case the SRS does not give is written `SRS chưa quy định (<file> · Dòng N)`, never filled with a guess. If the task cannot be built without it, it is a `Block`; otherwise it goes to "Điểm SRS chưa quy định" for the BA. A proposal may follow, marked "đề xuất, chờ BA xác nhận"; the task does not use it until the BA confirms.
- **Cite every line.** `Dòng N` is the Excel row of the `## Dòng N` heading, not the md line number. Use the SRS code when there is one (`B2`, `TH1`, item number), plus file · Dòng. Inside a task the screen code may stand for the file (`3.6 Dòng 110`, `ref DS-02 Dòng 5`) when unambiguous.
- **Prototype-only mode** (no SRS). The prototype is the source, cited as `<file>.html · L<n>` with the `def` code. It does not define server rules, validation limits, roles, transitions, data scope, or failure cases: each one a task needs is `Prototype chưa quy định (<file>.html · L<n>)` and goes to the Block / open-points lists, never guessed. Sample data shows a value's shape, not its rule. Below, read "SRS" as "prototype" and skip what needs a raw heading.
- **Read only what a step needs.** Requirements come from the screen's own raw; open other files only where a step below says so.
- No test task (acceptance criteria are what `code:` tests), no estimates, no staffing.

## Step 1: Read the raw SRS (or the prototype screen)
Prototype-only mode: read the screen's `def` block and the helpers it calls; list one requirement per visible element (column, filter, field with label and sample value, button or row action, popup, toast text, `data-go` target) with `<file>.html · L<n>`. Work items are the same (UI, one per action, one per data need); the checks below apply where they can. Then classify actions in step 2.

Otherwise, read the screen's raw yourself and list every requirement, one row per bullet, with its code and Dòng. Find them by the raw's fixed headings:

| Raw heading | What to extract | Work item |
|---|---|---|
| Section 1 overview: goal, entry conditions, roles | Goal of the screen; who may open it and from where | Goes to the step or route it constrains |
| `Logic xử lý của hệ thống (các bước)` | Each step `B<n>`: processing flow, conditions, formulas, data scope, paging, sorting | **One work item per step** |
| `Quy tắc nghiệp vụ` and BA notes | Business rules, states and transitions, formulas | Goes to the step or action it limits |
| `Bảng dữ liệu` | Tables the screen uses | **One work item** for all tables |
| `Nguồn dữ liệu của màn` `[DS-xx]` | Source, how it is received; open its row in `raws/ref_nguon_du_lieu_tich_hop_raw.md` for the main fields, checks, error handling | **One work item** for all sources |
| Section 3 layout + section 4 items | Each field: label, type, format, default, value range, required, show/hide, "Lấy từ: Màn x.y, item n" | **One work item**: the UI |
| Section 4 item `[…] Hành động` + section 5 | Each action value `X`: trigger, validation, `TH<n>` cases, result, next screen | **One work item per action** (classified in step 2) |
| Section 6 messages | Wording, position, auto-dismiss, linked to its action by `Hành động = X` | Goes to its action |

Checks while extracting (each failure is recorded, see step 4):
- Logic `B1–B4` is often boilerplate copied across screens (default filter, reload, 20 rows/page, only permitted buttons). It is still a requirement. If no item, image, or prototype shows the control and the SRS does not say what it filters or shows, that part is `SRS chưa quy định`.
- "Lấy từ: Màn x.y, item n": open item n of x.y; it must exist and its value range must match. A mismatch is a Block with both Dòng.
- For each action value `X`: a value with no section 5 row, or a name in the item's explanation that is not in the value range, is a Block with both Dòng.
- Message wording that differs between sections 5 and 6, hard-coded values where the source is a dynamic catalog, an item that gives only its position, BA notes such as "chưa xác định" / "cần ... xác nhận", a missing failure `TH`: record each.

## Step 2: Match against the prototype
SRS-only mode: no prototype to open. Record "Không có prototype" in the "Not read" row, take UI behavior from SRS sections 3–5 only, and still classify each action (N / L / G / X / K) from section 5 and the target screen's raw.

Open the prototype file named in raw Dòng 2 (`docs/inputs/<file>.html`; in prototype-only mode, the only `.html` there) and the images in `raws/assets/<screen code>/`. In the current prototype a screen is `def('<code>', ...)`, a link is `data-go="<target>"` (navigate) or `data-toast` (stays on the screen; a processing action), and class `dan` marks a destructive button. Grep the screen's `def` line and the helper that renders the row actions.

For each requirement note the actual interaction: control and button, popup or confirm dialog, navigation target and mode, UI states (empty, loading, error, disabled, shown/hidden by role × status), default value, reload on change, state kept on return. Then compare both ways:
- **SRS has it, prototype lacks it:** still built; the UI behavior cites the SRS line and notes the prototype has no control.
- **Prototype has it, SRS lacks it:** not built; add a row to "Prototype có, SRS không quy định".

**Classify each action** by what it does **on this screen**. An event that only goes to another screen (`=> Đi đến màn hình x.y`) is N or L by what the target shows, even when its name sounds like a delete or a lock (3.6 "Inactive" only opens 3.5, so it is L). An event that processes here is G, X, or K. Grep the target's `def` line to see what it shows:

| Type | How to recognize | Tasks it produces |
|---|---|---|
| **N** điều hướng | Target shows no data of the clicked row: a choice list, an empty form, another list | No own task; a link in the UI task. Target goes under "Screens to break separately" |
| **L** lấy | Target shows or edits the clicked row (`kv(...)` values, a pre-filled `fld(...)`, a history `tbl(...)` of that record), or the SRS asks for a status check before opening | Backend: return that record by id with the fields the target's section 4 lists (read the target raw, sections 1 and 4, only now), rejecting a role or status that may not open it. Frontend: pass the row id to the target. Actions needing the same data share one Backend task |
| **G** ghi | Creates, saves, or sends ("Lưu nháp", "Gửi duyệt") | Frontend: validation, call, message, next screen. Backend: validation, save, status, history/audit. A side effect (notification, email, integration) is its own Backend task. Validation rules come from the data-entry screen the action works on |
| **X** xóa | Deletes or removes ("Xóa", "Gỡ") | Frontend: confirm popup, call, message, reload the list keeping filter and page. Backend: allowed role and status, in-use check, soft or hard delete, audit. What the SRS does not say (delete while in use, soft vs hard) is a Block |
| **K** khóa | Moves the record to a state that limits change: lock, unlock, Inactive, approve and lock, close | Frontend: confirm popup (reason field only if the SRS asks), call, message, refresh the row's status and actions. Backend: allowed transition from status and role, new status, history (who, when, reason), audit, the SRS effect on related data, other write APIs reject a locked record. A missing transition, reason rule, or effect is a Block |

The prototype never passes an id and its sample data may belong to another screen; use it to classify and to see interaction, not for field names or values.

**Check each navigation target in one grep:** its entry conditions list this screen and this action, and its role matches the role that acts (9.2: images in `raws/assets/9.2/` or the prototype; the 9.2 raw has no matrix values). A mismatch is a Block with both Dòng.

Record a source you could not open (no prototype, broken image, empty context) in the "Not read" row.

## Step 3: Break into tasks
Each work item from step 1 becomes a `### <work item>` heading under `## Tasks` and holds its tasks.

### Type
- **Backend**: tables (create or adjust), APIs, server validation, status transitions, history/audit, role and status checks, external integration or mock, side effects.
- **Frontend**: layout, controls, client validation, calling APIs, messages, popups, navigation, show/hide by role × status.
- **Fullstack**: one small flow whose API and UI only make sense together and fit one PR (e.g. a K action used only on this screen). Prefer separate Backend and Frontend tasks when the API is shared or the two sides can run in parallel.

### How to split
- **Tables:** one Backend task for the `Bảng dữ liệu` work item. Search `docs/outputs/designs/` and other `docs/outputs/tasks/` first; a table another screen already has is referenced in `Depends on`, not repeated. A schema change on existing data is its own task.
- **Data sources:** `[DS-xx]` with "Cách nhận" = API is an external API. A row in `docs/outputs/context/integrations.md` gives a Backend integration task; none gives a Backend mock returning the DS-xx "Trường dữ liệu chính". Its storage tables go in the tables task. Do not invent an endpoint.
- **Logic steps:** Backend and/or Frontend, whichever the step touches. A permission step gets a Frontend show/hide task and a Backend task that rejects the wrong role or status; hiding a button does not replace the server check. Steps that extend one API (filter, paging, sort) chain their Backend tasks.
- **UI:** one Frontend task: layout, every section 4 item, and all type N links.
- **Actions:** by type, as in step 2. Before writing an L, G, X, or K Backend task, search `docs/outputs/tasks/` for the same API or behavior; if found, depend on it instead.
- A Frontend task that calls an API depends on the Backend task (or mock) that defines it. Order: tables → integration/mock → API and rules → UI.
- When only part of a work item is blocked, split that part into its own task so the rest can run. Drop layers `tech.md` does not use.

### Fields of a task (all required)
Each task starts with a `#### TASK-<code>-<NN>` heading and uses no heading inside its block (fields are bullets, as in the template): `code:` reads one task from its heading to the next one, so the task must hold everything it needs.

| Field | Content |
|---|---|
| Type | Backend / Frontend / Fullstack |
| Source | SRS codes and file · Dòng of every line the task covers, including target raws |
| Description | What the task delivers, one or two sentences |
| Business rules | Rules, conditions, formulas, states, permissions; each with its code or Dòng |
| Input | Fields or parameters: type, required, format, value range, as the SRS gives them |
| Output | Returned data, record state, message (exact SRS wording, position, duration), next screen |
| Exceptions | Each failure case: condition → handling (message, state kept, where the error shows), with its `TH` or Dòng |
| UI behavior | Control, popup, navigation, UI states from step 2; "Không" for a pure Backend task |
| Acceptance criteria | Numbered, testable `Khi … thì …` lines: one per rule, exception, and UI state; each cites its code or Dòng |
| Depends on | Task IDs, or "Không" |
| Scope | Layer and area to change: tables, API (purpose and method, not an invented path), screen and route, module from `modules.md` when it names one. The repo is not read here; do not name files |
| Block | One line per gap: file · Dòng (both sides of a conflict) and what is missing, or "Không". A Block makes the task unbuildable until the BA answers |

## Step 4: Trace back
- **Traceability:** every requirement row from step 1 lists the task IDs that cover it, or sits under "Not planned" with a reason. A requirement with neither means the breakdown is not finished.
- **Every task traces to the SRS:** a task, rule, field, or acceptance criterion with no Source line is removed.
- **No inference:** scan the tasks for defaults, sort orders, wordings, roles, limits, transitions, and endpoints. Each one is cited, or replaced with `SRS chưa quy định` and listed under "Điểm SRS chưa quy định" (or as a Block).
- **Parallel summary:** waves from `Depends on` (wave 1 has none). A task with a Block, or depending on one, goes under "Not runnable yet" with its file · Dòng. Give the longest chain, counting blocked tasks. Say the waves come from dependencies only; tasks of one wave that change the same file are merged one after another ([git-workflow.md](../../rules/git-workflow.md)).
- No secrets or real data. Then write the file from the template.

## Handoff
Report: the file; work items and number of tasks by type; the action classification (N / L / G / X / K per action); waves and longest chain; each Block (task, file · Dòng, what is missing); points the SRS leaves open; prototype elements the SRS does not define; requirements not planned; tasks taken from target raws; sources not read; and the next prompt: `code: TASK-<code>-<NN>` for a task without a Block, or the questions for the BA.
