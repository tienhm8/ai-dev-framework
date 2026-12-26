# Code Review Checklist – Template

> One-page form to record results and evidence (Pass / Fail / N/A + link/location). It does not replace judgment in context. For the detailed aspects (code quality, security, performance) and the G4 condition (merge approval), see the project's standards.

## Correctness
- [ ] The change meets the User Story and Acceptance Criteria.
- [ ] The logic is correct on both the happy path and the failure path.
- [ ] Null, empty, boundary, and invalid input are handled.
- [ ] No existing behavior outside the intended scope is broken.

## Design & maintainability
- [ ] Follows the architecture and coding standards.
- [ ] Module responsibilities are clear; no unnecessary coupling.
- [ ] Names, structure, and abstractions are easy to understand.
- [ ] No unnecessary code or dependencies added.

## Reliability & performance
- [ ] Exceptions, timeouts, retries, and cancellation are handled appropriately.
- [ ] No obvious resource leak or concurrency issue.
- [ ] Queries/algorithms fit the expected data volume.

## Testing
- [ ] There are tests for the new behavior and related regressions.
- [ ] Tests cover important edge cases and failure paths.
- [ ] Tests have meaningful assertions and do not depend on order or randomness.
- [ ] Required CI/build/checks pass.

## Security & data
- [ ] Input is validated at the trust boundary.
- [ ] Authentication and authorization are checked in the right place: function, record, and field level (API5 / API1 / API3).
- [ ] Server-side limits exist where the change needs them: page size, body/upload size, rate limit on sensitive flows (API4 / API6).
- [ ] No secrets, PII, or sensitive information exposed.
- [ ] No obvious injection or unsafe deserialization.
- [ ] Logging does not record sensitive data.

## Compatibility & release
- [ ] API/schema is compatible or properly versioned.
- [ ] Migration has a safe plan and a rollback when needed.
- [ ] Config/environment changes are documented.
- [ ] G4 has a human reviewer's approval.
