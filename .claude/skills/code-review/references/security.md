# Review checklist: security (quick pass)

Check the common defects visible in the diff and its call sites. Tags give the OWASP Top 10:2025 category and, for endpoints, the API Security Top 10:2023 category; put them on the finding, with the ASVS 5.0.0 requirement when you know it. A change to authentication, authorization, sensitive data, or external input also needs the `owasp` skill (its [Top 10 map](../../owasp/references/top10-2025.md) and [API map](../../owasp/references/api-top10-2023.md) give the requirement and the cheat sheet).

## Access
- Route without a guard, or with no declared role where one is needed; admin or maintenance action open to any signed-in user. [A01 · API5]
- Record fetched, updated, deleted, or exported by ID without an owner or partition check, including lists and counts (IDOR/BOLA). [A01 · API1]
- Fields accepted from the body that the caller may not set (role, status, owner, partition, amount): mass assignment. Fields returned that the caller may not see (hash, token, storage key, other users' data). [A01 · API3]
- Business step skippable, or a state change the role may not make (approve own request, edit a closed record). [A06 · API6]
- A service that relies on the gateway or the calling service for its access check; an internal endpoint or RPC handler that takes the user or partition from a forwarded header instead of a verified token. [A01 · API5]
- A route that writes, approves, imports, exports, or changes settings opened to every signed-in user, or limited only by a broad staff role; a route open to end users that takes an ID, user code, or client `condition` without scoping by the token; factory routes generated with `authorize: false`; a guard that swaps the caller's identity without keeping the real caller. ([escalation checks](../../authorization/references/escalation-checks.md)) [A01 · API5 / API1]

## Personal and financial data
- A personal or financial field (phone, national ID, bank account, salary, debt) returned in full to a caller without the full-view permission; masking done only in the frontend; a masked value written back on `PUT`; an export, print, notification, or log that skips the masking. ([sensitive data](../../owasp/references/sensitive-data.md)) [A01 · API3]
- A public endpoint returning personal data keyed by one guessable value (record code, national ID, phone), with the key in the path or query, without captcha or rate limit, or with a "not found" that differs from "wrong facts"; a list or page endpoint of personal data with no authentication. [A01 / A06 · API1 / API6]
- An amount taken from the client; a payment callback without signature, amount, idempotency, or state checks; a merchant secret returned by any route, including generated list and export routes. ([finance](../../owasp/references/finance.md)) [A06 / A08 · API6 / API10]

## Input and output
- Injection: string-built SQL (`sequelize.query`, `Sequelize.literal`), Mongo operators from the request (`$where`, `$ne`, `$regex`, a client `condition`), system commands, templates, `eval`. [A05]
- Output not encoded for its context, or user HTML not sanitized (XSS); a URL from data used in `href`, `window.open`, or a redirect without an allowlist. [A05 / A01]
- Server fetches a URL or host from input or stored data without an allowlist (SSRF). [A01 · API7]
- File path from input (path traversal); upload without type, size, content, and storage checks; import rows not validated. [A01 / A08]
- Merging untrusted objects into plain objects (prototype pollution); untrusted data deserialized into objects. [A08]

## Limits and abuse
- No server-side maximum for page size, export size, body, or upload; a large global body limit instead of per-route limits. [A06 / A02 · API4]
- No rate limit on login, OTP, password reset, registration, payment, or other flows worth automating. [A07 / A06 · API4 / API6]
- Outbound call without a timeout; regex built from input or open to catastrophic backtracking. [A06 · API4]

## Identity, crypto, secrets
- Token verified without issuer, audience, or algorithm allowlist; identity taken from a client field. [A07 · API2]
- Service-to-service: one static key shared by every service, a key compared with `===`, a guard that passes when the key is unset or for a gRPC/TCP context, TLS verification turned off (`rejectUnauthorized: false`) on an internal or outbound client. [A07 / A04 · API2]
- Hand-made crypto or token format; password not stored as a slow salted hash; `Math.random()` for codes; TLS verification turned off. [A04]
- Key, token, or secret in code, a config default, `example.env`, or script-readable browser storage; a token in a URL. [A04]

## Configuration and exposure
- CORS open to any origin; security headers removed; Swagger, debug, or monitoring endpoints exposed in production; an insecure default that ships to every environment. [A02 · API8]
- New or old routes, versions, or test endpoints exposed without an owner or documentation. [A02 · API9]

## Errors and logging
- `catch` that lets the action continue (fail-open), unawaited promise, error swallowed with only a log. [A10]
- Stack trace, database error, or internal detail returned to the client. [A10 / A02]
- Tokens, passwords, or personal data in logs, queue payloads, or console output; security events (login result, denied access) not logged. [A09]
- A new internal call, RPC, or job that drops the correlation ID; a security event without who, what, and when; an Axios error or Sentry event logged with its request headers. [A09]

## Dependencies and third parties
- A new or upgraded package without a stated reason (the PR template asks for it), or a lockfile not updated with the manifest or ignored by the install step. [A03]
- A response from another service or third party (SSO, payment, notification) used without validation, or a failure that fails open. [A08 · API10]
- A CI security scan (SAST, secret, dependency, image, IaC) removed, skipped, or set to `allow_failure` without a reason. [A03 · CICD-SEC]
