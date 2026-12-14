---
name: pr-review
description: Review someone else's pull request / merge request with the framework checklist and report (GitHub `gh`, GitLab `glab`). Use when the user types "review pull request", "review pr", "review merge request", or "review mr".
---

# Skill: review a PR/MR

Triggered by `review:` / `review pull request` / `review pr` / `review merge request` / `review mr`. Only **review**; creating a PR/MR is the `pr-create` skill. Hard limits: [git-workflow.md](../../rules/git-workflow.md). How to report evidence: [validation-evidence.md](../../rules/validation-evidence.md).

Templates (in `templates/`), fill in the content in Vietnamese and keep the English headings as written:
- [code-review-checklist.md](templates/code-review-checklist.md): one-page checklist.
- [review-report.md](templates/review-report.md): review report.

Description the author must fill in: [pull-request-template.md](../pr-create/templates/pull-request-template.md).

## Procedure
1. Platform: from the URL in the prompt or `git remote get-url origin` (github → `gh`, gitlab → `glab`); ask if unclear. Fetch the PR/MR:
   - GitHub: `gh pr view <n> --json title,body,baseRefName,headRefName,headRefOid,isDraft,files`, `gh pr diff <n>`, `gh pr checks <n>`.
   - GitLab: `glab mr view <n>` (title and description) and `glab mr view <n> --comments`, `glab mr diff <n> --color=never`, and `glab ci status --branch <source-branch>` for the pipeline. `glab` 1.36.0 has no JSON output flag for `glab mr view` (checked with `--help`), so do not use `--output`. For the head commit, draft state, and branch names as data, use `glab api projects/:fullpath/merge_requests/<n>` (GitLab REST; fields such as `sha`, `source_branch`, `target_branch`, `draft`; not run here, so confirm the field names in the response). Flags differ by `glab` version: check `--help` for yours.
   - Without a PR/MR number, compare the current branch with `develop`.
2. **Entry gate**: if anything is missing, **return the PR/MR without reviewing the code** and list what is missing.
   - The "Entry check" section of the `code-review` skill (loaded together) is the only source for what the description must contain; check it against the template's required sections (*).
   - PR/MR only: the title has the form `<TASK-ID>: <summary>` (or `fix: <summary>` for a `quick-fix` bug with no ticket); it is no longer Draft.
3. Compare with the SRS/AC/task (`docs/inputs`, `docs/outputs/raws`, `docs/outputs/tasks`): is the change in scope, and does anything fall outside it? A bug fix with no task file (skill `quick-fix`) is compared with its bug report (ticket, or the where / actual / expected description) and the cause/acceptance check in section 1; if the diff breaks the `quick-fix` gate (contract, schema/data, permission, shared component, more than a few files), ask for a task instead.
4. Go through the diff with the `code-review` procedure and its backend/frontend checklist, and record the results in `code-review-checklist.md`: correctness, design, reliability/performance, testing, security & data, API/DB compatibility, rollback. Each finding has a severity (Critical/High/Medium/Low/Info), a `file:line` location, a scenario, and a recommendation.
5. Check for forbidden content: rules/skills/workflow/CI mixed into a feature PR; secrets or real data; `--no-verify`; rewritten history; a `Co-Authored-By` or AI attribution line in a commit or the description.
6. Write the result per `review-report.md` (save it to `docs/outputs/reviews/PR-<n>-review.md` if the project has that folder; otherwise print it).
7. Recommendation: Approve / Request Changes / Comment / Blocked. AI does **not** formally approve, mark Ready, or merge; a human decides (G4). Post comments or a review on the PR/MR only when the user asks.
8. After the author fixes: report which finding each new commit addresses; do not ask for shared history to be rewritten.
