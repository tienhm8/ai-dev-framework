---
name: owasp
description: "Run a defensive security review, or guide the fix of a security finding, against OWASP standards: classify with Top 10:2025 and API Security Top 10:2023, verify against ASVS 5.0.0 requirements (target L2), take the fix direction from the Cheat Sheet Series, and record findings with regression tests. SAMM and the Top 10 CI/CD Security Risks are advisory only. Use for a security review, a security-sensitive change, or a security finding to fix; no exploit development."
metadata:
  owasp-top-10: "2025"
  owasp-api-security-top-10: "2023"
  owasp-asvs: "5.0.0"
  asvs-target-level: "2"
  advisory: "OWASP SAMM v2; OWASP Top 10 CI/CD Security Risks"
---

# OWASP defensive review

Scope: defensive review and remediation of the project's own repos (`project.yaml`). Do not write exploits, probe systems you were not given, scan or test shared or production environments, or send code or findings to an outside service.

## Which standard does what

| Standard | Role | Cite as |
|---|---|---|
| OWASP Top 10:2025 | Classify every finding. An awareness list, not pass/fail. | `A01:2025` |
| OWASP API Security Top 10:2023 | Also classify every finding on an HTTP, gRPC, or TCP endpoint, or on a call to another API. | `API1:2023` |
| OWASP ASVS 5.0.0 | The verifiable requirement: what "secure" or "fixed" means. Default target level **L2**. | `v5.0.0-<chapter>.<section>.<req>` |
| OWASP Cheat Sheet Series | Fix direction and test idea for each finding. | Cheat sheet name + link |
| OWASP Top 10 CI/CD Security Risks (advisory) | Classify pipeline, image, and registry observations; propose, never require. | `CICD-SEC-6` |
| OWASP SAMM v2 (advisory) | Process recommendations (how the team designs, builds, tests, deploys). Never a code finding. | practice name |

- A finding carries one Top 10 category, at most one API category, at least one ASVS requirement (or the chapter when no single requirement fits), and one or more cheat sheets. The category does not set severity.
- Default target **ASVS L2**: ASVS says most applications should strive for it. L3-only requirements are reported as recommendations. A level set by the project or the owner wins.
- Cite an ASVS requirement ID only after reading its text in ASVS 5.0.0 ([how](references/asvs-5.md)). If the exact requirement is not confirmed, cite the chapter (`ASVS 5.0.0 V8`) and say so. Never invent an ID or reuse an ASVS 4.x number.

## Review procedure

1. **Scope.** Name the repos, paths, endpoints, flows, and the revision of each repo (`git rev-parse --short HEAD`). Say which standards apply: web code → Top 10 + ASVS; endpoints → also API Top 10; Dockerfile, CI, or dependencies → also CI/CD Top 10 (advisory). For each HTTP route, list its callers (frontend pages, other services) and whether each caller is signed in ([callers](references/api-consumers.md)): the business flow, not the route alone, decides between sign-in and a public route with controls, and shows which callers a fix would break. An API review also reviews the frontend component that calls each route, forms first ([callers, sections 5 and 6](references/api-consumers.md#5-frontend-checks-on-the-calling-pages)).
2. **Assets and trust boundaries.** The data, credentials, and capabilities the scope touches, with the level of each personal or financial field ([sensitive data](references/sensitive-data.md)); where untrusted input enters (HTTP body, query, header, file, import row, queue message, another service's response); where identity is established; which resources it can reach. Calls between services are a trust boundary too: a request from the gateway or another service is untrusted until the calling service is verified, and each service enforces its own access checks.
3. **Classify** each risk with the [Top 10:2025 map](references/top10-2025.md) and, for endpoints, the [API Top 10:2023 map](references/api-top10-2023.md). The maps name the ASVS sections and cheat sheets to use.
4. **Verify the control** against the ASVS requirement. Trace from the entry point: route → guard → pipe/DTO → service → repository or sink, and back to the response. Typical controls: server-side access check on the specific record and field, parameterized queries, encoding or sanitizing for the output context, limits on resource use, safe configuration per environment, safe failure. A control that exists in code but is not wired or not reached is not a control.
5. **Shared code across repos.** Repos that share a template or copied code usually share its defects (token verification, HTTP setup, guards, file handling, API docs). When the project declares several repos, grep the same pattern in each (read-only) and list every affected repo with its own `file:line` ([patterns](references/owasp-in-this-stack.md#patterns-to-check)). Each repo is fixed in its own task. A defect in the shared code also goes to its owner; never write it into a skill or a rule.
6. **Record.** An API review of a service creates or updates `docs/outputs/security/security-<service>.md` ([service report template](templates/security-service-report.md)): public and private routes in separate sections, one row per route in scope with its FE component, severity, security problem, proposed fix (`BE:` / `FE:`, recommended option first), code, and status. Detail each finding with the [finding template](templates/security-finding.md): location, trigger condition, impact, severity, mapping, expected fix, regression test, and whether it is verified (traced through code or reproduced locally) or still to verify. Redact evidence: no secrets, tokens, personal data, or internal hostnames.
7. **Close** with what was not reviewed, the assumptions, and the advisory recommendations ([CI/CD Top 10, DevSecOps scans, and SAMM](references/cicd-and-samm.md)) in their own section, so they are not mistaken for findings.

## Severity

The scale of [severity and report](../code-review/references/severity-and-report.md), from likelihood × impact as in the [OWASP Risk Rating Methodology](https://owasp.org/www-community/OWASP_Risk_Rating_Methodology):

| Severity | Typical case |
|---|---|
| Critical | Exploitable anonymously or by any signed-in user, giving authentication bypass, code execution, or bulk read/write of other users' data |
| High | Needs an ordinary account and reaches another user's or tenant's record or an admin function; a broken control at an important boundary (token verification, file upload, payment) |
| Medium | Needs a precondition (a specific role, user interaction, internal network) or exposes limited data; missing limits that allow abuse or an outage |
| Low | Defense-in-depth gap with no direct path to impact (a missing header, a verbose error without secrets) |
| Info | Advisory: L3 items, CI/CD Top 10, SAMM, hardening ideas |

## Remediation (a security finding given as a task, a bug, or a review comment)

1. The finding's expected fix plus the ASVS requirements it maps to are the acceptance criteria. If the finding has no mapping, map it with the references and put the mapping in the handover.
2. Follow the cited cheat sheet with the repo's existing mechanism (guard, decorator, pipe, DTO, interceptor, config). Do not add a parallel security layer or a new dependency unless the finding requires it; a new dependency is itself an A03 change to state.
3. Fix the cause where the control belongs, normally on the server. A frontend change alone never closes a backend finding. Before changing who may call a route or what it accepts or returns, list its callers ([callers](references/api-consumers.md)) and tell the user which ones must change; each caller's change is its own task in its repo, and the release order is the owner's decision.
4. Regression test: the input or identity from the trigger condition (synthetic, local) is now rejected or harmless, and the legitimate path still works. An access finding tests at least two owners or tenants; a limit finding tests the boundary value and one over it.
5. Report residual risk, the other repos where the same pattern was seen (step 5 of the review), and the callers that need a change in their own repo, as suggestions; do not fix them in this task.

## Fit to the project

This skill and its references are written for web projects in general: they name roles of components (the guard, the tenant selector, the internal credential), not one project's classes, headers, or roles. Defaults such as the ASVS level, data levels, and masking formats give way to the project's own decision. When the framework is applied to a project, fill in the list in [adapting to a project](references/project-adaptation.md).

## Load more only when needed

| Need | Open |
|---|---|
| Classify a finding; ASVS sections and cheat sheets per category | [Top 10:2025 map](references/top10-2025.md) |
| Review an endpoint, an API contract, or a call to another service | [API Security Top 10:2023 map](references/api-top10-2023.md) |
| Who calls a route (frontend pages, other services), signed in or anonymous; the calling component and its forms; a fix that changes access or the contract; the frontend part of a fix | [Callers of an endpoint](references/api-consumers.md) |
| Read, choose, or cite ASVS requirements; levels | [ASVS 5.0.0 guide](references/asvs-5.md) |
| Apply these skills to a project for the first time, or a project value (role, tenant, field, permission name) is missing | [Adapting to a project](references/project-adaptation.md) |
| Find common patterns in a web repo: the question to answer and an example search | [Stack checks](references/owasp-in-this-stack.md) |
| Dockerfile, CI pipeline files, registry, build secrets, lockfiles; DevSecOps scans (SAST, SCA, secret, image, IaC, DAST, penetration test); process recommendations | [CI/CD Top 10, DevSecOps, and SAMM (advisory)](references/cicd-and-samm.md) |
| Security events, audit trail, correlation or trace ID, central logging, alerting, incident response | [Security logging and monitoring](references/logging-monitoring.md) |
| Personal data (national ID, phone, bank account, and similar): levels, masking, who sees what, public lookups and their verification, exports | [Sensitive data](references/sensitive-data.md) |
| Prices, invoices, balances, salary, payment gateways, refunds | [Finance](references/finance.md) (with sensitive data) |
| Write the per-service matrix of sensitive fields and callers | [Sensitive data matrix template](templates/sensitive-data-matrix.md) |
| Vertical or horizontal escalation, generated routes, delegated or impersonated callers | `authorization` skill: [escalation checks](../authorization/references/escalation-checks.md) |
| Internal endpoints, gRPC/TCP callers, service credentials, mTLS, network segmentation | `authentication` skill: [service-to-service](../authentication/references/service-to-service.md) |
| Write the report of an API review (`docs/outputs/security/security-<service>.md`) | [Service report template](templates/security-service-report.md) |
| Write findings, or the report of another kind of review | [Finding template](templates/security-finding.md) |

For identity and permission mechanisms, use the `authentication` and `authorization` skills.
