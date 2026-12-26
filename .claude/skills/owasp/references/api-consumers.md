# Callers of a route (frontend and other services)

Open when reviewing an HTTP route, or when a mitigation changes who may call a route or what the caller sends or receives: adding a guard or a role, requiring a second factor or a captcha, moving lookup data out of the URL, removing response fields, adding a rate limit, or removing the route. Paths below are relative to a checkout derived from `aisoft-backend` or `base-web`.

## Principle

The control belongs in the backend. An attacker calls the API directly, so a hidden button, a frontend route `access`, or a form check stops nobody, and a frontend change alone never closes a backend finding. Read the callers for three reasons:

1. **The real business flow.** Who calls the route (anonymous or signed in), from which page, and which response fields the page uses. That decides the mitigation: put the route behind sign-in, or keep it public with the controls of [sensitive data, section 4](sensitive-data.md#4-public-endpoints-that-return-data-about-a-person).
2. **Do not break a working caller.** Tightening the backend without knowing its callers can break a live page on deploy.
3. **The frontend part of the fix.** What the calling page and its forms must change (sections 5 and 6), as its own task in the frontend repo. Reviewing an API therefore includes reviewing the frontend component that calls it, forms first.

## 1. Find the callers (read-only)

1. **Repos.** Search the frontend and backend repos declared in `project.yaml` (`be_repo`, `fe_repo`). A caller in a repo the project has not cloned (another team's frontend, a mobile app, a partner system) does not show up; ask for it.
2. **Base URL.** A `base-web` frontend takes each service address from `src/utils/ip.ts` ([data fetching](../../fe/references/data-fetching.md)). Find the variable for the service under review, then its uses.
3. **Path.** Grep the most specific static part of the route, without its parameters, because the code builds the URL from a template string (`/<resource>/${id}/<action>`): `grep -rn --include=*.ts --include=*.tsx --include=*.js --include=*.jsx -e "<static segment>" <fe repo>/src | grep -v node_modules`.
4. **Service function to page.** Follow the service function to its model and page (`grep -rln "<service file path>" <fe repo>/src`), then the page to its route in `config/routes.ts`.
5. **Signed in or anonymous.** A route with no `access` is still behind sign-in ([routing and access](../../fe/references/routing-access.md)); `layout: false` only removes the menu. A page opens without sign-in only when the auth boundary skips its path: in `base-web`-derived repos look for the skip list next to `unCheckPermissionPaths` (for example `unAuthPaths` in `src/components/OIDCBounder/constant.ts`). A frontend on another stack (for example a Next.js landing page) has no such list: check whether the call sends a user token; a call from a plain HTTP client with no token is anonymous. Verify in the repo you review.
6. **Other services.** Grep the backend repos for the route or the service name: the named clients in `src/modules/internal-http/`, gRPC or TCP clients ([microservice transports](../../be/references/microservice-transports.md), "Find both ends"). A service caller sends a service credential (checked by `GwGuard` on `@InternalController` routes), not a user token, so a new user guard breaks it.
7. **"No caller found" is a grep result, not proof.** A URL built dynamically, an uncloned repo, a mobile app, or a gateway rewrite does not appear in a grep. Ask the owner, who can read the gateway access logs. Do not query a shared or production system yourself.

## 2. Record the callers

They go into the **Thành phần FE** column and the finding blocks of the service report `docs/outputs/security/security-<service>.md` ([service report template](../templates/security-service-report.md)), and into the handover of a fix. While working, collect them in this form:

| Route | Caller (repo) | Call site | Page / route | Sign-in | Component / form | Response fields used |
|---|---|---|---|---|---|---|
| `<METHOD> <path>` | `<repo>` | `<file>:<line>` | `<page path>` | Signed in / anonymous (and why) | `<page or form component file>` | the fields the page reads |

Add one row per caller. When nothing matched, add a row "No caller found (grep)" with the command you ran.

## 3. Decide the mitigation from the callers

| What the callers show | Direction |
|---|---|
| Every caller is signed in | Put the route behind `@Authorization()` with the roles or permission it needs, and take the subject from the token, not from the request ([BE authentication](../../be/references/authentication.md)). A public variant of the same data is the finding (A01). |
| Anonymous callers with a real business need (applicants, external registrants, third parties verifying a document) | Keep it public and add the controls of [sensitive data, section 4](sensitive-data.md#4-public-endpoints-that-return-data-about-a-person): a server-generated lookup code plus a personal fact, an OTP for a full view or a change, a rate limit per IP and per key, a captcha, the same response for "not found" and "wrong facts", a masked response DTO. Payment routes also follow [finance](finance.md). |
| Both | Split them: a private route for signed-in users, and a public route that serves only what the anonymous flow needs, with the controls above. |
| No caller found | An inventory question (API9:2023): ask the owner. Propose removal only after the owner confirms the route is unused; removing a route is a contract change the owner decides. |
| The page uses fewer fields than the route returns | Return only the fields the callers need, through a response DTO (`v5.0.0-15.3.1`); fields that differ per caller need a field-level check (`v5.0.0-8.2.3`). |

## 4. Keep the callers working

- A mitigation that changes a contract (a new guard, header, or body field; `GET` to `POST`; a removed field or route) lists every caller from section 2 and says what each one must change. Tell the user before writing the backend change.
- Each caller's change is its own task in its own repo, with its own branch; the backend task does not edit a frontend repo.
- Release order is the owner's decision. Either the backend and the callers ship together, or the backend accepts the old and the new form during a transition. A transition keeps the weak path open, so it needs the owner's agreement and an end date, and the finding stays open until the old form is removed. AI does not choose to leave a page broken or to keep the weak path.
- The regression tests include the legitimate caller's request in its new form (the positive case).

## 5. Frontend checks on the calling pages

Open the calling component, not only the call site: the page, every form that submits to the route (section 6), and what the page does with the response. Each problem found is recorded on the route's row with the prefix `FE:` and becomes a frontend task in the caller's repo. It does not close the backend finding.

| Check | Why | Where |
|---|---|---|
| A public page shows personal or financial data in full | Masking only in the frontend leaks through the browser's network panel; the backend returns the masked view | `v5.0.0-15.3.1`; [sensitive data, section 5](sensitive-data.md#5-server-side-mechanism) |
| A lookup code, record code, or personal fact sits in the page URL or the API path or query | It leaks through history, the `Referer` header, and server and proxy logs; send it in a `POST` body, or exchange it for a short-lived token sent in a header | `v5.0.0-14.2.1` |
| API data rendered as HTML or used as a link (`dangerouslySetInnerHTML`, `href`, `window.open`, `src`) | Stored XSS from data an anonymous user submitted | A05; [UI utilities](../../fe/references/ui-utilities.md) (`sanitizeObject`, `src/utils/security.ts`) |
| A public form (registration, lookup, upload) has no captcha, or the page does not handle `429` | The backend captcha check and rate limit need the page to send the token and show the limit | A06, API6 |
| Validation only in the form (type, length, file type, file size) | Client checks are UX; the same rule must exist in the backend DTO or upload limits | [DTO validation](../../be/references/dto-validation.md) |
| A key, token, or internal host hard-coded in the frontend, or a session token in browser storage | Anyone who loads the page can read it | A02 / A04; [stack checks](owasp-in-this-stack.md#frontend) |

## 6. Forms that submit to the route

Forms are where untrusted input starts, so review each form that calls the route under review: its fields and rules, the payload it builds, and what it shows after submit. Every check below also needs the backend control; the form side alone only improves the experience.

| Check | Why | Where |
|---|---|---|
| The form rules (required, length, format, enum) match the backend DTO | A missing backend rule is a finding; a form rule stricter or looser than the DTO breaks the flow or hides the gap | `v5.0.0-2.2.1`; [UI utilities](../../fe/references/ui-utilities.md), [forms](../../fe/references/forms-tables.md), [DTO validation](../../be/references/dto-validation.md) |
| The payload carries fields the server must decide: price or amount, status, owner, role, partition, hidden or disabled inputs, or a spread of the loaded record (`{ ...record, ...values }`) | The backend must ignore or check them, or a caller sets them by editing the request (mass assignment) | `v5.0.0-15.3.3`; A01, API3; [finance](finance.md) for amounts |
| A public form (registration, lookup, upload, payment) has no captcha, no protection against double submit, or a message that tells "not found" from "wrong facts" | Automation and record enumeration; the backend rate limit and captcha check need the form to send the token and show `429` | `v5.0.0-2.4.1`; A06, API6 |
| File inputs | `accept` and a size check are UX; the backend checks size, extension, and content, and a public upload route is anonymous storage | `v5.0.0-5.2.1`, `v5.0.0-5.2.2`; [files](../../be/references/files-and-imports.md) |
| Secret or sensitive inputs (password, OTP, ID number, bank account) | Secrets use `type="password"` and OTP uses `autoComplete="one-time-code"`; the values are not written to the console, not kept in `localStorage`/`sessionStorage` drafts, and not sent in a `GET` query or a redirect URL | `v5.0.0-14.2.1`; ASVS 5.0.0 V14.3 |
| Values prefilled from the URL (`?ma=`, `?redirect=`) or rich text from an editor | Rendered without sanitizing, or followed as a redirect without an allowlist, they become XSS or an open redirect | A05; `v5.0.0-1.3.1`; `sanitizeObject`, `getSafeHref`, `openSafeUrl` ([UI utilities](../../fe/references/ui-utilities.md)) |
| A multi-step form (register, then pay or confirm) | The step order is enforced by the backend, not by the wizard; a caller can call the last step directly | `v5.0.0-2.3.1`; A06, API6 |
| The confirmation or result shown after submit | It shows only the masked view the backend returns, not the full personal data typed in or returned | `v5.0.0-15.3.1` |
