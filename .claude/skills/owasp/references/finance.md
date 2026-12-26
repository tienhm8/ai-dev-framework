# Finance: fees, salary, payment, and refunds

Open with [sensitive data](sensitive-data.md) when a change or finding touches fees, invoices and debt, exemptions, salary and income, payment gateways (VNPay, MoMo, bank bill APIs), or refunds.

Standards: `A01:2025` · `API1/API3:2023` for who sees amounts; `A06:2025` · `API6:2023` for flows worth abusing; `A08:2025` · `API10:2023` for gateway callbacks. ASVS 5.0.0: 2.3.1 [L1] step order, 2.3.2 [L2] business limits, 2.4.1 [L2] anti-automation, 8.2.2 [L1] and 8.2.3 [L2] record and field access, V14 data protection, 16.3 security events. Cheat sheets: Third Party Payment Gateway Integration, Transaction Authorization, Webhook Security, Business Logic Security, User Privacy Protection.

## 1. Who sees amounts (default; the owner adjusts it per service)

| Data | Full | Status only (paid or unpaid, no amount) | Not returned |
|---|---|---|---|
| A payer's fee, debt, exemption | The payer; a delegate whose link is verified; finance staff with the permission, for their assigned scope | Staff who only need to know whether it is paid | Other payers, other staff, a technical admin without the permission |
| An employee's salary, income, allowances, personal income tax | The employee; HR and finance staff with the permission | — | The unit head by default, a technical admin, other staff |
| Aggregated reports (no person identifiable) | Management with the report permission | — | — |
| Bank account of a payee | Finance staff who make the transfer; masked `****5678` for everyone else | — | — |
| Card data | Last 4 digits only; the full number is never stored | — | — |

An amount is shown in full or not at all ([masking formats](sensitive-data.md#2-masking-formats)).

## 2. Payment flows

1. **The server computes the amount** from the items, prices, and exemptions it holds. It never accepts an amount, a unit price, or a discount from the client, and checks the order belongs to the caller (or to the person they are a verified delegate of).
2. **Gateway callbacks** (IPN, webhook, bank `pay-bill`):
   - verify the signature or checksum with the merchant secret before trusting any field;
   - check that the amount and currency equal the order's;
   - make the callback idempotent per transaction (a replay does not pay twice);
   - accept only the allowed state change (pending → paid, never paid → pending);
   - log the result without the secret or the raw bank data;
   - an exception does not mark the order paid (fail closed).
3. **The return URL is not proof of payment.** Only the server-to-server callback, or a query to the gateway, changes the state.
4. **Merchant secrets** (`secretKey`, `hashSecret`, `accessKey`) live in secrets management or encrypted config, are never returned by any API, and are not editable without an admin permission and an audit entry. A gateway config stored in a table is easy to leak: check the routes a controller factory generates for it (list, page, export, import), not only the handwritten ones.
5. **Bank bill APIs** authenticate the bank: checksum or signature with a per-bank secret, plus an IP allowlist or mTLS where the bank supports it; rate limited; the bill lookup returns only the amount and a masked name, not the payer's personal data.
6. **Creating a payment URL** requires a signed-in caller (or the public lookup token from [sensitive data, section 4](sensitive-data.md#4-public-endpoints-that-return-data-about-a-person)) and is rate limited per caller.

## 3. Changes to money

- **Maker–checker:** whoever creates an exemption, refund, debt adjustment, or salary change cannot approve it. Approval is a separate endpoint with its own permission and a state check (`authorization` skill, item 7).
- **Audit every change of an amount:** who, which record, value before and after, reason, approver. A failed audit write blocks the change or is retried until it succeeds; it is never silently dropped (A09 row of the [OWASP map](owasp-in-this-stack.md)).
- **Refund declaration** (a bank account entered by the payer): require a signed-in caller, or the OTP flow for public use. Mask the account in every response. Changing the account after submission needs re-verification.
- **Exports** of debt, fee, or salary lists need their own permission, a row cap, masked bank accounts, and an audit entry.

## 4. Tests

- The amount sent by the client is ignored; the server's amount is charged.
- A callback with a bad signature, a wrong amount, or a replayed transaction changes nothing; a valid one pays once.
- Each caller type in section 1 sees the full amount, the status only, or nothing, for two payers or employees.
- The maker cannot approve their own request.
- No route, including generated list and export routes, returns a merchant secret.

Use the gateway's sandbox or a stub with synthetic keys; never a live merchant account.
