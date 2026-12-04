# Gitflow: release, hotfix, merge, tag

Open this only when the user asks about a release, a hotfix, a tag, or merging a long-lived branch. These are human-run steps: AI does not merge into `master`, `develop`, or `release/*` and does not create release tags.

- `release/<X.Y.0>`: branches from `develop` at sprint close, is deployed to Staging, accepts only bug fixes, and closes by merging into `master` (tagged `vX.Y.0`) and back into `develop`.
- `hotfix/<X.Y.Z>`: branches from `master` to fix a critical Production bug, merges into `master` (tagged `vX.Y.Z`) and into `develop` (or the open `release/*`).
- Merge these branches with `--no-ff`.
- Tags use `vMAJOR.MINOR.PATCH`: a release bumps MINOR, a hotfix bumps PATCH, a breaking change bumps MAJOR.
- A human merges and tags after approval and passing checks (or a time-limited waiver).
