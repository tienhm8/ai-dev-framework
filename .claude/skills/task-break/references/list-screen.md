# List screens

Open when the screen being broken down has "(danh sách" in its name, or section 4 has a `Table` item with per-row actions. Use together with the general rules in [SKILL.md](../SKILL.md).

## Standard task set
A row below becomes a task only when the screen's SRS has a matching source. Without a source, drop it; do not add it yourself. A missing control in the prototype or the image is not "no source": the SRS decides.

| # | Layer | Task | Source in the raw |
|---|---|---|---|
| 1 | db | Tables the screen uses: create or adjust (referenced if another screen's task already has them) | Section 2 "Bảng dữ liệu" |
| 2 | be | List API: pagination, sorting, filters, a field per column, row status, data scope, view permission check | B1–B3; the `Table` item and its columns |
| 3 | fe | Build the screen from the layout, adding section 4 items the prototype lacks; tabs, buttons, links | Sections 3, 4, 5 |
| 4 | fe | Load the list from the API; filters: default value, reload on change, kept on return | B1, B2 |
| 5 | fe | Buttons and actions shown by role × row status | B4; action items; 9.2 |
| 6 | be, fe | `DS-xx` source: external API → integration task; no API → mock API returning the "Trường dữ liệu chính", wired into the controls that use it | Section 2 "Nguồn dữ liệu"; ref DS-xx |
| 7 | fe, be | Each in-row processing action (submit for approval, delete, change status): FE validation, BE validation, BE save + history, FE call + message + next screen | Sections 5, 6 |
| 8 | be | Side effects: notification, email, integration | Section 5 |
| 9 | be, fe | The screen a row action exists to carry out (for example the lock / version / Inactive screen), from that screen's raw | Section 5 → target raw |
| 10 | be | Role and status check per action (the server enforces what the FE hides) | Action items; 9.2 |

Plain navigation (tabs, menu, header buttons, links to a general form or list) is only a link in task 3; the target is named under "Screens to break separately".

Split a task whose flow is partly unclear (one action out of five, the access rule apart from the screen) so that the clear part has no `Block` and lands in a wave. A list API depends on the tables, not on the task that fills them from an external system: it can be built and tested on seed data.

## Checks specific to list screens
- **Logic B1–B4 is often boilerplate.** The default filter / reload on filter change / 20 rows per page / only permitted buttons sentences are copied across many screens, so check each against section 4, the image, and the prototype. The SRS wins: a sentence that names a control found nowhere else is still a requirement. Write the task with the control as an assumption (`giả định: …`); add a `Block` only when nothing in the SRS tells what the control filters or shows.
- **Columns marked "Lấy từ: Màn x.y, item n".** Open item n of screen x.y: the item must exist and its value range must match what the list shows. A mismatch is a Block with both Dòng.
- **Status × action × role.** Build it from the action items, 9.2, and the target screen's entry conditions. A cell where they disagree is a Block.
- **Processing on a list with no input fields.** If the SRS asks for "line message tại trường lỗi", it cannot be shown on a list; Block it and say where the error appears.
- **Navigation after processing.** The target screen must admit the role that just acted.

## Example: Màn 3.6 Học phí niên chế (danh sách)
Shown in English for brevity; write the actual tasks file in Vietnamese from the template. Terms stay as written: Kỳ (term), Khóa (cohort), Ngành (major), CV TCKT / TP TCKT (specialist / head of department).

Source: `scr_3.6_hoc_phi_nien_che_raw.md`. Also read: image `assets/3.6/dong35_1.jpg`, ref DS-02, raws 3.3 / 3.4 / 3.5 / 3.12, image `assets/9.2/dong35_1.jpg`. Context files are empty and no repo was read, so no table or API is confirmed as existing.

```
TASK-3.6-01
Task: db: tc_chinh_sach (giả định: add a "hiệu lực đến" column, as the BA note asks), tc_chinh_sach_don_gia, tc_phe_duyet, ht_nhat_ky, and the DS-02 tables dm_ky_hoc, dm_khoa, dm_nganh, dm_lop
Source: 3.6 Dòng 24–27, 31, 92; ref DS-02 Dòng 5
Depends on: Không
Block: Không

TASK-3.6-02
Task: be: sync DS-02 (terms, cohorts, majors, classes) from QLĐT by the "API đồng bộ", daily; unique code; an entry deleted at QLĐT is only hidden from new choices
Source: 3.6 Dòng 31; ref DS-02 Dòng 5
Depends on: TASK-3.6-01
Block: ref DS-02 Dòng 5: the QLĐT API (endpoint, authentication, format) is not documented; integrations.md is empty

TASK-3.6-03
Task: be: list API: 20 rows/page, newest first (giả định: by creation time), filter by Kỳ (default: current term from dm_ky_hoc start/end dates), the Kỳ options, columns Mã/Khóa/Ngành/Kỳ/Mức thu/Hiệu lực/Trạng thái, data scope by 9.4
Source: 3.6 Dòng 17, 19, 86–93; ref DS-02 Dòng 5
Depends on: TASK-3.6-01
Block: Không

TASK-3.6-04
Task: fe: build the screen from the image: banner, 8 tabs, 8-column table, status tags, link "Tạo chính sách niên chế →"; items 1–18; navigation of tabs and header buttons ("Tạo chính sách" opens 3.3 with niên chế preselected)
Source: 3.6 Dòng 35, 79–96, 102–105, 111
Depends on: Không
Block: Không

TASK-3.6-05
Task: fe: load the table from the list API; Kỳ filter (giả định: a Kỳ dropdown above the table; section 4 has no item for it): default current term, reload on change, kept when coming back to the screen
Source: 3.6 Dòng 17, 18, 19
Depends on: TASK-3.6-03, TASK-3.6-04
Block: Không

TASK-3.6-06
Task: fe: show the textlinks of "Hành động" by row status and role: Nháp → Sửa, Gửi duyệt; Đã duyệt · Khóa → Tạo bản mới, Inactive; Inactive → Lịch sử; the two header buttons for CV TCKT only
Source: 3.6 Dòng 20, 82, 83, 95; 9.2 image
Depends on: TASK-3.6-04
Block: Không

TASK-3.6-07
Task: be: reject an action when the role or the row status does not allow it (Gửi duyệt only on Nháp, by CV TCKT)
Source: 3.6 Dòng 20, 95; 9.2 image
Depends on: TASK-3.6-01
Block: Không

TASK-3.6-08
Task: fe: Gửi duyệt: validate the required fields and input constraints of 3.12 (items 9–13) => call the API => toast "Gửi duyệt thành công. Hồ sơ đã chuyển tới người duyệt." (3 s, top right; giả định: the wording of section 6) => next screen. Failure: toast "Gửi duyệt thất bại" and stay on the list (đề xuất, chờ BA xác nhận)
Source: 3.6 Dòng 110, 117, 118; 3.12 Dòng 87–93, 110–113
Depends on: TASK-3.6-06, TASK-3.6-09
Block: 3.6 Dòng 110, 117: "line message tại trường lỗi", but the list has no input field
Block: 3.6 Dòng 110: no TH for a failed save
Block: 3.6 Dòng 110 and 3.4 Dòng 9: after a successful submit 3.6 goes to 3.4, a screen for Trưởng phòng TCKT only, while 9.2 gives "Gửi duyệt" to CV TCKT only

TASK-3.6-09
Task: be: Gửi duyệt: validate the required fields and constraints (Mã 1~20, Mức thu numeric 1~15, Kỳ, Khóa, Ngành, Hiệu lực từ required) => save status Chờ duyệt, write tc_phe_duyet and ht_nhat_ky
Source: 3.6 Dòng 110; 3.12 Dòng 87–93, 110–113
Depends on: TASK-3.6-01, TASK-3.6-07
Block: Không

TASK-3.6-10
Task: be: send notification and email to the next-level approver after Gửi duyệt
Source: 3.6 Dòng 110
Depends on: TASK-3.6-09
Block: 3.6 Dòng 110 and Dòng 81: no notification/email service is documented, and "người duyệt cấp tiếp theo" is not defined (only "duyệt 2 cấp")

TASK-3.6-11
Task: be: current policy and version history of a locked policy; create a new version (copy content, version +1, status Nháp); Inactive (not used for new periods, issued bills unchanged)
Source: 3.5 Dòng 17–19, 85–98; 3.6 Dòng 106–108
Depends on: TASK-3.6-01
Block: Không

TASK-3.6-12
Task: fe: build screen 3.5 (banner, buttons "Chuyển Inactive" and "Tạo phiên bản mới", v2 and v3 blocks, version history table) and call the API of TASK-3.6-11
Source: 3.5 Dòng 78–98, 105, 106
Depends on: TASK-3.6-11
Block: Không

TASK-3.6-13
Task: fe: "Sửa" opens the policy form
Source: 3.6 Dòng 95, 109; 3.3 Dòng 14, 22; 3.12 Dòng 11–12
Depends on: TASK-3.6-06
Block: 3.6 Dòng 95, 109 and 3.12 Dòng 11–12: "Sửa" goes to 3.3, but 3.12 lists no "Sửa" entry and 3.3 B2 (Dòng 22) opens 3.12

TASK-3.6-14
Task: fe: Chờ duyệt → textlink "Xem duyệt"
Source: 3.6 Dòng 93, 95; 3.4 Dòng 13
Depends on: TASK-3.6-06
Block: 3.6 Dòng 95 and 3.4 Dòng 13: "Xem duyệt" is not in the value range, has no event in section 5 (Dòng 106–111), and 3.4 accepts only "Gửi duyệt" from 3.6

TASK-3.6-15
Task: fe: who may open 3.5 from 3.6, and where "Chuyển Inactive" returns to
Source: 3.5 Dòng 9, 14, 105; 3.6 Dòng 9, 107–108; 9.2 image
Depends on: TASK-3.6-12
Block: 3.5 Dòng 14 and 3.6 Dòng 107–108: 3.5 lists only "Tạo bản mới" as an entry from 3.6, not "Inactive" or "Lịch sử"
Block: 3.5 Dòng 9 and 3.6 Dòng 9: 3.5 is for Trưởng phòng TCKT, 3.6 for Chuyên viên TCKT, while 9.2 gives both roles "Tạo phiên bản mới / Inactive"
Block: 3.5 Dòng 105: "Chuyển Inactive" returns to 3.1, a tín chỉ list, not to 3.6
```

Parallel (from `Depends on` only; the repo was not read):

| Wave | Tasks (can start together) | Starts after |
|---|---|---|
| 1 | 01, 04 | Không |
| 2 | 03, 06, 07, 11 | 01, 04 |
| 3 | 05, 09, 12 | 03, 07, 11 |

Not runnable yet: 02 (ref DS-02 Dòng 5), 08 (3.6 Dòng 110, 117; 3.4 Dòng 9), 10 (3.6 Dòng 81, 110), 13 (3.6 Dòng 95, 109; 3.12 Dòng 11–12), 14 (3.6 Dòng 95; 3.4 Dòng 13), 15 (3.5 Dòng 9, 14, 105; 3.6 Dòng 9, 107–108).
Longest chain: four tasks, and three chains reach it: 01 → 07 → 09 → 08, 01 → 07 → 09 → 10, and 01 → 11 → 12 → 15. Each ends in a blocked task, so the Blocks of 08, 10, and 15 hold the end of the flow.

Screens to break separately: 3.3 (accepts "Học phí niên chế" preselected, 3.6 Dòng 83), 3.12 (input form), 3.4 (approval screen after submit), 3.23 (policy type catalog). Prompt: `task:break:<screen file>`.

Assumptions: the Kỳ filter control (task 05); "thời gian mới nhất" = creation time (task 03); the "hiệu lực đến" column (task 01); the toast wording follows section 6 (task 08); "Xem chính sách" in 9.2 is the view permission for task 03.
