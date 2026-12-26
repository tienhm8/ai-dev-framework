# Security logging, monitoring, and response

Open when a change adds or changes security event logging, the audit trail, correlation or trace IDs, log shipping, or alerting, or when reviewing for A09. Classify as `A09:2025` (and `A10:2025` when an error path hides the failure). Requirements come from ASVS 5.0.0 V16; every ID below is L2. Fix guidance: [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html), [Logging Vocabulary](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Vocabulary_Cheat_Sheet.html), [Error Handling](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html). How to write a log in code is in the `be` skill ([Observer logging](../../be/references/logging-observer.md), [health, logging, and tracing](../../be/references/health-and-observability.md)); this file says what security needs from it.

## Security events to record

| Event | Minimum content | ASVS |
|---|---|---|
| Login, token verification, refresh, logout: success and failure | subject ID or `unknown`, method, outcome, reason code (never the token), source IP | 16.3.1 |
| Denied access: 401/403 from a guard, partition membership denied, internal key rejected | subject or calling service, route or RPC, required permission, outcome | 16.3.2 |
| Attempts to bypass a control: rate-limit hit, rejected file type, invalid state transition, repeated validation failure at a security control | subject, control, kind of value (not the value) | 16.3.3 |
| Unexpected errors and control failures: JWKS fetch failure, backend TLS failure, audit write failure | service, dependency, error class | 16.3.4 |
| Admin and sensitive actions: role, permission, or partition membership change; account disable; bulk import or export; settings; payment state | an audit trail entry (below) | 16.3.3 (events the documentation defines) |

Every entry carries when (UTC or an explicit offset, from synchronized clocks: 16.2.2), where (service, module, route or RPC), who (user `sub` or service ID), what (action and outcome), and the correlation ID (16.2.1). Use a structured, common format the log processor can correlate (16.2.4).

## What never goes into logs

Passwords, OTPs, access, refresh, and ID tokens, the `Authorization` and `Cookie` headers, `x-gw-api-key`, client secrets, private keys, connection strings, whole request or response bodies, and personal data (name, email, phone, national ID, address, grades, payment details). Log IDs instead; when a token must be traced, log a hash or its last few characters (16.2.5). This covers `console.*`, error objects (an Axios error carries the request headers), Sentry events and breadcrumbs (Sentry is an outside destination: keep `sendDefaultPii` off and scrub in `beforeSend`), queue payloads, and span attributes. Keep untrusted values in structured fields so a CR/LF in input cannot forge a log line (16.4.1).

## Audit trail

The audit trail (who changed what, when, from which value to which) is separate from operational logs: append-only for the application, kept for the retention the owner sets, readable only by authorized roles, and protected from change (16.4.2). A write that fails is not silently dropped: it is retried or recorded as a control failure (16.3.4) and alerted. `@Operation` records do not replace the audit trail.

## Correlation ID and trace ID

1. Accept the incoming ID (W3C `traceparent`, or `x-request-id` where the logger reads it) only after checking its format and length; otherwise generate a new one at the edge. Use it for correlation only, never for a decision.
2. Propagate it on every hop: internal HTTP headers, gRPC metadata, the metadata of a TCP payload, Bull job data, and outgoing webhook calls. A new transport or client is not done until the ID crosses it.
3. Write it on every log line and return it in error responses as a reference (`requestId`), so a user report can be matched to the logs without exposing internals (16.5.1).
4. Only identifiers travel in trace context or baggage; never credentials, the actor's name, or personal data.

## Centralized logging (infrastructure, advisory unless the code is wrong)

Services write structured logs to stdout; the platform ships them to a logically separate system for search, detection, and alerting (16.4.3), with access control and retention. A log inventory says what each layer logs, in which format, where it is stored, who may read it, and for how long (16.1.1); the application sends logs only to the destinations in that inventory (16.2.3). These are owner decisions: report a missing inventory or central store as advisory, and report code that ships logs elsewhere (a hard-coded external host, a debug endpoint) as a finding.

## Detecting abnormal behavior and alerting (advisory)

Propose rules to the owner, built on the events above: a burst of 401/403 or failed logins per account or IP (credential stuffing); many 403/404 across sequential IDs (BOLA enumeration); internal key rejections; rate-limit hits; export or download volume above a user's normal; role or permission changes outside working hours; audit write failures; a spike of 5xx after a deploy. Each alert names an owner channel and a first action. The code's part is to emit the event with enough fields to write the rule.

## Incident response (advisory, SAMM Incident Management)

A short runbook per system: who is on call; how to revoke sessions at the identity provider and rotate service credentials (`SERVER_GW_API_KEY`, client secrets, the npm token) without downtime; how to preserve logs before they rotate; who informs the data owners. The AI does not run any of these steps on a real environment.

## This stack

Observed at `aisoft-backend` `12e39182`; re-verify before relying on it:

- New code logs through `@aisoft/backend-observer`, with OpenTelemetry for trace context. A derived repo may use another logger (`nestjs-pino`, Sentry): use the repo's own mechanism; do not add a second logger. Check with `grep -E '"(@aisoft/backend-observer|nestjs-pino|@sentry/node|@opentelemetry/sdk-node)"' <be repo>/package.json`.
- `x-request-id` is read only by `base-logger.service.ts`, whose module registration is commented out, so correlation relies on the trace ID. Whether an ID reaches internal HTTP, TCP, and queue calls is to verify per repo.
- `AuditLogInterceptor` masks credential keys (`maskSensitive` in `src/modules/audit-log/common/mask-sensitive.ts`: password, token, secret, authorization) and accepts extra keys through `@UseAuditLog`. Personal data is not in the default list, so name those fields when a new audited route carries them. Audit jobs are removed after three failed attempts (A09 row of the [OWASP map](owasp-in-this-stack.md)).
- `SsoService.verify` writes the error object with `console.error` when a token fails, outside the project logger (16.2.5).

## Tests

- Security event: a failed login, or a rejected internal key, produces one record with the fields above and without the secret.
- Redaction: a request carrying a synthetic token or password leaves no trace of it in the captured log output, including error and Sentry paths.
- Correlation: one incoming ID appears in the logs at both ends of an internal call (local services or a stub).
