# DDL locks on PostgreSQL

Open when planning a schema change on a table that holds data. Measured on **PostgreSQL 15.20** with 200,000 rows by [lab-ddl-checks.sql](../scripts/lab-ddl-checks.sql) on a disposable database. "Checked" means the script printed it; "documented" means taken from the PostgreSQL documentation and not run here. Rerun on the project's version.

## Does it rewrite the table?
| Statement | Result | Basis |
|---|---|---|
| `ADD COLUMN` nullable | No rewrite | Checked |
| `ADD COLUMN … DEFAULT 7` (constant) | No rewrite | Checked |
| `ADD COLUMN … DEFAULT now()` | No rewrite (`now()` is stable: one value is stored) | Checked |
| `ADD COLUMN … DEFAULT clock_timestamp()` | **Rewrites** (volatile: one value per row) | Checked |
| `varchar(50) → varchar(100)` | No rewrite | Checked |
| `int → bigint` | **Rewrites** the table and its indexes | Checked |

## Locks held until the transaction ends (this session, on the table)
| Statement | Lock | Basis |
|---|---|---|
| `ADD COLUMN` | `AccessExclusiveLock` (brief when there is no rewrite) | Checked |
| `CREATE INDEX` | `ShareLock`: blocks writes for the whole build | Checked |
| `ADD CONSTRAINT … CHECK … NOT VALID` | `AccessExclusiveLock` (checked); brief because `NOT VALID` skips the scan (documented) | Checked / documented |
| `VALIDATE CONSTRAINT` | `ShareUpdateExclusiveLock`: scans, but reads and writes continue | Checked |
| `ADD FOREIGN KEY … NOT VALID`, then `VALIDATE` | Lock levels not run here; the documentation lists a weaker lock for `VALIDATE` | Documented |

## The lock queue
A DDL statement that must wait for a lock **blocks every query that arrives after it**, even a plain `SELECT`. Reproduced with three sessions on a disposable database ([lab-lock-queue.sh](../scripts/lab-lock-queue.sh)): session A held a read transaction for 8 s; session B ran `ALTER TABLE … ADD COLUMN` and waited behind A; session C started a `SELECT 1 FROM t LIMIT 1` 2 s later and took **5.05 s** (the same query alone: 2.7 ms). So: set `lock_timeout` (for example 2–5 s) on a migration session and retry, and do not run DDL while a long transaction is open. This is the main reason a "brief lock" still causes an outage.

## Safe forms
| Goal | Form | Basis |
|---|---|---|
| `NOT NULL` on a populated column | `ADD CONSTRAINT c CHECK (col IS NOT NULL) NOT VALID`, then `VALIDATE CONSTRAINT c`, then `SET NOT NULL`, then drop `c`. A plain `SET NOT NULL` printed `verifying table` (a scan); after a validated check it printed that existing constraints were sufficient (no scan) | Checked (PostgreSQL 12 or later) |
| Index on a populated table | `CREATE INDEX CONCURRENTLY`. It errors inside a transaction block (`cannot run inside a transaction block`), so the migration runner must not wrap it | Checked |
| New `UNIQUE` | `CREATE UNIQUE INDEX CONCURRENTLY`, then `ADD CONSTRAINT … UNIQUE USING INDEX` (the constraint was created from the index) | Checked |
| A concurrent unique build over duplicate data | Fails (`Key (s)=(x) is duplicated`) **and leaves an invalid index** (`indisvalid = false`): drop it with `DROP INDEX CONCURRENTLY`, fix the data, retry. Check for duplicates first | Checked |
| Check or foreign key on existing rows | Add `NOT VALID`, then `VALIDATE`; find violating rows before validating | Checked for `CHECK` |
| Column type change | New column, backfill in batches, switch, drop later | Documented pattern; the rewrite is checked above |

## Session settings for a migration
`SET lock_timeout = '3s'` so a statement gives up instead of queueing everyone behind it; `SET statement_timeout` for each backfill batch; retry a failed DDL later rather than raising the timeout. These settings were used in the lock-queue check; the exact values are a decision for the DBA.
