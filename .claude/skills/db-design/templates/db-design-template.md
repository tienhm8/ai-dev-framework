# Database design: <screen code> <screen name>

Place this under `### 3.1 DB` of `docs/plans/plan_<code>_be_db.md` (see skill `plan`).

| Field | Value |
|---|---|
| Source | `scr_<code>_*_raw.md` (`Dòng N`), `TASK-<code>-NN`, ref `DS-xx` |
| Database / version | PostgreSQL / MongoDB / Redis, from `tech.md` or the user |
| Read | Models, migrations, other screens' plans and tasks, context |
| Not read | Repo not declared, `tech.md` empty, broken image, or "Không" |
| Status | Draft |

## 1. Current state
Write "Có" only for a path you have read. An existing table that must change goes to `db-migration`; do not alter it in place in this design.

| Table | Exists? | Evidence (path) | Decision |
|---|---|---|---|
| | Có / Không / `Chưa kiểm chứng` | | Create / Reuse / Change (→ `db-migration`) |

## 2. Tables and columns
### `<table name>`: <purpose, traced to `Dòng N`>
| Column | Type | Null | Default | Constraint | Source (`Dòng N` / Qn) | Sensitive |
|---|---|---|---|---|---|---|
| id | | Không | | PK | | |

- Keys, relations, and `ON DELETE`:
- Delete policy (hard delete / inactive state / versioned) and reason:
- Data scope column (owner, unit, tenant) or "Không":
- Seed data or "Không":

## 3. Queries and indexes
| Index | Columns (in order) | Query served (filter / sort / join / unique) | Write cost | Duplicates an existing index? |
|---|---|---|---|---|
| | | | | |

## 4. Volume and retention
| Table | Rows today | Growth | Retention / history | Basis |
|---|---|---|---|---|
| | `Not estimated` + reason | | | |

## 5. Design checks
| Check | How | Result |
|---|---|---|
| Main queries use the intended index | Explain on a disposable database, synthetic data of <size> | Đạt / Lỗi / Chưa chạy (reason) |
| Constraints block bad data through every write path | | |

## 6. Rejected options
| Option | Reason rejected / trade-off |
|---|---|
| | |

## 7. Decisions and open questions
| # | Issue | Proposal (pending confirmation) | Source (`file · Dòng N`) | Decided by |
|---|---|---|---|---|
| D1 | | | | Tech Lead / DBA |

Self-check before handover: every column traces to the SRS or a question; every index has a query; existing tables that must change went to `db-migration`; sensitive columns are marked; no real data or secrets.
