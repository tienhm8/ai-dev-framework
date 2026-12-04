#!/usr/bin/env bash
# Reproduces the DDL lock queue: a waiting ALTER blocks a later plain SELECT.
# Run ONLY against a disposable container/database. Usage: lab-lock-queue.sh <container> [database]
# Checked on PostgreSQL 15.20: the late SELECT took ~5 s (alone: ~3 ms) while the ALTER waited behind a read transaction.
set -eu
c=${1:?usage: $0 <container> [database]}
db=${2:-postgres}
psqlc() { docker exec -i "$c" psql -U postgres -d "$db" -X -q "$@"; }
psqlc -c "DROP TABLE IF EXISTS lock_lab; CREATE TABLE lock_lab AS SELECT g AS id FROM generate_series(1,1000) g;"
( printf 'BEGIN;\nSELECT count(*) FROM lock_lab;\nSELECT pg_sleep(8);\nCOMMIT;\n' | psqlc >/dev/null 2>&1 ) &
sleep 1
( printf "\\\\timing on\nSET lock_timeout='20s';\nALTER TABLE lock_lab ADD COLUMN q int;\n" | psqlc 2>&1 | sed -n 's/^Time: /B (ALTER waited): /p' ) &
sleep 2
printf '\\timing on\nSELECT 1 FROM lock_lab LIMIT 1;\n' | psqlc 2>&1 | sed -n 's/^Time: /C (SELECT started 2 s after the ALTER began waiting): /p'
wait
printf '\\timing on\nSELECT 1 FROM lock_lab LIMIT 1;\n' | psqlc 2>&1 | sed -n 's/^Time: /control (same SELECT, nothing waiting): /p'
psqlc -c "DROP TABLE lock_lab;"
