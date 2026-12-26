# Rules: skill loading

Load exactly the skills a task needs, and no others. Open only the `references/` files the diff or question needs (the "Load more" table in each SKILL.md).

## Hook instructions
The `UserPromptSubmit` hook ([skill-router.py](../hooks/skill-router.py)) maps prompt prefixes to skills from [skill-routing.json](../hooks/skill-routing.json), the single source for that table. To change a prefix or its skills, edit the JSON, not this file.
- "MUST load" (a prefix matched): the user designated these skills; load them with the Skill tool before reading code or answering. While working you may still load other skills or references if the task needs them.
- No prefix: the hook analyzes the prompt and suggests skills (layer, keyword, add-on, or reference hints). Load a suggested skill only if the work edits or reviews code in that layer, or meets the matching condition below; skip it for questions and explanations. Decide which layer actually changes and do not load skills for layers you do not touch. Reference hints never override the "Load more" table.
- When the prompt itself names both layers next to a validation keyword (e.g. "validate cả FE và BE"), the analysis is unambiguous: the hook lists `be` + `fe` and both validation references as selected. This is still not a prefix; it applies to code work, not to questions.
- A prompt without a prefix is handled normally: a prefix guarantees loading, it is not a precondition for the work. If the hook prints nothing, pick skills from the conditions below, or work without a skill.

The conditions below add skills that a prefix does not decide.

## Database
Determine the database from `docs/outputs/context/tech.md`, `project.yaml`, or the code. Do not guess; ask if it is missing.
- PostgreSQL → `postgresql`; MongoDB → `mongodb`; Redis (cache, short-lived data) → `redis`. Load only the engines in use.
- Add `db-migration` only when changing a schema or backfilling existing data.
- New design: `db-design` plus the matching engine is enough.

## Security with backend or frontend work
Do not load a security skill by default. Add one only when the diff or request matches a case below:

| Case | Add skill |
|---|---|
| Login, token/JWT/SSO, OIDC flow, session lifetime or logout, authentication guard, service-to-service credentials, an internal endpoint or gRPC/TCP caller check (service API key, client certificate, mTLS), TLS settings between services, storing or logging credentials | `authentication` |
| Role, permission, ownership, tenant/data partition, route/menu access, which fields a role may read or write; a route opened to several roles or to every signed-in user; delegated or impersonated access | `authorization` |
| Untrusted input reaches a new or changed sink: file upload/import; user-supplied HTML or URL that is rendered, opened, redirected to, or fetched by the server; a client filter/condition passed into a SQL/Mongo query; a file path taken from input; a response from another service or third party used by the code | `owasp` |
| Sensitive data (PII such as national ID, phone, bank account; salary, balance, debt; credentials, secrets): stored, returned, masked, exported, logged, encrypted, or hashed | `owasp` (+ `authorization` when it decides which caller sees which field) |
| A flow open to automation or volume: login, OTP, password reset, registration, payment, mass export, a public lookup of personal data; rate limits, page-size caps, timeouts | `owasp` (+ `authentication` for login, OTP, reset, and public lookup verification) |
| Configuration or security change: CORS, security headers, body/upload limits, Swagger, global guard/pipe/interceptor/filter, Dockerfile, CI pipeline files (including security scan jobs), package registry config (`.npmrc`), adding or upgrading a dependency | `owasp` |
| Security monitoring: what is logged for login, denied access, or admin actions; the audit trail; correlation ID propagation between services; log shipping or alerting configuration | `owasp` (adding a routine operation or diagnostic log does not need it) |
| An explicit request for a security review, or a task or bug that fixes a security finding | `owasp` (+ `authentication` / `authorization` when the finding is in that area) |

The `owasp` skill classifies with OWASP Top 10:2025 and API Security Top 10:2023, verifies against ASVS 5.0.0 (L2 unless the project sets another level), and takes fix guidance from the Cheat Sheet Series; SAMM, the Top 10 CI/CD Security Risks, and DevSecOps scan proposals are advisory only. The `authentication` and `authorization` skills carry the same mapping for their area.

Frontend: hiding a button or menu is not authorization; changing an access rule needs `authorization`. The backend `references/authentication.md` describes the stack's mechanism; the security skills describe the principles.
A routine CRUD change that follows an existing screen or module needs no security skill.
Routine DTO/form validation (type, length, format, enum) on FE and BE does not need `owasp`: use [dto-validation.md](../skills/be/references/dto-validation.md) and [ui-utilities.md](../skills/fe/references/ui-utilities.md). Load `owasp` only when the validated value reaches a sink in the table above, or when setting validation policy.
