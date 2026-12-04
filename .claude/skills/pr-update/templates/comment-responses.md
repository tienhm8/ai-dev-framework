# Review comment responses: PR/MR <number> `<TASK-ID>: <summary>`

| Field | Value |
|---|---|
| PR/MR | <URL> |
| Head commit when read | `<short hash>` |
| Head commit after the fixes | `<short hash>` or "Chưa commit" |
| Comments read | <count>, inline and general; resolved threads: <known / unknown> |
| Status | Draft (nothing posted) |

## 1. Comments
Class: `defect` / `question` / `suggestion` / `nit` / `out of scope` / `already addressed` / `disagree`.

| # | Link or id | Author | `file:line` | Comment (short) | Class | Action | Commit | Check run |
|---|---|---|---|---|---|---|---|---|
| C1 | | | | | | | | |

## 2. Drafted replies
Written in Vietnamese. Facts about the code, not about the person. Posted only when the user asks.

### C1
Reply:

## 3. Needs a person
| # | Issue | Why not decided here | Decided by |
|---|---|---|---|
| P1 | | Design change / split / out of scope / disagreement | Author / Tech Lead |

## 4. Description changes
Old body saved at: <temp path>. Sections changed: <list>. Evidence in section 5 is for head `<short hash>`: Có / Chưa.

Self-check before handover: every comment has a class and an action; every fix has a check; no reply claims something that was not run; nothing was posted, resolved, or dismissed; the description evidence names the current head.
