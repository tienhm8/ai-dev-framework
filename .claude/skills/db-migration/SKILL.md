---
name: db-migration
description: "Plan and write a safe change to a schema or data that already exists: expand, backfill, shift, contract, with lock estimates, stop conditions, a rollback per step, and old/new application compatibility. Use when the user types migration: or migrate:, or changes a table that holds data. Runs only on disposable databases."
---

# Skill: db-migration

Triggered by `migration:` / `migrate:`, or by any change to a table, column, constraint, index, or stored value **where data already exists** (a new empty table is `db-design`). Hard limits: [git-workflow.md](../../rules/git-workflow.md); how to report checks: [validation-evidence.md](../../rules/validation-evidence.md). Template for the plan: [migration-plan-template.md](templates/migration-plan-template.md). Write the content in Vietnamese; keep the template's English headings and status values ("theo người dùng", "Không", `Chưa chạy`) as written.

**What AI does and does not do.** It plans the migration, writes the migration files, and tests them on a disposable local database. It never runs a migration, backfill, import, or deploy against a shared, staging, or production database, and never confirms a backup it cannot see. A person runs those steps from the runbook this skill produces.

## Gate: stop and ask
1. **What changes.** Table, columns, and the target shape, from the approved task or design (`db-design`; plan `docs/plans/plan_<code>_be_db.md`). No task or design for a structural change: ask.
2. **Engine and version.** From `tech.md`, `project.yaml`, or the code (ask if unknown). Load the engine skill. Lock behavior depends on the version, so name it.
3. **The data.** Rows in each affected table, the largest, and how fast it grows. Unknown: ask the owner or write `Not estimated`; "unknown size" is a risk to record, never a reason to assume it is small.
4. **Deploy model.** Can the previous and the new application version run against the same schema at once (rolling deploy, several instances)? Who runs the migration and in which window? A downtime window is a decision for a person.
5. **Backup and restore.** Ask whether a verified backup and a restore path exist for the destructive step. Record the answer as "theo người dùng"; AI cannot verify it.
6. **Branch.** The branch is `<type>/<TASK-ID>-…` (not `master`, `develop`, or `release/*`) before any file is written.

## Classify, then choose the shape
| Change | Risk | Shape |
|---|---|---|
| Add a nullable column, add a table, add an index | Low; the lock and the index build still need estimating | One step |
| Add `NOT NULL`, `UNIQUE`, `CHECK`, or a foreign key to a populated table | Medium: a full scan under a lock, and it fails on bad existing rows | Check for violating rows first; add the constraint in a non-validating form, then validate |
| Rename a column or table, change a type, split or merge columns | High: the old code breaks the moment it runs | Expand → backfill → shift → contract; never an in-place rename while the old version is running |
| Drop a column, table, or constraint; delete or overwrite data | Irreversible without a backup | Contract step only, in a **later release**, after a stated wait and a backup |
| Backfill only | Load, locks, and drift while it runs | Batched, repeatable, resumable |

## Plan in phases (expand → backfill → shift → contract)
1. **Expand.** Additive changes only, safe for the old application. Nothing the old code reads is removed or changed.
2. **Release the code** that tolerates both shapes: it writes both (or the new one) and reads the new one with a fallback. Until this is deployed, the backfill is not started.
3. **Backfill.** Existing rows move to the new shape:
   - repeatable: running it twice leaves the same result; it selects only rows not yet done;
   - in batches by primary-key range, one short transaction per batch, with a pause between batches, so locks, replication lag, and table bloat stay bounded;
   - resumable after a crash, with a progress log that holds identifiers and counts, never personal data;
   - a reconciliation query that compares counts and a checksum or sample before and after.
4. **Shift.** Switch reads (and then writes) to the new shape; add the validating constraints once the data is clean. Keep the old shape intact.
5. **Contract.** Remove the old shape in a later release, only after the new shape has run for the stated period and a backup is confirmed.

Write for every step: the statement, the lock it takes and for how long, the measured or `Not estimated` duration, the **stop condition** (for example, a batch longer than N seconds, an error count above zero, replication lag above N), the rollback, and compatibility with the previous application version. A step that cannot be reversed says so and says what replaces the rollback (a restore, or a forward fix) and who decides.

## Write the files
- Follow the repo's migration mechanism and naming; the base keeps production schema changes in `sequelize/migrations` (`npm run db:migrate`), and outside production the app may alter the schema when it starts. See [PostgreSQL with Sequelize](../be/references/postgres-sequelize.md). Starting the app runs against the database named in `.env`, so point `.env` at a disposable database first.
- Change the model and the migration in the same PR, and check on a disposable database that the migrated schema and the model agree.
- Give each migration a `down` step, or state why it is forward-only. Do not edit a migration that has already been applied or merged; add a new one.
- A data fix is its own migration or script, kept separate from the DDL, so the DDL can be reverted without touching the data.
- No credentials, personal data, or real values in the files or the logs.

## PostgreSQL notes
Engine behavior (what rewrites a table, which lock each statement takes, the lock queue, safe forms for `NOT NULL`, constraints, and indexes) is in the `postgresql` skill: [DDL locks](../postgresql/references/ddl-locks.md), measured on PostgreSQL 15.20 and rerunnable. Decisions this skill takes from it:
- Name the version in the plan; the figures were measured on 15, and `NOT NULL` via a validated `CHECK` needs 12 or later.
- Set `lock_timeout` on the migration session and retry: a DDL statement that waits for a lock makes later queries wait behind it, even plain reads (reproduced: a `SELECT` took about 5 s instead of milliseconds). Do not start DDL while a long transaction is open.
- `CREATE INDEX CONCURRENTLY` cannot run inside a transaction: check that the migration runner does not wrap each migration in one.
- A concurrent unique build over duplicates fails and leaves an invalid index; check for duplicates first, and drop the invalid index before retrying.
- `int → bigint` and `DEFAULT clock_timestamp()` rewrite the table; `varchar` widening and `DEFAULT now()` do not.
- Batch updates by key range with a short transaction each; a single update of every row doubled the table size in the lab.

MongoDB has no DDL: both document shapes coexist, readers tolerate both, the backfill runs in `_id` ranges, and index builds are planned like the PostgreSQL ones (check the server version's build behavior before relying on it). For Redis there is no schema migration: a change of cached value shape is a new key prefix or version, and old keys expire by TTL. These two notes are general guidance; the `mongodb` and `redis` skills do not cover them yet, so state what you verified.

## Test, on a disposable database only
Run each and record the command, result, and environment (a dedicated local database or container, synthetic data of a stated size):
- `up` on an empty database, and on data shaped like production (volume stated), measuring each step's duration and lock;
- `down`, or proof of the forward fix, and `up` again;
- the backfill run twice, and interrupted then resumed;
- the previous application version against the schema after Expand, and the new version against the schema before Expand if the deploy order allows it;
- the reconciliation queries, with the constraints rejecting bad rows.

A test that was not run is reported as not run. Never run against a shared or real database to verify.

## Output and handover
Write the plan from the template under `### 3.1 DB` of `docs/plans/plan_<code>_be_db.md` (as "Migration") and copy the deploy order and rollback to its section 7; without a task, answer in the reply and say no file was written. The PR data (`Data / schema / migration`, order, rollback) comes from this plan.

Report: the change class, the phases and steps with locks, stop conditions, and rollback; the data volume and what is unknown; files written; checks run and not run with their environment; decisions for a person (downtime or lock window, backup confirmation, who runs it and when, the contract date, an irreversible step); and the runbook for whoever runs it outside local. A Tech Lead or DBA approves the plan, and a person runs it outside local.
