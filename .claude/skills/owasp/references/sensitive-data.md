# Sensitive data: classification, masking, and who sees what

Open when a change or finding stores, returns, exports, logs, or looks up personal or financial data, and for every public endpoint that returns data about a person. Finance flows (fees, salary, payment, refund) also need [finance](finance.md).

Standards: `A01:2025` · `API3:2023` for fields returned to a caller who may not see them; `A04:2025` for storage without protection; `A09:2025` for data in logs. ASVS 5.0.0 V14 Data Protection (14.1 classification and protection levels, 14.2 general, 14.3 client side), 8.2.3 [L2] field-level access, 15.3.1 [L1] only the required fields returned, 14.2.1 [L1] no sensitive data in URLs, 16.2.5 [L2] sensitive data in logs. Read the V14 text before citing an exact ID ([ASVS guide](asvs-5.md)). Cheat sheets: User Privacy Protection, Cryptographic Storage, Logging, Mass Assignment, Bot Management and Anti-Automation.

Legal context (Vietnam): Luật Bảo vệ dữ liệu cá nhân 91/2025/QH15 and Nghị định 356/2025/NĐ-CP, both in force from 2026-01-01 (the decree replaces Nghị định 13/2023/NĐ-CP); PCI DSS for card data. The levels below are **security levels**, not the legal categories. The owner or legal team confirms the texts in force and how the levels map to "dữ liệu cá nhân cơ bản / nhạy cảm".

The levels, formats, and tables here are defaults. A project's own classification or an owner's decision wins; record it in the matrix (section 6).

## 1. Levels

| Level | Data | Default rule |
|---|---|---|
| **4: never returned** | Password and hash, OTP, access/refresh/ID token, client secret, private and signing keys, **full card number (PAN), CVV** | No API returns it, no log contains it. Card number: not stored; keep only the gateway token and the last 4 digits. |
| **3: high** | National ID (CCCD/CMND) and passport, bank account number, BHYT/BHXH number, personal tax code, salary/income/allowance, debt and balance, fee exemption, health, biometrics, precise location, policy status (hộ nghèo, chính sách), ethnicity, religion | **Masked by default.** Full value only with a business permission (section 3); each full view or export is audited. Encryption at rest proposed (section 5). |
| **2: personal** | Phone, personal email, date of birth, address and hometown, photo, evaluation results (grades, performance) | Full for the subject and for staff with a business need; masked for others; not returned by public endpoints. |
| **1: internal** | Full name, internal code (employee, customer, student), unit, position, work email | Any signed-in user; public only when the business publishes it. |

A field the classification does not list is level 2 until the owner says otherwise.

## 2. Masking formats

| Field | Masked form | Note |
|---|---|---|
| Phone | `091****678` (first 3, last 3) | |
| Email | `ng***@gmail.com` | Keep the domain |
| CCCD (12 digits) | `********6789` (last 4 only) | Do **not** keep the leading digits: 1–3 are the province, 4 the gender and century, 5–6 the birth year |
| Bank account | `****5678` + bank name | |
| Card number | `**** **** **** 1234` | PCI DSS sets the maximum that may be shown; last 4 only is always within it |
| BHYT, tax code | Last 4 | |
| Date of birth | `**/**/2003` | |
| Address | Province and district only | |
| **Amounts** (salary, debt) | **Never partially masked**: omit the field or return it in full | A partly hidden amount means nothing |
| Full name in a public list | `Nguyễn V. A.` or the code only | Only when the business must publish a list |

Masking happens in one shared helper per repo (`maskPhone`, `maskEmail`, `maskCccd`, `maskBankAccount`, `maskCard`, `maskDate`), with unit tests for short, empty, and malformed values (a value too short to mask is fully hidden, never returned as is).

## 3. Who sees what

| Caller | Level 3 | Level 2 | Note |
|---|---|---|---|
| **Subject** (the person the record is about) | Full | Full | "Click to reveal" with an audit entry is acceptable |
| **Delegate of the subject** (parent, guardian, authorized person; link verified) | Masked, except the fields the delegation is for | Full contact data | Only the subjects they are linked to |
| **Business staff** with the full-view permission, for records in their unit or partition | Full + audit | Full | Each function sees only its own fields: HR sees the national ID, accounting sees the bank account |
| **Other staff** (other unit, or no business need) | Omitted or masked | Masked | A general "staff" role never grants a full view: it covers every unit |
| **Other end users** | Omitted | Omitted or masked | A shared list needs name and code only |
| **Technical admin** | **Masked** | Masked | A technical role is not a business permission, unless the permission is granted |
| **Impersonation in progress** | Masked, including the impersonated user's own data | Masked | Audit who impersonated whom |
| **Public endpoint** | Omitted | Omitted or masked | Section 4 |
| **Another service** (internal call) | Only the fields the caller needs | Same | Never the whole record |

**Deciding "full view".** Use a permission on the resource (for example a scope `xem-nhay-cam`, and `xuat-nhay-cam` for exports), not a role. The same endpoint returns masked data to other callers, so check the permission in the service or serializer, not with a guard that answers 403. Add the attribute check as well: the record is in the caller's unit or partition (ABAC, `authorization` skill).

**Delegation and impersonation.** A guard that swaps the caller's identity for the subject's must keep the real caller; otherwise masking cannot tell the delegate from the subject, and the audit log records the wrong actor ([escalation checks, section 4](../../authorization/references/escalation-checks.md#4-delegated-and-impersonated-identity)).

## 4. Public endpoints that return data about a person

Decide in this order, per endpoint. Record the decision in the matrix (section 6); the owner confirms it.

1. **Does the caller have an account?** Data about a person who has an account is served **only** behind sign-in, with the subject taken from the token. A public variant of the same data is a finding. Public endpoints remain only for people without an account: applicants, external registrants, people whose account is closed, and third parties verifying a document.
2. **Lookup by the owner without an account** needs two factors that an attacker does not hold together:
   - a **lookup code** (mã tra cứu) generated by the server at registration: random from a CSPRNG (≥ 64 bits, or ≥ 10 characters from an unambiguous alphabet), not sequential, not derived from a record code, national ID, phone, or a date; sent only to the registered email or phone; stored hashed; revocable and re-issuable;
   - plus one personal fact (date of birth, or the last 4 digits of the national ID).

   A record code, registration number, national ID, phone, or email is **not a secret** on its own: it is sequential, structured, or widely known. The response is the masked view.
3. **Full view of level-3 data, or a change, from a public page** needs a one-time code (OTP) sent to the contact **already registered for that record**, never to an address given in the request. The OTP: 6 or more digits, single use, expires in 5 minutes, invalid after 5 wrong attempts, resend cooldown, rate limited per record and per IP (`authentication` skill, item 6). On success the server issues a short-lived lookup token (≤ 15 minutes, signed, bound to that one record, sent in a header, not the URL) that every following call checks. Each full view is logged.
4. **Third-party verification** (for example an employer checking a certificate): return only what the business publishes. Mask the date of birth; never return the national ID, phone, or address. Require the document number plus the name or date of birth.
5. **Every public endpoint:**
   - lookup facts travel in a `POST` body, not in the path or query (14.2.1);
   - captcha on the form;
   - rate limit per IP and per lookup key, counted in Redis, answering `429`;
   - the same response, with similar timing, for "not found" and "wrong facts";
   - no list or page endpoint, no wildcard, regex, or prefix search;
   - a response DTO with no internal `_id` and no extra fields;
   - download links use a random code with an expiry, or the lookup token;
   - every lookup is logged (record ID, IP, result) and a burst raises an alert ([logging and monitoring](logging-monitoring.md)).

## 5. Server-side mechanism

1. **Mask in the backend**, in the response DTO, serializer, or an interceptor that knows the caller. Masking in the frontend alone does nothing: the full value is visible in the browser's network panel.
2. **Masked by default.** A new sensitive field is masked until a rule allows it, so a forgotten declaration does not leak.
3. **"Click to reveal."** List and detail endpoints return masked values. A separate endpoint for one field of one record checks the permission and the record's scope, writes an audit entry, and is rate limited.
4. **Update trap.** The frontend receives `091****678` and sends it back on `PUT`. The masked value must never overwrite the stored one. Either reject or ignore values in a masked form, or move sensitive fields to their own update endpoint. Test it.
5. **Search** by national ID, phone, or bank account is exact match only (no regex, prefix, or `contains`), so digits cannot be guessed one by one. Do not sort by a level-3 field.
6. **The same masking applies to every other output:** Excel/PDF/Word export, printed forms, notifications and email, queue payloads, logs, error reporting (Sentry), Redis cache, and browser storage. An export with full values needs its own permission, a row cap, and an audit entry.
7. **Error messages do not leak** (not "CCCD đã được dùng bởi Nguyễn Văn A"; say that the value is already in use).
8. **Encryption at rest for level 3** (proposal, needs a migration and the `db-migration` skill): field-level encryption with a key from secrets management, plus an HMAC blind index for exact-match search. Report it as advisory unless the finding asks for it.
9. **Audit** each full view and each export: who, whose record, which field, when, from where. Never the value itself.

In the base (`aisoft-backend` `12e39182`), `maskSensitive` covers credential keys in the audit log only; there is no helper that masks personal data in responses. Check the repo before adding one.

## 6. Per service

What is sensitive and who may see it depends on each service, so the rules are fixed when a service is in scope, not in advance:

1. **Inventory.** Grep the entities and schemas of the repo for the field names below, assign a level, and list every endpoint (public or private, decorator, roles) and every other output that returns each field.
2. **Propose the matrix** from sections 1–4 in `docs/outputs/designs/du-lieu-nhay-cam-<service>.md` with the [template](../templates/sensitive-data-matrix.md).
3. **The owner confirms** who sees the full value and how public lookups are verified. An unconfirmed row gets a `Block` line, and its code waits.
4. **Implement and test** per the matrix.

```bash
grep -rliE '\b(cccd|cmnd|hoChieu|soDienThoai|phone|email|soTaiKhoan|nganHang|soThe|soBhyt|maSoThue|ngaySinh|diaChi|queQuan|danToc|tonGiao|sucKhoe|luong|soTien|congNo|mienGiam)\w*\s*[:?!]' <be repo>/src --include=*.entity.ts --include=*.schema.ts --include=*.model.ts
```

Add the project's own field names; a grep that finds nothing does not prove the service holds no personal data.

## 7. Tests

- One test per caller type in the matrix for each sensitive field: full, masked, or omitted as stated; at least two subjects, so another person's record is checked.
- The update trap: a `PUT` with the masked value leaves the stored value unchanged.
- Export and print use the same masking; a full export without the permission is denied.
- "Click to reveal" writes an audit entry without the value and hits the rate limit.
- Public lookup: a wrong second factor and an unknown code give the same response; the OTP expires, is single use, and locks after the attempt limit; the lookup token does not open another record.
- Logs captured during the tests contain no level 3 or 4 value.
