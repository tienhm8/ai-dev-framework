-- Query, index, collation, pagination, and bloat checks for the postgresql skill. Run ONLY in a disposable, fresh database.
-- Run: docker exec -i <container> psql -U postgres -d <fresh db> -X -q -v ON_ERROR_STOP=1 < lab-query-checks.sql
-- Checked on PostgreSQL 15.20 (postgres:15-alpine; libc collation is not real on Alpine, so default-collation results are not representative of Debian images).
\pset pager off
\pset tuples_only on
\echo '### A. database collation and Vietnamese sort'
SELECT 'datcollate=' || datcollate || ' datctype=' || datctype || ' provider=' || datlocprovider::text FROM pg_database WHERE datname = current_database();
\echo '--- default:'
SELECT string_agg(s, ' ' ORDER BY s) FROM (VALUES ('Đà'),('Dz'),('Ca'),('Ba'),('Ân'),('Ăn'),('An'),('Ea'),('Zu')) v(s);
\echo '--- und-x-icu:'
SELECT string_agg(s, ' ' ORDER BY s COLLATE "und-x-icu") FROM (VALUES ('Đà'),('Dz'),('Ca'),('Ba'),('Ân'),('Ăn'),('An'),('Ea'),('Zu')) v(s);
\echo '--- vi-x-icu:'
SELECT string_agg(s, ' ' ORDER BY s COLLATE "vi-x-icu") FROM (VALUES ('Đà'),('Dz'),('Ca'),('Ba'),('Ân'),('Ăn'),('An'),('Ea'),('Zu')) v(s);
\echo '--- accent-insensitive search needs unaccent:'
CREATE EXTENSION IF NOT EXISTS unaccent;
SELECT 'unaccent(Đặng Thị Ánh)=' || unaccent('Đặng Thị Ánh');
SELECT 'upper(đặng)=' || upper('đặng') || ' lower(ĐẶNG)=' || lower('ĐẶNG');

\echo '### B. composite index order for filter + sort + LIMIT'
CREATE TABLE ord (id bigserial PRIMARY KEY, don_vi int NOT NULL, trang_thai text NOT NULL, created timestamptz NOT NULL);
INSERT INTO ord(don_vi, trang_thai, created)
SELECT (g % 50) + 1, (ARRAY['nhap','cho_duyet','da_duyet','tu_choi'])[(g % 4) + 1], now() - (g || ' seconds')::interval
FROM generate_series(1, 300000) g;
CREATE INDEX ord_created ON ord(created DESC);
ANALYZE ord;
\echo '--- only an index on created:'
EXPLAIN (COSTS OFF) SELECT * FROM ord WHERE don_vi = 7 AND trang_thai = 'cho_duyet' ORDER BY created DESC LIMIT 20;
CREATE INDEX ord_scope_sort ON ord(don_vi, trang_thai, created DESC);
ANALYZE ord;
\echo '--- plus (don_vi, trang_thai, created DESC):'
EXPLAIN (COSTS OFF) SELECT * FROM ord WHERE don_vi = 7 AND trang_thai = 'cho_duyet' ORDER BY created DESC LIMIT 20;
\echo '--- sort column first, wrong order for this query (drop the good one, add (created, don_vi)):'
DROP INDEX ord_scope_sort; DROP INDEX ord_created;
CREATE INDEX ord_wrong ON ord(created DESC, don_vi, trang_thai);
ANALYZE ord;
EXPLAIN (COSTS OFF) SELECT * FROM ord WHERE don_vi = 7 AND trang_thai = 'cho_duyet' ORDER BY created DESC LIMIT 20;
DROP INDEX ord_wrong;

\echo '### C. deep OFFSET reads and discards the skipped rows'
CREATE INDEX ord_id_idx2 ON ord(created DESC, id DESC);
ANALYZE ord;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF) SELECT * FROM ord ORDER BY created DESC, id DESC OFFSET 100000 LIMIT 20;
\echo '--- keyset (row comparison) on the same index:'
SELECT created AS c0, id AS i0 FROM ord ORDER BY created DESC, id DESC OFFSET 100000 LIMIT 1 \gset
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF) SELECT * FROM ord WHERE (created, id) < (:'c0', :i0) ORDER BY created DESC, id DESC LIMIT 20;

\echo '### D. table bloat: one full-table UPDATE vs batches with VACUUM between'
CREATE TABLE b1 (id int PRIMARY KEY, v int NOT NULL DEFAULT 0) WITH (autovacuum_enabled = false);
INSERT INTO b1 SELECT g, 0 FROM generate_series(1, 300000) g;
CREATE TABLE b2 (id int PRIMARY KEY, v int NOT NULL DEFAULT 0) WITH (autovacuum_enabled = false);
INSERT INTO b2 SELECT g, 0 FROM generate_series(1, 300000) g;
SELECT 'b1 start=' || pg_size_pretty(pg_table_size('b1')) || ' (' || pg_table_size('b1') || ')';
UPDATE b1 SET v = 1;
SELECT 'b1 after one UPDATE of all rows=' || pg_size_pretty(pg_table_size('b1')) || ' (' || pg_table_size('b1') || ')';
SELECT x FROM (
  SELECT g AS k, format('UPDATE b2 SET v = 1 WHERE id BETWEEN %s AND %s', g, g + 29999) AS x FROM generate_series(1, 300000, 30000) g
  UNION ALL
  SELECT g + 1, 'VACUUM b2' FROM generate_series(1, 300000, 30000) g
) q ORDER BY k, x DESC \gexec
SELECT 'b2 after 10 batches, VACUUM after each=' || pg_size_pretty(pg_table_size('b2')) || ' (' || pg_table_size('b2') || ')';
SELECT 'rows with v=1: b1=' || (SELECT count(*) FROM b1 WHERE v = 1) || ' b2=' || (SELECT count(*) FROM b2 WHERE v = 1);

-- Section E: index order when the filter matches rows (not empty)
SELECT 'matching rows for don_vi=7 AND trang_thai=nhap: ' || count(*) FROM ord WHERE don_vi = 7 AND trang_thai = 'nhap';
DROP INDEX IF EXISTS ord_scope_sort;
CREATE INDEX ord_created ON ord(created DESC);
ANALYZE ord;
\echo '--- A) index (created DESC) only:'
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF) SELECT * FROM ord WHERE don_vi = 7 AND trang_thai = 'nhap' ORDER BY created DESC LIMIT 20;
DROP INDEX ord_created;
CREATE INDEX ord_wrong ON ord(created DESC, don_vi, trang_thai);
ANALYZE ord;
\echo '--- B) index (created DESC, don_vi, trang_thai):'
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF) SELECT * FROM ord WHERE don_vi = 7 AND trang_thai = 'nhap' ORDER BY created DESC LIMIT 20;
DROP INDEX ord_wrong;
CREATE INDEX ord_scope_sort ON ord(don_vi, trang_thai, created DESC);
ANALYZE ord;
\echo '--- C) index (don_vi, trang_thai, created DESC):'
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF) SELECT * FROM ord WHERE don_vi = 7 AND trang_thai = 'nhap' ORDER BY created DESC LIMIT 20;
