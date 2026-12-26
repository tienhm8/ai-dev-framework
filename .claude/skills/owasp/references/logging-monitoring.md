# Security logging, monitoring, and response

Open when a change adds or changes security event logging, the audit trail, correlation or trace IDs, log shipping, or alerting, or when reviewing for A09. Classify as `A09:2025` (and `A10:2025` when an error path hides the failure). Requirements come from ASVS 5.0.0 V16; every ID below is L2. Fix guidance: [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html), [Logging Vocabulary](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Vocabulary_Cheat_Sheet.html), [Error Handling](https://cheatsheetseries.owasp.org/cheatsheets/Error_Handling_Cheat_Sheet.html). How the project writes a log in code is in the `be` skill ([logging](../../be/references/logging-observer.md)) or in the repo itself; this file says what security needs from it.

## Security events to record

| Event | Minimum content | ASVS |
|---|---|---|
| Login, token verification, refresh, logout: success and failure | subject ID or `unknown`, method, outcome, reason code (never the token), source IP | 16.3.1 |
| Denied access: 401/403 from a guard, tenant membership denied, service credential rejected | subject or calling service, route or RPC, required permission, outcome | 16.3.2 |
| Attempts to bypass a control: rate-limit hit, rejected file type, invalid state transition, repeated validation failure at a security control | subject, control, kind of value (not the value) | 16.3.3 |
| Unexpected errors and control failures: signing-key fetch failure, backend TLS failure, audit write failure | service, dependency, error class | 16.3.4 |
| Admin and sensitive actions: role, permission, or tenant membership change; account disable; bulk import or export; settings; payment state | an audit trail entry (below) | 16.3.3 (events the documentation defines) |

Every entry carries when (UTC or an explicit offset, from synchronized clocks: 16.2.2), where (service, module, route or RPC), who (user `sub` or service ID), what (action and outcome), and the correlation ID (16.2.1). Use a structured, common format the log processor can correlate (16.2.4).

## What never goes into logs

Passwords, OTPs, access, refresh, and ID tokens, the `Authorization` and `Cookie` headers, service API keys, client secrets, private keys, connection strings, whole request or response bodies, and personal data (name, email, phone, national ID, address, payment details). Log IDs instead; when a token must be traced, log a hash or its last few characters (16.2.5). This covers `console.*`, error objects (an HTTP client error often carries the request headers), error-reporting services (often an outside destination: turn off default personal data and scrub before sending), queue payloads, and span attributes. Keep untrusted values in structured fields so a CR/LF in input cannot forge a log line (16.4.1).

## Audit trail

The audit trail (who changed what, when, from which value to which) is separate from operational logs: append-only for the application, kept for the retention the owner sets, readable only by authorized roles, and protected from change (16.4.2). A write that fails is not silently dropped: it is retried or recorded as a control failure (16.3.4) and alerted. Operational or trace records do not replace the audit trail.

## Correlation ID and trace ID

1. Accept the incoming ID (W3C `traceparent`, or the project's request ID header) only after checking its format and length; otherwise generate a new one at the edge. Use it for correlation only, never for a decision.
2. Propagate it on every hop: internal HTTP headers, RPC metadata, queue job data, and outgoing webhook calls. A new transport or client is not done until the ID crosses it.
3. Write it on every log line and return it in error responses as a reference, so a user report can be matched to the logs without exposing internals (16.5.1).
4. Only identifiers travel in trace context or baggage; never credentials, the actor's name, or personal data.

## Centralized logging (infrastructure, advisory unless the code is wrong)

Services write structured logs to stdout; the platform ships them to a logically separate system for search, detection, and alerting (16.4.3), with access control and retention. A log inventory says what each layer logs, in which format, where it is stored, who may read it, and for how long (16.1.1); the application sends logs only to the destinations in that inventory (16.2.3). These are owner decisions: report a missing inventory or central store as advisory, and report code that ships logs elsewhere (a hard-coded external host, a debug endpoint) as a finding.

## Detecting abnormal behavior and alerting (advisory)

Propose rules to the owner, built on the events above: a burst of 401/403 or failed logins per account or IP (credential stuffing); many 403/404 across sequential IDs (BOLA enumeration); rejected service credentials; rate-limit hits; export or download volume above a user's normal; role or permission changes outside working hours; audit write failures; a spike of 5xx after a deploy. Each alert names an owner channel and a first action. The code's part is to emit the event with enough fields to write the rule.

## Incident response (advisory, SAMM Incident Management)

A short runbook per system: who is on call; how to revoke sessions at the identity provider and rotate service credentials (API keys, client secrets, registry tokens) without downtime; how to preserve logs before they rotate; who informs the data owners. The AI does not run any of these steps on a real environment.

## Checks in the repo

Answer from the code of the repo under review:

- **Logger.** Use the logger the repo already has; do not add a second one. Find it in the dependency manifest and the bootstrap code.
- **Correlation.** Find which ID the active logger writes (a trace ID or a request ID), and verify that it reaches every internal HTTP, RPC, and queue call.
- **Audit trail.** Find what writes the audit record and which keys it masks. A new audited route that carries personal data names those fields for masking. Verify what happens to an audit record after the last retry (A09 row of the [Top 10 map](top10-2025.md)).
- **Token verification failures** go through the project logger, without the token or the raw error object (16.2.5).

## Tests

- Security event: a failed login, or a rejected service credential, produces one record with the fields above and without the secret.
- Redaction: a request carrying a synthetic token or password leaves no trace of it in the captured log output, including error-reporting paths.
- Correlation: one incoming ID appears in the logs at both ends of an internal call (local services or a stub).
