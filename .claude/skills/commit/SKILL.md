---
name: commit
description: Create a branch and a git commit under the framework rules (Gitflow, Angular convention, report for the reviewer). Use when the user types "commit", "tạo commit", "tạo branch", "tạo nhánh", or asks to commit changes.
---

# Skill: branch and commit

Triggered by a prompt `commit`, `tạo commit`, `tạo branch` / `tạo nhánh` (or a request to commit). Apply every hard limit in [git-workflow.md](../../rules/git-workflow.md) and [validation-evidence.md](../../rules/validation-evidence.md).

## Create a branch
- One Task = one branch. Name it `<type>/<TASK-ID>-<short-description>`, type ∈ `feature`, `fix`, `refactor`, `docs`, `chore`. Example: `fix/PRJ-12-login-timeout`. A bug fixed through `quick-fix` uses its canonical ticket ID as the `TASK-ID` (`fix/BUG-123-<description>`, or `fix/<CODE>-BUG-123-<description>` when the project declares several bug lists in `bug_sources`); a bug reported only by description (no ticket) is `fix/<short-description>` with no ID, and none is invented. For any other Task, if the `TASK-ID` is missing, ask the user; do not guess.
- Branch from `develop` (`git switch -c <branch> develop`). Exception: a `fix` for a bug in an open `release/*` branches from that `release/*`. If there is no local `develop`, ask; do not pick another branch.
- If there are uncommitted changes, say that they will move to the new branch before switching.
- Release, hotfix, `--no-ff` merge, tag: open [references/gitflow.md](references/gitflow.md) only when the user asks. AI does not merge or tag.

## Commit
1. Run `git status`, `git diff`, `git branch --show-current`, `git log -5 --oneline` to see the scope and the style.
2. Check the branch: it must be `<type>/<TASK-ID>-<description>` (or `fix/<description>` for a `quick-fix` bug with no ticket). On `master`/`develop`/`release/*`, **stop** and propose a correctly named branch; do not commit directly.
3. Find the `TASK-ID` (from the branch name or `docs/outputs/tasks/`; for a `quick-fix` it is the ticket ID, or `Không có (mô tả lỗi)` when the bug came as a description only; otherwise ask the user if missing).
4. Stage only files in the Task's scope (`git add <file>`, not `git add -A`). Refuse `.env*`, secrets, production data, and out-of-scope files. Changes to rules/skills/workflow/CI are a separate Task and PR.
5. Run the project's checks (lint/test/build) in read-only form; record the command and the result. No `--no-verify`.
6. Write the message in **Vietnamese** (the subject and the body; the `type`, `scope`, and `TASK-ID` stay as written):
   ```
   type(scope?): tiêu đề

   TASK-ID: PRJ-12
   <nội dung: vì sao và đã thay đổi gì, ngắn gọn>
   ```
   `type` ∈ build, ci, chore, docs, feat, fix, perf, refactor, revert, style, test. Tiêu đề viết ở thể mệnh lệnh, ≤72 ký tự, không có dấu chấm cuối. Không dịch `type`, tên file, lệnh, hoặc định danh kỹ thuật.
7. Commit. No `Co-Authored-By` or AI attribution line. No force-push, no amending or rewriting shared history, no merge, no tag.

## Report after committing (required)
- Branch, short hash.
- The **full** message (subject + body) of each commit.
- Files in each commit (`git show --stat --format=full`).
- Checks run / not run.
