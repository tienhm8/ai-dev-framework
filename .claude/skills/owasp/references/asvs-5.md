# OWASP ASVS 5.0.0: levels, citation, and sections

ASVS is the verifiable standard: a finding states which requirement is not met, and a fix is done when that requirement is met.

## Level

- L1 is the minimum (about 20% of requirements), L2 adds less common attacks and stronger protections (L1 + L2 is about 70%), L3 adds defense in depth. ASVS does not impose a level; it says most applications should strive for L2.
- The default target is **L2**; the project or the owner may set another level for a system (for example L3 for payment). At L2, a gap in an L1 or L2 requirement is a finding, and an L3-only gap is a recommendation (Info).

## Citation and reading the text

- Format: `v5.0.0-<chapter>.<section>.<requirement>`, lowercase `v`, for example `v5.0.0-8.2.2`. A bare `8.2.2` is ambiguous. ASVS 4.x numbers changed (in 4.x, V4 was Access Control; in 5.0, V8 is Authorization), so never carry a 4.x ID over.
- Read the requirement before citing it. Source (read-only): `https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en`; each chapter is one markdown file (`0x17-V8-Authorization.md`), and each requirement is a table row `| **8.2.2** | Verify that ... | 1 |` where the last column is the level. If you cannot open the source, cite the section (`ASVS 5.0.0 V8.2`) and mark the exact ID unconfirmed.
- Requirements in an `x.1 ... Documentation` section ask for a written decision (for example 6.1.1 on rate limiting, 5.1.1 on permitted file types). Code cannot satisfy them; report a missing decision as a recommendation to the owner, not as a code finding.

## Chapters and sections (5.0.0)

| Chapter | Sections | Open for |
|---|---|---|
| V1 Encoding and Sanitization | 1.1 architecture · 1.2 injection prevention · 1.3 sanitization · 1.4 memory, string, unmanaged code · 1.5 safe deserialization | Queries, HTML output, URL building, templates, `eval`, SSRF (1.3.6), XML and object parsing |
| V2 Validation and Business Logic | 2.1 documentation · 2.2 input validation · 2.3 business logic security · 2.4 anti-automation | DTOs, workflow steps, business limits, abuse of flows |
| V3 Web Frontend Security | 3.1 documentation · 3.2 unintended content interpretation · 3.3 cookie setup · 3.4 browser security headers · 3.5 browser origin separation · 3.6 external resource integrity · 3.7 other | Frontend, headers, CORS, CSRF, cookies, redirects |
| V4 API and Web Service | 4.1 generic · 4.2 HTTP message structure · 4.3 GraphQL · 4.4 WebSocket | REST responses, socket connections |
| V5 File Handling | 5.1 documentation · 5.2 upload and content · 5.3 storage · 5.4 download | Uploads, object storage, imports, downloads |
| V6 Authentication | 6.1 documentation · 6.2 passwords · 6.3 general · 6.4 factor lifecycle and recovery · 6.5 MFA · 6.6 out-of-band · 6.7 cryptographic · 6.8 identity provider | Login, local passwords, OTP, identity provider |
| V7 Session Management | 7.1 documentation · 7.2 fundamentals · 7.3 timeout · 7.4 termination · 7.5 abuse defenses · 7.6 federated re-authentication | Session lifetime, logout, revocation |
| V8 Authorization | 8.1 documentation · 8.2 general design · 8.3 operation level · 8.4 other | Roles, records, fields, tenants |
| V9 Self-contained Tokens | 9.1 source and integrity · 9.2 content | JWT verification |
| V10 OAuth and OIDC | 10.1 generic · 10.2 client · 10.3 resource server · 10.4 authorization server · 10.5 OIDC client · 10.6 OpenID provider · 10.7 consent | Frontend OIDC client, backend as resource server |
| V11 Cryptography | 11.1 inventory · 11.2 implementation · 11.3 encryption · 11.4 hashing · 11.5 random values · 11.6 public key · 11.7 in-use data | Password hashing, random codes, encryption |
| V12 Secure Communication | 12.1 TLS · 12.2 external HTTPS · 12.3 service to service | TLS to clients, caches, databases, other services |
| V13 Configuration | 13.1 documentation · 13.2 backend communication · 13.3 secret management · 13.4 unintended information leakage | Env config, secrets, API docs, debug |
| V14 Data Protection | 14.1 documentation · 14.2 general · 14.3 client-side | Personal data, data in URLs, browser storage |
| V15 Secure Coding and Architecture | 15.1 documentation · 15.2 architecture and dependencies · 15.3 defensive coding · 15.4 safe concurrency | Dependencies, mass assignment, prototype pollution, race conditions |
| V16 Security Logging and Error Handling | 16.1 documentation · 16.2 general logging · 16.3 security events · 16.4 log protection · 16.5 error handling | Audit trail, application logs, error handlers |
| V17 WebRTC | | Only if the scope uses WebRTC |

## Requirements used most in web projects

Summaries, not the full text; read the requirement before citing it.

| ID | Level | Summary |
|---|---|---|
| `v5.0.0-8.1.1` | L1 | Documented rules for function-level and data-specific access (RBAC/ABAC) |
| `v5.0.0-8.2.1` | L1 | Function-level access only with explicit permission |
| `v5.0.0-8.2.2` | L1 | Data-specific access only with explicit permission (IDOR) |
| `v5.0.0-8.2.3` | L2 | Field-level access only with explicit permission (BOPLA) |
| `v5.0.0-8.3.1` | L1 | Authorization enforced at a trusted service layer, not client-side |
| `v5.0.0-8.4.1` | L2 | Cross-tenant controls in multi-tenant applications |
| `v5.0.0-9.1.1` | L1 | Token signature or MAC verified before its contents are used |
| `v5.0.0-9.1.2` | L1 | Only allowlisted algorithms create and verify tokens |
| `v5.0.0-9.1.3` | L1 | Verification keys come from trusted, pre-configured sources |
| `v5.0.0-9.2.1` | L1 | Token accepted only within its validity time span |
| `v5.0.0-9.2.2` | L2 | Token of the correct type for the purpose (access token, not ID token) |
| `v5.0.0-9.2.3` | L2 | Only tokens meant for this service (audience) are accepted |
| `v5.0.0-4.1.3` | L2 | Headers set by a proxy or gateway (`X-Forwarded-*`, `X-User-ID`) cannot be overridden by the end user |
| `v5.0.0-12.3.2` | L2 | TLS clients validate the server certificate |
| `v5.0.0-12.3.3` | L2 | TLS between internal HTTP services, no plaintext fallback |
| `v5.0.0-13.2.1` | L2 | Backend components authenticate each other with individual service accounts, short-term tokens, or certificates, not static shared keys |
| `v5.0.0-13.2.2` | L2 | Backend component accounts have least privilege |
| `v5.0.0-13.2.4` | L2 | Allowlist of external systems the application may call |
| `v5.0.0-6.3.1` | L1 | Controls against credential stuffing and brute force |
| `v5.0.0-7.4.1` | L1 | A terminated session cannot be used again |
| `v5.0.0-7.4.2` | L1 | Sessions end when the account is disabled or deleted |
| `v5.0.0-1.2.1` | L1 | Output encoding fits the context |
| `v5.0.0-1.2.4` | L1 | Parameterized queries or ORM for SQL and NoSQL |
| `v5.0.0-1.3.1` | L1 | Untrusted HTML sanitized with a well-known library |
| `v5.0.0-1.3.6` | L2 | SSRF protection with an allowlist of protocols, domains, paths, ports |
| `v5.0.0-2.2.1` | L1 | Positive input validation against business expectations |
| `v5.0.0-2.3.1` | L1 | Business flows run in the expected step order |
| `v5.0.0-2.4.1` | L2 | Anti-automation against excessive calls |
| `v5.0.0-3.4.1` | L1 | HSTS on all responses |
| `v5.0.0-3.4.2` | L1 | CORS `Access-Control-Allow-Origin` fixed or from an allowlist |
| `v5.0.0-3.4.3` | L2 | Content-Security-Policy header |
| `v5.0.0-5.2.1` | L1 | Only file sizes the application can process |
| `v5.0.0-5.2.2` | L1 | File extension expected and content validated |
| `v5.0.0-5.3.2` | L1 | File paths from internal or trusted data, not user filenames |
| `v5.0.0-11.4.2` | L2 | Passwords stored with an approved password hashing function |
| `v5.0.0-13.3.1` | L2 | Backend secrets in a secrets management solution |
| `v5.0.0-13.4.2` | L2 | Debug modes disabled in production |
| `v5.0.0-13.4.5` | L2 | Internal API docs and monitoring endpoints not exposed unless intended |
| `v5.0.0-14.2.1` | L1 | Sensitive data not in URLs or query strings |
| `v5.0.0-15.1.2` | L2 | SBOM of third-party components from trusted repositories |
| `v5.0.0-15.2.1` | L1 | No component past its documented remediation time frame |
| `v5.0.0-15.2.3` | L2 | Production exposes no test, sample, or development functionality |
| `v5.0.0-15.3.1` | L1 | Only the required subset of fields returned |
| `v5.0.0-15.3.3` | L2 | Mass assignment countered by allowed fields per action |
| `v5.0.0-15.3.6` | L2 | JavaScript written to prevent prototype pollution |
| `v5.0.0-16.2.1` | L2 | Log entries carry when, where, who, what for investigation |
| `v5.0.0-16.2.5` | L2 | Sensitive data logged only per its protection level |
| `v5.0.0-16.3.1` | L2 | Authentication operations logged, success and failure |
| `v5.0.0-16.3.2` | L2 | Failed authorization attempts logged |
| `v5.0.0-16.3.3` | L2 | Documented security events and control bypass attempts logged |
| `v5.0.0-16.4.3` | L2 | Logs sent to a logically separate system for detection and alerting |
| `v5.0.0-16.5.1` | L2 | Generic message on unexpected or security-sensitive errors |
| `v5.0.0-16.5.3` | L2 | Fails securely; no fail-open on errors |
