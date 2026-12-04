# Review checklist: security (OWASP Top 10, quick pass)

Check the common defects visible in the diff. A change to authentication, authorization, sensitive data, or external input also needs the `owasp` skill or a security review.

- Missing server-side authorization, especially per-record (fetching by ID without an ownership check: IDOR/BOLA).
- Assigning all input to an object (mass assignment) instead of accepting only validated fields.
- Injection: string concatenation into queries, system commands, templates, or paths.
- Output not encoded for its context (XSS).
- Returning or logging sensitive fields, tokens, or secrets.
- Uploads: no check of type, size, content, or storage location.
- Calling user-supplied URLs (SSRF); file paths from input (path traversal).
- No rate limit at sensitive points (login, OTP, password reset).
- Misconfiguration: CORS opened to any origin, raised body or upload size limits, debug output or API docs (Swagger) exposed, or an insecure default that ships to every environment.
- Cryptography: a hand-made crypto scheme or token format, a password not stored as a salted slow hash, a key or secret in code or in a config default, TLS verification turned off, a token kept in browser storage that scripts can read.
- Integrity: an import, upload, or message body used without validating its content and each row, untrusted data deserialized into objects, or trust placed in a client-declared content type alone.
- Dependencies: a new or upgraded package without a stated reason (the PR template asks for it), or a lockfile not updated with the manifest or ignored by the install step.
