# {{PROJECT_NAME}}

Project `{{PROJECT_SLUG}}` uses the AI Dev Framework (Spec-Driven Development).

## Principles
- **New feature:** an SRS (`docs/inputs/*.xlsx`), a prototype (`docs/inputs/*.html`), or both → `task:break` → a task in `docs/outputs/tasks/`. No code before that task.
- **Bug fix:** `fix:` (skill `quick-fix`), from a ticket / BUG file or a description plus the expected result; no task file. Not small, or really a new feature: stop and ask.
- With an SRS, it is the source of truth for every requirement, rule, and decision; the prototype only shows the UI flow. With a prototype only, what it does not show (server rules, limits, roles, failure cases) is asked, not guessed.
- A task with a `Block` line is not implemented until the BA answers.

## Repos
Clone each repo into this folder under its real name, replace `<...-repo-name>` below, and delete the line for any role the project does not take part in.
- Backend: `./<be-repo-name>`
- Frontend: `./<fe-repo-name>`
