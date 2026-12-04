# Rules: git workflow

Hard limits for every git or PR action. Procedures live in skills, loaded when needed: `commit` (create a branch, commit), `pr-create` (open a PR/MR), `pr-review` (review someone else's PR/MR). Load the matching skill before you create a branch, commit, push, or open a PR, even if the prompt did not name it.

1. One Task maps to one branch or one independent change unit. Work on a dedicated branch; never commit directly to `master`, `develop`, or `release/*`.
2. `master`, `develop`, and open `release/*` branches are protected: they accept changes only through a PR with review and passing checks. AI does not merge into them, does not create release tags, does not approve a PR, and does not mark a PR Ready. A human does after approval and passing checks (or a time-limited waiver).
3. No force-push and no rewriting of shared branch history.
4. Do not use `--no-verify` or equivalent flags to bypass hooks or check gates.
5. Do not commit secrets, `.env*` files, or production data. Do not put secrets, personal data, or production data in a PR description, screenshots, or logs.
6. Do not add a `Co-Authored-By` line or any AI attribution line to a commit message or a PR description. AI help is recorded in the PR template section "Ghi nhận việc AI hỗ trợ".
7. Changes to rules, skills, workflows, and permission or CI configuration go in a separate Task and PR, not bundled into a feature Task.
