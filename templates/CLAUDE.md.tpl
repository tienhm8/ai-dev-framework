# {{PROJECT_NAME}}

Project `{{PROJECT_SLUG}}` uses the AI Dev Framework (Spec-Driven Development).

## Principles
- The SRS (`docs/inputs/*.xlsx`) is the source of truth: every requirement, business rule, and implementation decision traces back to the SRS.
- The prototype (`docs/inputs/*.html`) is a visual simulation of the user experience flow, used to check the UI when building screens; it does not replace the SRS.
- No code before there is a task in `docs/outputs/tasks/`, except a small bug fix through `fix:` (skill `quick-fix`): a reproducible bug with a ticket ID, one repo, a few files, no API/schema/data/permission change. The ticket ID stands in for the TASK-ID. If the fix turns out not to be small, stop and write the task first.
- A task with a `Block` line is not implemented until the BA answers.

## Repos
Clone each repo into this folder under its real name, replace `<...-repo-name>` below, and delete the line for any role the project does not take part in.
- Backend: `./<be-repo-name>`
- Frontend: `./<fe-repo-name>`
