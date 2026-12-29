# Service-to-service security

Open when a change touches an internal endpoint, a gRPC or TCP handler, a queue consumer, an internal HTTP client, a service credential, or TLS between services. Classify the caller's identity as `A07:2025` + `API2:2023`; an internal endpoint reachable as a user path as `A01:2025` + `API5:2023`; missing or unverified TLS as `A04:2025`; a missing or default key as `A02:2025`. Levels are in brackets; read the requirement text before citing it ([ASVS guide](../../owasp/references/asvs-5.md)).

## Principles

1. **No default trust in internal traffic.** A request from the gateway, another service, or the internal network is untrusted until the calling service's identity is verified, and its payload is validated like user input. A private IP, `localhost`, or "it came through the gateway" is not an identity (ASVS states this principle for admin interfaces in 8.4.2 [L3]).
2. **Each service enforces its own checks.** An API gateway, a reverse proxy, or the calling service may authenticate and rate limit, but the receiving service still verifies the token or service identity and runs its own function, object, and field checks (8.3.1 [L1]; `authorization` skill). Relying only on the gateway is a finding when the service port or path is reachable without passing through it.
3. **One identity per service, least privilege.** Each caller has its own credential: a client-credentials access token whose `aud` names the target service, a client certificate (mTLS), or at least a per-caller key, never one static key shared by every service (13.2.1 [L2] asks for individual service accounts, short-term tokens, or certificates instead of unchanging credentials such as API keys). Each credential reaches only the endpoints and data that caller needs (13.2.2 [L2]). No default or sample credentials (13.2.3 [L2]).
4. **Fail closed on every transport.** If the expected key, JWKS, or certificate is not configured, the guard rejects the request and startup should fail; a comparison like `undefined === undefined` must never allow a call. HTTP, gRPC, TCP, and queue entry points are all covered; a transport branch that returns `true` is open (16.5.3 [L2]).
5. **Compare secrets in constant time:** check the length, then use the platform's constant-time function (`crypto.timingSafeEqual` in Node.js). Never log the key, or the header or payload field that carries it.
6. **User context across services.** When service B acts for a user, it decides with that user's permissions: forward the user's access token (B verifies it, including `aud`) or use a token exchange, not a plain user ID or tenant header that any caller can set. A header that a proxy or BFF sets is stripped from the client request first (4.1.3 [L2]). Deciding on the originating user rather than the intermediary is 8.3.3 [L3]: a recommendation unless the owner raises the level.
7. **Encrypted and verified transport.** Internal HTTP, gRPC, cache, database, and broker connections use TLS with certificate validation and no fallback to plaintext (12.3.1, 12.3.2, 12.3.3 [L2]). Internal certificates are trusted only from the specific internal CA or pinned self-signed certificates (12.3.4 [L2]). Do not turn verification off (in Node.js, `rejectUnauthorized: false` or `NODE_TLS_REJECT_UNAUTHORIZED=0`); configure the CA instead.
8. **mTLS where it fits.** Prefer mTLS when the platform can issue and rotate certificates (a service mesh, the ingress, or an internal CA run by the infrastructure team); the service validates the client certificate before using its identity (12.1.3 [L2]). Strong intra-service authentication such as mTLS is 12.3.5 [L3], so propose it (Info) unless the owner raises the level; at L2 the floor is item 3 plus item 7. mTLS proves which service is calling, not which user, so item 6 still applies.
9. **Service credential lifecycle.** Keys, client secrets, and private keys come from the secret store or protected CI variables, never from source, sample env file defaults, image layers, or the frontend (13.3.1 [L2]); access to them follows least privilege (13.3.2 [L2]). Document which secrets exist and rotate them on a schedule and after any exposure (13.1.4, 13.3.4 [L3], recommendation). To rotate without downtime, accept the old and the new key for a short overlap.
10. **Network segmentation (infrastructure, advisory).** Internal routes, RPC ports, internal API docs, caches, and databases are not reachable from the public ingress, and outbound calls go only to allowlisted hosts (13.2.4, 13.2.5 [L2]). Code cannot prove this; ask the owner and report gaps as advisory, unless the code exposes it (for example a public route that forwards to an internal one). Segmentation lowers likelihood; it does not replace items 2 to 4.

## Checks in the repo

Skip the rows for transports the project does not use. Answer from the code of the repo under review; two repos built from the same template may differ:

| Where | Questions |
|---|---|
| The guard on internal HTTP endpoints | Does it reject when the expected key is not configured (item 4)? Is the comparison constant time (item 5)? Can it tell one caller from another (item 3)? |
| The same guard for gRPC and TCP contexts, and the transport settings | What does each transport branch return, and is the check on in every environment, including when its variable is not set (item 4)? |
| The internal HTTP client | Which key goes to each client, and what is sent when that client has no key of its own (item 3)? |
| TLS options of the database, cache, and HTTP clients | Is the certificate verified when TLS is on, including when the variable is not set (item 7)? |
| Routes under an internal path that accept a user token | Is a user token what the route needs, or a service credential? |

Example searches for a Node.js/NestJS repo; replace the terms for another stack:

```bash
grep -rnl -i -e "api-key" -e "apiKey" <be repo>/src
grep -rn -e "getType()" -e "switchToRpc()" <be repo>/src
grep -rn -e "rejectUnauthorized" -e "REJECT_UNAUTHORIZED" <be repo>/src
```

For NestJS microservices, how transports pass context is in the `be` skill's [microservice transports](../../be/references/microservice-transports.md).

## Tests

Use synthetic keys and certificates on local services only. Missing, wrong, and other-service credentials are rejected on every transport the handler serves. The guard rejects when the expected key is not configured. A valid caller succeeds. A forwarded user header without a verified token changes neither identity nor scope. A caller allowed on one endpoint is denied on another (least privilege). A client configured for TLS refuses a certificate from an untrusted CA.
