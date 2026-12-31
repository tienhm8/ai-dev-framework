---
name: db-design
description: "Design the database schema for one task or screen from SRS invariants and real queries: tables, columns, constraints, indexes, data scope, volume, and what already exists, written to docs/outputs/designs/db_<code>.md. Use when the user types db: or database:, or asks to design tables. Designs only; changing existing data goes to db-migration."
---

# Skill: db-design

Triggered by `db:` / `database:`. Produces a **design**: no model, no migration file, no SQL run against any database. Writing the model and migration files for an approved design is `code-generation` (`code: TASK-…`), which loads this skill again for the contract. If the user types `db: TASK-…` and the design file already holds an approved design, load `code-generation` instead of redesigning. Hard limits: [git-workflow.md](../../rules/git-workflow.md); how to report checks: [validation-evidence.md](../../rules/validation-evidence.md).

Where it sits: `task:break` → `db:` → `code:` → `tạo commit` → `tạo pr`. Template for the output: [db-design-template.md](templates/db-design-template.md). Write the content in Vietnamese; keep the template's English headings and status values (`Chưa kiểm chứng`, "Không", `Chưa chạy`) as written.

## Gate: stop and ask
1. **Input.** A `TASK-<code>-<NN>` of layer `DB`, a `scr_<code>_*_raw.md`, or a plain description. A task that is `Blocked (Qn)` is not designed: report the question.
2. **Engine.** From the prompt, then `docs/outputs/context/tech.md`, `project.yaml`, or the code. Unknown: ask; do not guess. Load the matching engine skill (`postgresql` / `mongodb` / `redis`) and only that one; Redis is for cache and short-lived data, never the source of truth.
3. **Existing schema.** Read the repo (models, migrations), `docs/outputs/designs/`, and other screens' tasks before saying a table exists. A table that exists and must change is a migration: hand that part to `db-migration`; do not alter it in place in the design. Without a repo, mark every "exists" claim `Chưa kiểm chứng`.

## Read first, then derive
The SRS section "Bảng dữ liệu" gives table names and purpose only, and says the names are proposals the developer adjusts. Columns come from elsewhere:

| Source | Yields |
|---|---|
| Raw section 4, item definitions | One column per stored field. Read these item fields: `[Loại item]` (textbox, droplist, datepicker) and `[Ràng buộc input / Số, Chữ]` for the type; `[Required]` (O/X) for nullability; `[Ràng buộc input / Min~max length]` for size; `[Phạm vi giá trị]` for a `CHECK` or foreign key; `[Default value]` for the default; `[Giải thích bổ sung]` for meaning and source. Three cautions: (1) the length counts characters as typed, so `1~15` for an amount shown as `9.100.000` includes the separators; derive precision and scale from the rule, and ask when the SRS gives none. (2) `Required` may apply only at a transition (for example submit for approval, not saving a draft); check the screen's save and submit rules before `NOT NULL`, and if drafts may be incomplete, enforce it with a status-dependent `CHECK` or in the use case. (3) A droplist's value range is a foreign key only when the SRS names a stored catalog (for example a `DS-xx` source), not a fixed list |
| Item "Lấy từ: Màn x.y, item n" | The column's owner is that screen; reference it, do not duplicate the column |
| Raw section 1, logic `B<n>`, and the BE task | The queries: filters, sort order, page size, scope. These decide the indexes |
| `ref_nguon_du_lieu_tich_hop_raw.md`, row `DS-xx` | Storage table (`dm_*`), key fields, "Kiểm tra khi nhận" (a stated unique key becomes a `UNIQUE`), "Xử lý khi lỗi" (an upstream delete that only hides the value means a state column, no cascading delete) |
| Screen 9.2 (images or prototype) | Role and data scope: which column scopes a row (owner, unit, tenant) |
| Status and approval rules, history or log tables named in the SRS | State machine values, history tables, who and when columns |

Every column traces to a `Dòng N` or to a question. A field the UI needs that the SRS does not define is a question, not a guess.

## Design rules
1. **Invariants first.** Put in the database what must always hold: primary key, `NOT NULL`, `UNIQUE`, `CHECK`, foreign key with an explicit `ON DELETE`. The application is not the only writer, and a race between two requests defeats an application-side check.
2. **Types by meaning.** Money as an exact decimal with a stated scale and currency, never floating point. A date with no time of day is a date; an instant is a timestamp with time zone. Identifiers are one consistent type across tables. Document-shaped data goes in a JSON column only when it is read and written as a unit; a field you filter, join, or constrain is a column.
3. **State.** A status with a fixed set of values gets a `CHECK` or a lookup table, not a native enum (a PostgreSQL enum value cannot be removed). Keep the allowed transitions with the use case, and record who and when for each transition in a history table if the SRS asks for one.
4. **Delete.** Choose per table: hard delete, an inactive state, or versioned rows. Data referenced by approvals, invoices, or logs is never cascade-deleted; say so in the design.
5. **Scope.** Where a role sees only part of the rows, the scope column (owner, unit, tenant) is part of the table and of the indexes. A guard alone does not scope a query.
6. **Indexes follow queries.** Each index names the query it serves (filter, sort, join, uniqueness). Composite order follows equality filters first, then the sort. Index the referencing side of a foreign key that is joined or deleted from. Drop a candidate that an existing index prefix already covers. State the write cost.
7. **Volume and retention.** Rows today, growth, and retention, from the SRS or the owner. Unknown: write `Not estimated` and the reason; do not invent numbers. A table that grows without bound needs a retention or archive decision.
8. **Primary key.** On aisoft-backend and projects derived from it (PostgreSQL or MongoDB), every table's key is `_id`. On PostgreSQL the type follows the decorator the repo has: `uuid` for `@UuidPrimaryKey`, `varchar` for `@StrV7Uuid` or `@StrObjectId`; the application generates the value (UUIDv7, or ObjectId on an older Base), with no database `DEFAULT`; on MongoDB (log-like data) it is an ObjectId string. Do not design an `id`, `serial`/`identity`, or UUIDv4 key for these tables. A column that refers to another PostgreSQL record is `<entity>Id`, of the same type as the target `_id`, with a foreign key; a reference across the two databases is a string with no foreign key. A code that users see is a separate `ma` column with `UNIQUE`. Details: the `be` skill, [Primary key `_id`](../be/references/postgres-sequelize.md#primary-key-_id). Confirm this convention in the repo's models before applying it; another stack follows its own repo.
9. **Naming and conventions** follow the repo's existing tables (prefixes such as `tc_`, `dm_`, `ht_` in the SRS). Do not rename an existing table or column in a design.
10. **Sensitive data.** A column holding personal data, a credential, or a secret is marked, with a reason it must be stored and how it is protected. Load `owasp` for it (see [skill-routing.md](../../rules/skill-routing.md)). A role or tenant rule also loads `authorization`.

## Check the design
- Walk each AC and each query from the BE task through the design: can it be answered with the planned indexes, and can an invariant be violated through any write path?
- With a disposable database and synthetic data of a stated size, run the main queries with the engine's explain output and record the plan. Never use real or shared data. If you cannot run it, write "chưa chạy" and what remains unverified.
- List what you rejected and why (an alternative key, embedding vs referencing, a denormalized column), with the trade-off.

## Output
Write the design with the template into `docs/outputs/designs/db_<code>.md` (one file per screen; create the folder if missing). If the file exists, update it in place and keep everything else, including what a person wrote. Without a task or a screen, answer in the reply and say that no file was written. The design stays `Draft`.

## Handover
Report: the file, tables added or changed, constraints and indexes with the query each serves, existing data affected (and the hand-off to `db-migration`), decisions that need a person (key choice, delete policy, retention, sensitive columns), open questions with `Dòng N`, the checks run or not run, and the next prompt (`code: TASK-<code>-<NN>`). An authorized person (Tech Lead or DBA) approves the design before any schema is created.
