# Pull Request

> The PR author fills this in before requesting review. If a required section (*) is missing, the reviewer returns the PR without reviewing the code. For a section that does not apply, write "Không" with a short reason; do not delete the section. PR creation procedure: [pr-create](../SKILL.md). Hard limits: [git-workflow rule](../../../rules/git-workflow.md).

## 1. Problem and goal (*)
- Task / Issue (`TASK-ID`):
- Related requirement / User Story / AC:
- Design reference (ADR, design):
- Development handoff package (link or paste; if the PR is by AI):
- Problem being solved (for a bug, how to reproduce):

## 2. Change type (*)
- [ ] Behavior change (feature / bug fix)
- [ ] Refactor only (external behavior unchanged)
- [ ] Other:

## 3. Impact (*)

| Item | Có/Không | Details |
|---|---|---|
| Data / schema / migration | | Tables, data volume, table locks, backward compatible with running code? |
| API / contract with callers | | Breaking change? |
| Job / background task / message / event | | Idempotent on rerun? |
| Cache | | Key, TTL, when invalidated |
| Configuration / environment variables | | Values set for every environment? |
| Authentication / authorization / sensitive data | | Data classification level |
| New dependency | | Reason |

## 4. Scope (*)
- In scope:
- Out of scope (deliberately not done):

## 5. Testing (*)
AI PR: reference the handoff package; do not copy it. PR by a person: fill in below.
- Tests added/changed, tagged with AC IDs:
- Commands run and results (passed / failed / skipped), or CI link:
- Manual testing / screenshots (if there is UI):

```text
```

## 6. Risk and rollout
- Risk level: Low / Medium / High
- Deploy order (code first or migration first), feature flag:
- Rollback method:
- Post-deploy monitoring (log, metric, alert):

## 7. What the reviewer should look at closely
AI PR: reference the handoff package. PR by a person: high-risk parts, tricky logic, deviations from the design.

## 8. PR author checklist
- [ ] I reread the diff myself; no out-of-scope files, debug code, or secrets.
- [ ] Build, lint, and tests ran; results are in section 5.
- [ ] Related documents are updated.
- [ ] PR size is reasonable; if large, the reason is stated (generated code, bulk rename) or it has been split.

## 9. Ghi nhận việc AI hỗ trợ (AI assistance disclosure, if AI was used)
- What the AI did:
- Files/areas the AI looked at:
- Known limitations:
- Verified by:
