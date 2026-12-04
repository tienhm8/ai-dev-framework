# Migration plan: <screen code / task> <change summary>

Place under `### 3.1 DB` of `docs/plans/plan_<code>_be_db.md` (as "Migration"), then copy the deploy order and rollback to section 7 of the plan.

| Field | Value |
|---|---|
| Task / design | `TASK-<code>-NN`, `db-design` design |
| Database / version | PostgreSQL <version> / MongoDB / ... |
| Change type | Add / Constraint / Rename - retype / Drop / Backfill |
| Tables and volume | `<table>`: <rows> or `Not estimated` + reason |
| Deploy model | Can the old and new app versions run at once? Có / Không; window; who runs it |
| Backup and restore | theo người dùng: <exists / not yet>, restore path |
| Status | Draft |

## 1. Steps
Each step is its own migration or script. The Contract step ships in a later release.

| # | Phase | Statement / work | Lock and duration | Stop condition | Rollback | Old app compatible |
|---|---|---|---|---|---|---|
| 1 | Expand | | `Not estimated` or measured | | Has `down` / forward-only (reason + replacement) | Có / Không |
| 2 | Release code that tolerates both shapes | | | | | |
| 3 | Backfill | Batches by primary key, repeatable, resumable | | Batch > N s, any error, replication lag > N | | |
| 4 | Shift | | | | | |
| 5 | Contract (later release, after <wait>) | | | | Restore from backup | |

## 2. Backfill
| Item | Value |
|---|---|
| Rows not yet done are selected by | |
| Batch size, pause between batches | |
| Rerun / resume after interruption | |
| Progress log (identifiers and counts only) | |
| Reconciliation query before and after | |

## 3. Checks
Only on a disposable local database with synthetic data; record the data size.

| Check | Command | Environment | Result |
|---|---|---|---|
| `up` on an empty database | | | Đạt / Lỗi / Chưa chạy (reason) |
| `up` on production-sized data (measure lock and duration per step) | | | |
| `down` or the forward fix, then `up` again | | | |
| Backfill run twice, and interrupted then resumed | | | |
| Old app version on the schema after Expand | | | |
| Reconciliation; constraints reject bad data | | | |
| Model matches the schema after migration | | | |

## 4. Risks, decisions, and runbook
| # | Issue | Proposal (pending confirmation) | Decided by |
|---|---|---|---|
| M1 | Lock / downtime window, backup confirmation, Contract date, irreversible step | | Tech Lead / DBA |

Runbook for whoever runs it outside local (order, statements, stop conditions, how to roll back, contact):
-

Self-check before handover: every step has a lock, a stop condition, and a rollback; irreversible steps name their replacement; the backfill is repeatable; no step has run on a shared environment; model and migration are in the same PR; no real data or secrets.
