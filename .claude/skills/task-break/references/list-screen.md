# List screens

Open when the screen being broken down has "(danh sách" in its name, or section 4 has a `Table` item with per-row actions. Use together with the general rules in [SKILL.md](../SKILL.md).

## Standard task set
A row below becomes a task only when the screen's SRS has a matching source. Without a source, drop it; do not add it yourself.

| # | Layer | Task | Source in the raw | Condition |
|---|---|---|---|---|
| 1 | DB | Design or adjust the tables the screen uses | Section 2 "Bảng dữ liệu" | A table that already has a task/plan on another screen is referenced |
| 2 | BE | List API: pagination, sorting, filters, fields for each column, row status, data scope, view permission check | B1–B3; the `Table` item and its columns | |
| 3 | FE | Build the screen from the layout, adding section 4 items the prototype lacks; explicit navigation (tabs, buttons, links) | Sections 3, 4, 5 | |
| 4 | FE | Buttons/actions shown by role × row status | B4; action items; 9.2 | |
| 5 | Khác | Mock API or `DS-xx` integration, wired into the controls that use that data | Section 2 "Nguồn dữ liệu"; ref DS-xx | Only if the screen has a control using that data, and no API/mock exists in `integrations.md` or another screen's tasks |
| 6 | FE | Filters: default value, reload on change, kept on return | B1, B2 | Only if section 4 has a filter item; otherwise `Blocked` |
| 7 | BE + FE | Each in-row processing action (submit for approval, delete, change status): separate BE and FE tasks | Sections 5, 6 | |
| 8 | Khác | Side effects: notification, email, integration | Section 5 | If the service or recipients are unclear, `Blocked` |
| 9 | Test | BE: pagination, sorting, wrong role, wrong status, out-of-scope data. FE: scenarios per role × status | | Always |

An action that only navigates to another screen gets no task on the list screen. Record it under "Other-screen dependencies" with the prompt `task:break:<target screen file>`.

## Checks specific to list screens
- **Logic B1–B4 is often boilerplate.** The default filter / reload on filter change / 20 rows per page / only permitted buttons sentences are copied verbatim across many screens. Check each sentence against the section 4 items, the layout image, and the prototype. A sentence that mentions a control found in none of the three becomes a question.
- **Columns marked "Lấy từ: Màn x.y, item n".** Open item n of screen x.y: the item must exist and its value range must match what the list shows. A mismatch becomes a question.
- **Status × action × role table.** Build it from the action items and check each cell against 9.2 and the target screen's entry conditions. A mismatched cell becomes a question.
- **Processing on a list with no input fields.** If the SRS asks for "line message tại trường lỗi", it cannot be done on a list; ask how errors are shown.
- **Navigation after processing.** The target screen must admit the role that just acted.

## Example: Màn 3.6 Học phí niên chế (danh sách)
Shown in English for brevity; write the actual tasks file in Vietnamese from the template. SRS terms stay as written: Kỳ (term), Khóa (cohort), Ngành (major), CV TCKT / TP TCKT (specialist / head of department).

Source: `scr_3.6_hoc_phi_nien_che_raw.md`. Also read: image `assets/3.6/dong35_1.jpg`, prototype `#3.6`, ref DS-02, raws 3.3 / 3.4 / 3.5 / 3.12, image `assets/9.2/dong35_1.jpg`. Context `tech.md`, `modules.md`, `integrations.md` is still empty and `project.yaml` declares no repo, so no table or API could be confirmed as existing.

| ID | Layer | Task | Source | Status |
|---|---|---|---|---|
| 01 | DB | `tc_chinh_sach` (add "Hiệu lực đến"), `tc_chinh_sach_don_gia`, `tc_phe_duyet`, `ht_nhat_ky` | Dòng 24–28, 92 | Proposed |
| 02 | BE | List API: 20 rows/page, newest first, columns from items 9–15, row status; only roles with "Xem chính sách" in 9.2 | Dòng 17, 19, 86–93 | Proposed |
| 03 | FE | Build the screen from the image/prototype and items 1–18; navigation: tabs, "Danh mục loại chính sách" button, "Tạo chính sách" button (niên chế preselected), "Tạo chính sách niên chế →" link | Sections 3–5 | Proposed |
| 04 | FE | Show buttons/actions by role × status | Dòng 20, 82, 83, 95; 9.2 | Proposed |
| 05 | Khác | Mock the DS-02 API (terms) and wire it into the filter | Dòng 31; ref DS-02 | Blocked (Q1) |
| 06 | FE | Kỳ filter: current term by default, reload, kept on return | Dòng 17–18 | Blocked (Q1) |
| 07 | BE | "Gửi duyệt": validate required items 9–13 of 3.12; Nháp → Chờ duyệt; write `tc_phe_duyet`, `ht_nhat_ky`; CV TCKT only, Nháp records only | Dòng 110; 3.12 Dòng 88–92 | Proposed |
| 08 | FE | "Gửi duyệt": call the API, toast, navigation, error display | Dòng 110, 117–118 | Blocked (Q4, Q5) |
| 09 | BE | Notification and email to the next-level approver | Dòng 110 | Blocked (Q6) |
| 10 | FE | Navigation for Sửa / Tạo bản mới / Inactive / Lịch sử / Xem duyệt | Dòng 95, 106–109 | Blocked (Q3, Q7, Q8) |
| 11 | Test | Tests for 02, 04, 07, and the remaining tasks once unblocked | | Proposed |

Other-screen dependencies (no IDs issued on 3.6):
- 3.5: current policy, version history, UI for a new version / Inactive. Prompt: `task:break:scr_3.5_chinh_sach_da_khoa_phien_raw.md`.
- 3.3: accepts "Học phí niên chế" preselected (Dòng 83).
- 3.12: the input form; source of columns 10–14.
- 3.4: the approval screen after submission.

Open questions:

| # | Source | Issue | Proposal | Blocks |
|---|---|---|---|---|
| Q1 | 3.6 Dòng 17–18; section 4 Dòng 79–96; image row 35 | B1–B2 filter by Kỳ, but section 4, the image, and the prototype have no filter. B1–B4 appear verbatim on 18 screens | BA confirms whether a filter exists and on which field | 05, 06 |
| Q2 | 3.6 Dòng 17; 9.2 | B1 uses the user's data scope (9.4), but 9.2 does not mark "Phạm vi" for "Xem chính sách" | Assume policies are not partitioned by unit | — |
| Q3 | 3.6 Dòng 95, 109; 3.3 Dòng 14, 22 | "Sửa" goes to 3.3 (choose type), while 3.3 B2 opens 3.12. The BA noted "không mở thẳng Màn 3.12 ở chế độ sửa" | Decide: open 3.12 in edit mode, or 3.3 takes the record id and forwards | 10 |
| Q4 | 3.6 Dòng 110, 117 | TH2 asks for "line message tại trường lỗi", but the list has no input fields. No TH for a failed save | Proposal, pending BA confirmation: missing data → toast listing the missing fields; failure → toast "Gửi duyệt thất bại" and stay on the list | 08 |
| Q5 | 3.6 Dòng 110; 3.4 Dòng 9; 9.2 | Success goes to 3.4, but 3.4 is for Trưởng phòng; CV TCKT lacks "Duyệt / từ chối" | Stay on 3.6 and reload the list | 08 |
| Q6 | 3.6 Dòng 110 | Does a notification/email service exist? Who is the next-level approver and where does it come from (TP TCKT role, by unit)? | — | 09 |
| Q7 | 3.6 Dòng 106–108; 3.5 Dòng 9, 11–14; 9.2 | 3.5 accepts only "Tạo bản mới" from 3.6, not "Inactive" or "Lịch sử". 3.5 is for Trưởng phòng only, but 3.6 is for CV and 9.2 gives both CV and TP "Tạo phiên bản mới / Inactive" | BA adds 3.5's entry conditions and roles | 10 |
| Q8 | 3.6 Dòng 95; 3.4 Dòng 11–14 | "Chờ duyệt => Xem duyệt" is in the explanation but not in the value range, has no section 5 event, and 3.4 does not accept entry from 3.6 | Add or drop "Xem duyệt" | 10 |
| Q9 | 3.6 Dòng 110, 118 | Toast wording differs between sections 5 and 6 | Use the section 6 wording (Dòng 118) | — |
| Q10 | 3.6 Dòng 92; 3.12 Dòng 92 | The BA asks to add a required "Hiệu lực đến"; does the "Hiệu lực" column show one date or a range? | Store both dates; display "từ – đến" | — |
| Q11 | 3.6 Dòng 88–89; 3.12 Dòng 89–90 | Khóa is hard-coded K64–K68 and Ngành is only "Toàn trường", while DS-02 provides the khóa/ngành catalog and the prototype shows specific ngành | Take khóa/ngành from DS-02; settle it on 3.12 | — |
| Q12 | 3.6 Dòng 19 | Is "thời gian mới nhất" creation, update, or effective time? | Creation time | — |
