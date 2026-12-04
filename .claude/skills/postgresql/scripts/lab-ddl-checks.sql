-- DDL and lock checks for the postgresql skill. Run ONLY in a disposable database (it creates and alters tables).
-- Run: docker exec -i <container> psql -U postgres -d <fresh db> -X -q < lab-ddl-checks.sql
-- Checked on PostgreSQL 15.20 (postgres:15-alpine). Rerun on the project's version and compare.
\pset pager off
\pset tuples_only on
\echo '### 0. version, locale, extensions'
SELECT 'server_version=' || current_setting('server_version');
SELECT 'lc_collate=' || current_setting('lc_collate');
SELECT 'icu_collations=' || count(*) FROM pg_collation WHERE collprovider = 'i';
SELECT 'vi_icu=' || coalesce(string_agg(collname, ','), 'none') FROM pg_collation WHERE collprovider = 'i' AND collname ILIKE 'vi%';
SELECT 'extensions=' || coalesce(string_agg(name, ',' ORDER BY name), 'none') FROM pg_available_extensions WHERE name IN ('pg_trgm','unaccent','btree_gin','pg_stat_statements');

CREATE TABLE t (id bigserial PRIMARY KEY, a int NOT NULL, s varchar(50) NOT NULL, email text);
INSERT INTO t(a, s, email) SELECT g, 'x', 'e' || g FROM generate_series(1, 200000) g;
ANALYZE t;

\echo '### 1. table rewrite? (true = same file = no rewrite)'
SELECT pg_relation_filenode('t') AS f \gset
ALTER TABLE t ADD COLUMN c1 int;
SELECT 'ADD COLUMN nullable: no_rewrite=' || (pg_relation_filenode('t') = :f);
SELECT pg_relation_filenode('t') AS f \gset
ALTER TABLE t ADD COLUMN c2 int DEFAULT 7;
SELECT 'ADD COLUMN constant default: no_rewrite=' || (pg_relation_filenode('t') = :f);
SELECT pg_relation_filenode('t') AS f \gset
ALTER TABLE t ADD COLUMN c3 timestamptz DEFAULT now();
SELECT 'ADD COLUMN DEFAULT now(): no_rewrite=' || (pg_relation_filenode('t') = :f);
SELECT pg_relation_filenode('t') AS f \gset
ALTER TABLE t ADD COLUMN c4 timestamptz DEFAULT clock_timestamp();
SELECT 'ADD COLUMN DEFAULT clock_timestamp(): no_rewrite=' || (pg_relation_filenode('t') = :f);
SELECT pg_relation_filenode('t') AS f \gset
ALTER TABLE t ALTER COLUMN s TYPE varchar(100);
SELECT 'varchar(50)->varchar(100): no_rewrite=' || (pg_relation_filenode('t') = :f);
SELECT pg_relation_filenode('t') AS f \gset
ALTER TABLE t ALTER COLUMN a TYPE bigint;
SELECT 'int->bigint: no_rewrite=' || (pg_relation_filenode('t') = :f);

\echo '### 2. lock modes this session holds on t before commit'
BEGIN;
ALTER TABLE t ADD COLUMN z1 int;
SELECT 'ADD COLUMN: ' || string_agg(DISTINCT mode, ',') FROM pg_locks WHERE relation = 't'::regclass AND pid = pg_backend_pid();
ROLLBACK;
BEGIN;
CREATE INDEX t_a_idx ON t(a);
SELECT 'CREATE INDEX: ' || string_agg(DISTINCT mode, ',') FROM pg_locks WHERE relation = 't'::regclass AND pid = pg_backend_pid();
ROLLBACK;
BEGIN;
ALTER TABLE t ADD CONSTRAINT t_a_pos CHECK (a > 0) NOT VALID;
SELECT 'ADD CHECK NOT VALID: ' || string_agg(DISTINCT mode, ',') FROM pg_locks WHERE relation = 't'::regclass AND pid = pg_backend_pid();
COMMIT;
BEGIN;
ALTER TABLE t VALIDATE CONSTRAINT t_a_pos;
SELECT 'VALIDATE CONSTRAINT: ' || string_agg(DISTINCT mode, ',') FROM pg_locks WHERE relation = 't'::regclass AND pid = pg_backend_pid();
ROLLBACK;

\echo '### 3. does SET NOT NULL scan the table? (DEBUG1 prints: verifying table)'
\echo '--- plain SET NOT NULL:'
SET client_min_messages = debug1;
ALTER TABLE t ALTER COLUMN email SET NOT NULL;
SET client_min_messages = notice;
ALTER TABLE t ALTER COLUMN email DROP NOT NULL;
ALTER TABLE t ADD CONSTRAINT email_nn CHECK (email IS NOT NULL) NOT VALID;
ALTER TABLE t VALIDATE CONSTRAINT email_nn;
\echo '--- SET NOT NULL after a validated CHECK (col IS NOT NULL):'
SET client_min_messages = debug1;
ALTER TABLE t ALTER COLUMN email SET NOT NULL;
SET client_min_messages = notice;

\echo '### 4. concurrent index'
\echo '--- CREATE INDEX CONCURRENTLY inside a transaction:'
BEGIN;
CREATE INDEX CONCURRENTLY t_a_idx2 ON t(a);
ROLLBACK;
CREATE UNIQUE INDEX CONCURRENTLY t_email_uq ON t(email);
ALTER TABLE t ADD CONSTRAINT t_email_uq UNIQUE USING INDEX t_email_uq;
SELECT 'unique constraint built from an existing index: ' || exists(SELECT 1 FROM pg_constraint WHERE conname = 't_email_uq' AND contype = 'u');
\echo '--- unique build over duplicate data (column s is all x):'
CREATE UNIQUE INDEX CONCURRENTLY t_s_uq ON t(s);
SELECT 'left behind: ' || indexrelid::regclass || ' valid=' || indisvalid FROM pg_index WHERE indexrelid = 't_s_uq'::regclass;
DROP INDEX CONCURRENTLY t_s_uq;

\echo '### 5. unique and NULL (PostgreSQL 15)'
CREATE TABLE u1 (v text UNIQUE);
INSERT INTO u1 VALUES (NULL), (NULL);
SELECT 'plain UNIQUE, two NULLs inserted: rows=' || count(*) FROM u1;
CREATE TABLE u2 (v text UNIQUE NULLS NOT DISTINCT);
INSERT INTO u2 VALUES (NULL);
INSERT INTO u2 VALUES (NULL);

\echo '### 6. partial unique index: one active version per type'
CREATE TABLE pol (id serial PRIMARY KEY, loai text NOT NULL, trang_thai text NOT NULL CHECK (trang_thai IN ('nhap','active','inactive')));
CREATE UNIQUE INDEX pol_one_active ON pol(loai) WHERE trang_thai = 'active';
INSERT INTO pol(loai, trang_thai) VALUES ('hp', 'active');
INSERT INTO pol(loai, trang_thai) VALUES ('hp', 'active');
INSERT INTO pol(loai, trang_thai) VALUES ('hp', 'nhap');
SELECT 'rows after the three inserts: ' || count(*) FROM pol;

\echo '### 7. foreign key column index'
CREATE TABLE par (id int PRIMARY KEY);
CREATE TABLE chi (id serial PRIMARY KEY, par_id int REFERENCES par(id));
SELECT 'indexes on the referencing table: ' || string_agg(indexname, ',') FROM pg_indexes WHERE tablename = 'chi';

\echo '### 8. EXPLAIN ANALYZE executes the statement'
SELECT count(*) AS cnt0 FROM t \gset
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF) DELETE FROM t WHERE id <= 10;
SELECT 'rows before=' || :cnt0 || ' after=' || count(*) FROM t;

\echo '### 9. ILIKE with a leading wildcard'
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE TABLE sv (id serial PRIMARY KEY, ten text);
INSERT INTO sv(ten) SELECT 'Nguyen Van ' || md5(g::text) FROM generate_series(1, 100000) g;
CREATE INDEX sv_ten_btree ON sv(ten);
ANALYZE sv;
\echo '--- with a btree index only:'
EXPLAIN (COSTS OFF) SELECT * FROM sv WHERE ten ILIKE '%abc%';
CREATE INDEX sv_ten_trgm ON sv USING gin (ten gin_trgm_ops);
\echo '--- with a pg_trgm GIN index:'
EXPLAIN (COSTS OFF) SELECT * FROM sv WHERE ten ILIKE '%abc%';

\echo '### 10. sorting Vietnamese text'
\echo '--- default collation:'
SELECT string_agg(s, ' ' ORDER BY s) FROM (VALUES ('Đà'),('Dz'),('Ca'),('Ba'),('Ân'),('An'),('Zu')) v(s);
\echo '--- und-x-icu (if present):'
SELECT string_agg(s, ' ' ORDER BY s COLLATE "und-x-icu") FROM (VALUES ('Đà'),('Dz'),('Ca'),('Ba'),('Ân'),('An'),('Zu')) v(s);
