---
name: pr-create
description: Create a pull request / merge request from the framework template (GitHub `gh`, GitLab `glab`), always as Draft. Use when the user types "tạo pull request", "tạo pr", "tạo mr", "tạo merge request", or asks to open a PR/MR.
---

# Skill: create a PR/MR

Triggered by "tạo pull request" / "tạo pr" / "tạo mr" / "tạo merge request" (or create/open). Only **create** your own PR/MR; reviewing someone else's is the `pr-review` skill. Hard limits: [git-workflow.md](../../rules/git-workflow.md). How to report test evidence: [validation-evidence.md](../../rules/validation-evidence.md).

Template: [pull-request-template.md](templates/pull-request-template.md). If a required section (*) is missing, the reviewer returns the PR without reviewing the code, so fill every one before creating it. The template is in Vietnamese. Write the whole PR description in Vietnamese: the title summary and every section's content. Keep the template's headings and section numbers exactly as written, including the heading of section 9 ("Ghi nhận việc AI hỗ trợ", named in git-workflow.md). Do not translate or rename a heading, and write no English prose in the body; code, commands, file paths, and identifiers stay as they are.

## Procedure
1. Platform: `git remote get-url origin` (github → `gh`, gitlab → `glab`); ask if unclear. Check that the CLI is installed and logged in (`gh auth status` / `glab auth status`); if not, stop and report; do not install it or log in yourself.
2. Branch: `git branch --show-current` must be `<type>/<TASK-ID>-<description>` (or `fix/<slug>` for a ticketless bug). On `master`/`develop`/`release/*`, stop. The target is `develop`; a `fix` for a bug in an open `release/*` targets that `release/*`.
3. Scope: `git log <target>..HEAD --oneline` and `git diff <target>...HEAD --stat`. One PR for exactly one Task. If commits or files fall outside the Task, report it and propose a split. If rules/skills/workflow/CI/permission files are mixed into a feature PR, or `.env*`/secrets are present, **stop** and propose a separate PR. For a large PR, propose a split, or state why it cannot be split (generated code, bulk rename) in section 8 of the template.
4. Data: `TASK-ID`, AC, design, and the handoff package come from `docs/outputs/tasks/`, `docs/outputs/designs/`, and the handoff report. For a `quick-fix` (no task file): `TASK-ID` and title per its [Bug ID and naming](../quick-fix/SKILL.md); section 1 takes the bug report (where / actual / expected), reproduction, cause (`file:line`), and acceptance check from its handover; design is "Không" (sửa lỗi). Do not attach the user's screenshots unless they ask; they may hold personal or real data. If missing, ask the user; do not invent. For a section that does not apply, write "Không" with a short reason; do not delete the section.
5. Test evidence (section 5): command, result (passed / failed / skipped), environment, and the checks **not** run. Take them from the handoff or rerun them in read-only form. Do not write "đã test" without a command or a CI link. For an AI-created PR, reference the handoff; do not copy it.
6. Section 4 table: copy the handover's "Thay đổi và nghiệp vụ xử lý", then sync it with `git diff <target>...HEAD --name-status` (add missing files, drop absent ones, fix moved `Vị trí`). No handover: build it from the diff and task, with `Chưa rõ nguồn` where no rule applies; never invent a source.
7. Write the description from the template; title `<TASK-ID>: <summary>`; fill section 9 "Ghi nhận việc AI hỗ trợ". No secrets, personal data, or real data. **No** attribution line outside section 9. Write the description to a temp file outside the repo (for example `mktemp`).
8. If a required section still lacks data, stop and ask. Otherwise push the branch if it is not on the remote (no force), then create a **Draft**:
   - GitHub: `gh pr create --draft --base <target> --head <branch> --title "<TASK-ID>: <summary>" --body-file <file>`
   - GitLab: `glab mr create --draft --target-branch <target> --source-branch <branch> --title "<TASK-ID>: <summary>" --description "$(cat <file>)"`. Flags may differ by `glab` version: see `glab mr create --help`.
9. Report: URL, source → target branch, head hash, title, sections marked "Không" with their reasons, and checks not run. AI does not mark Ready, approve, or merge: the author rereads the diff and switches it to Ready; an authorized person merges after the checks pass.
