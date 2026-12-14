# {{PROJECT_NAME}}

Project `{{PROJECT_SLUG}}` uses the AI Dev Framework (Spec-Driven Development).

## Principles
- What each kind of work needs before code:
  - **New feature:** an SRS (`docs/inputs/*.xlsx`), a prototype (`docs/inputs/*.html`), or both, broken into a task in `docs/outputs/tasks/` with `task:break`. No code before that task.
  - **Bug fix:** a bug report, through `fix:` (skill `quick-fix`) with no task file: a BUG file or ticket, or just a description of the problem (screenshot, or what the screen does wrong) plus the expected result. A ticket ID, when there is one, stands in for the TASK-ID. If the fix is not small (one repo, a few files, no API/schema/data/permission change), or the expected result is really a new feature, stop and ask.
- With an SRS, the SRS is the source of truth: every requirement, business rule, and implementation decision traces back to it. The prototype is a visual simulation of the user experience flow, used to check the UI; it does not replace the SRS.
- With a prototype only, the prototype is the source: what it does not show (server rules, validation limits, roles, failure cases) is asked, not guessed.
- A task with a `Block` line is not implemented until the BA answers.

## Repos
Clone each repo into this folder under its real name, replace `<...-repo-name>` below, and delete the line for any role the project does not take part in.
- Backend: `./<be-repo-name>`
- Frontend: `./<fe-repo-name>`
