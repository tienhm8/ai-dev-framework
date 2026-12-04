---
name: postgresql
description: "PostgreSQL engine guidance for design, queries, and tuning: types, constraints, index column order, text and Vietnamese collation, pagination, reading query plans safely, DDL lock behavior, and batch writes, each tied to a check you can rerun on a disposable database. Load together with db-design or db-migration, or when tuning a query on PostgreSQL."
---

# Skill: postgresql

An engine reference, not a workflow. The workflows are [`db-design`](../db-design/SKILL.md) (a new schema) and [`db-migration`](../db-migration/SKILL.md) (a change on existing data); this skill answers "how does PostgreSQL behave here". Hard limits: [git-workflow.md](../../rules/git-workflow.md); how to report checks: [validation-evidence.md](../../rules/validation-evidence.md).

## Before you rely on it
1. **Version and image.** From `tech.md` or the project's image. The results below were measured on **PostgreSQL 15.20 (`postgres:15-alpine`)**. On another version or image, rerun the scripts in [scripts/](scripts/) on a disposable database and report any difference; do not assume.
2. **Disposable data only.** Never connect to a shared, staging, or production database to check anything, and never run a write statement on data you do not own. `EXPLAIN ANALYZE` **executes** the statement (a `DELETE` removed 10 of 200,000 rows in the lab); for a write, wrap it in `BEGIN; … ROLLBACK;` on a disposable database.
3. **The repo uses Sequelize.** A service never holds raw SQL; indexes and constraints are declared in the model and created by a migration. Follow [PostgreSQL with Sequelize](../be/references/postgres-sequelize.md), including the warning that starting the app can run `sync.alter` against the database in `.env`.

## Types and constraints
- Money is `numeric(p,s)`; an instant is `timestamptz`; a date with no time is `date`. Decide the length of an identifier column once: `int → bigint` **rewrites the table** (checked), while `varchar(50) → varchar(100)` does not (checked). Use `bigint` for a key that may outgrow `int`.
- A plain `UNIQUE` allows many `NULL`s (two `NULL`s inserted, checked). PostgreSQL 15 has `UNIQUE NULLS NOT DISTINCT`, which rejects the second one (checked); it does not exist before 15.
- "One active row per key" (one active policy version per type) is a **partial unique index**: `CREATE UNIQUE INDEX … (loai) WHERE trang_thai = 'active'`. The second `active` row was rejected and a `nhap` row accepted (checked).
- A foreign key does **not** index the referencing column (the child table had only its primary key, checked). Add an index when that column is joined, filtered, or deleted through.
- Prefer a `CHECK` or lookup table over a native enum for a status (an enum value cannot be removed; documented behavior, not run here).

## Indexes
- **Column order.** Equality columns first, then the sort column. Measured on 300,000 rows, `WHERE don_vi = 7 AND trang_thai = 'nhap' ORDER BY created DESC LIMIT 20` (about 1 row in 100 matches): index `(created DESC)` read 23 buffers and removed 1,936 rows by filter; `(created DESC, don_vi, trang_thai)` 27 buffers; `(don_vi, trang_thai, created DESC)` 18 buffers. When **no row matched**, the same three read 3,028, 1,480, and **3** buffers. The difference is small when matches are dense and large when they are rare, so test with the selectivity the screen really has.
- A **range** on the leading column ends the ordered scan: `don_vi >= 45` produced a bitmap scan plus a top-N sort over 9,000 rows (checked). Do not expect the same index to serve both an equality and a range form.
- **`ILIKE '%text%'`** cannot use a btree (sequential scan, checked). A `pg_trgm` GIN index gave a bitmap index scan (checked). `CREATE EXTENSION` needs privilege and is a decision for the owner of the database.
- Every index slows writes and takes space; each one needs a named query (see `db-design`). Build and drop on a populated table with `CONCURRENTLY` ([DDL locks](references/ddl-locks.md)).

## Text and Vietnamese
- `ORDER BY` on Vietnamese text follows the collation. On `postgres:15-alpine` (checked): the default sorted by code point (`An Ba Ca Dz Ea Zu Ân Ăn Đà`, accents after `Z`); `und-x-icu` put `Đ` with `D` (`An Ăn Ân Ba Ca Đà Dz …`); `vi-x-icu` gave the Vietnamese order (`… Ca Dz Đà Ea Zu`). The default result was a plain code-point sort, which is what a musl-based (Alpine) image would give; The libc cause was not verified, so check the project's real image (Debian images sort differently) before relying on the default, and choose the collation per column or query. Changing a column's collation rebuilds its indexes: plan it with `db-migration`.
- Accent-insensitive search uses the `unaccent` extension (`unaccent('Đặng Thị Ánh')` returned `Dang Thi Anh`, checked). Indexing `unaccent(col)` needs an immutable wrapper function; not checked here.
- `lower('ĐẶNG')` returned `đặng` and `upper('đặng')` returned `ĐẶNG` (checked).

## Pagination
`OFFSET 100000 LIMIT 20` read **100,020** index rows; keyset (`WHERE (created, id) < (:c, :id) ORDER BY created DESC, id DESC LIMIT 20`) on the same index read **20** (checked). Keyset needs a unique tie-breaker, a matching index, and gives up "jump to page N". Keep `OFFSET` when the SRS needs page numbers and the table is small; say which you chose and why. The cost of a total `count(*)` was not measured.

## Reading a plan
- `EXPLAIN` does not run the statement; `EXPLAIN (ANALYZE, BUFFERS)` does. Compare `Buffers` and `Rows Removed by Filter`, not only the time, which depends on the cache.
- Run `ANALYZE` after a bulk load, and state the data size: the planner rightly picks a sequential scan on a small table, so a plan on 100 rows proves nothing about 10 million.
- A plan from synthetic data shows the shape, not production timings. Record the version, the data size, and the statement you ran.

## DDL locks and batch writes
- Lock levels, what rewrites a table, the lock queue, and safe forms for `NOT NULL`, constraints, and indexes: [DDL locks](references/ddl-locks.md).
- A single `UPDATE` of all 300,000 rows grew the table from 10 MB to **21 MB**; ten batches with a `VACUUM` between them stayed at **11 MB** (checked with autovacuum disabled to make the effect repeatable; with autovacuum on, the outcome depends on timing, so do not promise a size). Batch big updates by key range, one short transaction each, and set `statement_timeout` for the session.

## Run the checks yourself
Use a throwaway container with no published port and a random name, and remove it afterwards (the e2e setup in `postgres-sequelize.md` does the same on loopback):
```
docker run -d --rm --name <random-name> -e POSTGRES_PASSWORD=<temp> postgres:<version>
docker exec <random-name> psql -U postgres -c "CREATE DATABASE lab"
docker exec -i <random-name> psql -U postgres -d lab -X -q < .claude/skills/postgresql/scripts/lab-ddl-checks.sql
.claude/skills/postgresql/scripts/lab-lock-queue.sh <random-name> lab   # three sessions, about 15 s
docker stop <random-name>
```
Use a fresh database for each script (`lab-query-checks.sql` creates tables the DDL script also names). `lab-ddl-checks.sql` prints a few expected errors on purpose (a concurrent index inside a transaction, a unique build over duplicates, duplicate keys): do not run it with `ON_ERROR_STOP`. The scripts create and alter tables: never point them at a database you care about.

## Handover
Report the version and image used, what you measured and what you only read from documentation, the statement and data size behind each plan, and anything that needs the database owner (an extension, a collation, a lock window). An authorized person (Tech Lead or DBA) approves schema and index changes.
