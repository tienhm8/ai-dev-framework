# Adapting the security skills to a project

Open when the framework is applied to a new project, or when a review needs a project value that is not recorded yet. The shared skills (`owasp`, `authentication`, `authorization`) give principles and defaults; this list is what each project decides.

## Where the project's values go

- Technologies and services: `docs/outputs/context/tech.md`, `modules.md`, `integrations.md` (`project-context` skill).
- Who sees which field: the [sensitive data matrix](../templates/sensitive-data-matrix.md) of each service.
- Rules and search commands: edit the skill copy in the **project's** `.claude/`. `scripts/sync-framework.py` reports a locally edited file as a conflict and keeps it unless `--overwrite` is given, so compare it with the new framework version at each sync.
- Never put project values back into the framework's shared copy, and never write a weakness of the project into a skill ([where a result goes](owasp-in-this-stack.md#where-a-result-goes)).

## What to settle

Take each answer from the code or the owner; leave it open rather than guess. Drop the rows that do not apply.

| Topic | Decide or record | Used in |
|---|---|---|
| Security level | ASVS target level (default L2), and any system that needs a higher one | [ASVS guide](asvs-5.md) |
| Stack | Backend and frontend frameworks, ORM, database; replace the example searches with ones that match | [Stack checks](owasp-in-this-stack.md) |
| Identity | Identity provider, issuer, audience, session or token lifetime, where the frontend keeps the session, public pages | `authentication` skill |
| Access model | Roles, permission names, what a route with no declared rule does, delegation or impersonation if any | `authorization` skill |
| Data scope | Whether the system is multi-tenant; the scope unit (tenant, branch, department) and how membership is verified | `authorization` skill |
| Internal calls | Transports in use (HTTP, gRPC, queue), the credential of each service, who runs TLS or mTLS | [Service-to-service](../../authentication/references/service-to-service.md) |
| Sensitive data | Field names per level, masking formats, view and export permissions, applicable law | [Sensitive data](sensitive-data.md) |
| Money | Which finance flows exist, gateways and their sandbox, which changes need approval | [Finance](finance.md) |
| Limits | Page size, body and upload size, rate limits, and which layer enforces each | [API Top 10 notes](api-top10-2023.md#notes) |
| Logging | Logger, correlation ID header, audit trail store, retention, alert channel | [Logging and monitoring](logging-monitoring.md) |
| Pipeline | CI platform, registry, scans in place and which of them block | [CI/CD and SAMM](cicd-and-samm.md) |
| Ownership | Who confirms the matrix, accepts a risk, and receives findings | Report templates |
