# Advisory: OWASP Top 10 CI/CD Security Risks, DevSecOps scans, and OWASP SAMM

Everything in this file only **proposes** improvements. Their observations go in the report section "Đề xuất (advisory)" with severity Info, and never block a change on their own. Exception: if an observation is also a concrete defect under Top 10:2025 (for example a real secret committed in `.gitlab-ci.yml` or a Dockerfile, which is A04 or A02), report it as a finding.

Limits: do not run pipelines, push images, change runners, CI variables, registry or protected-branch settings, or call the Git host's API to verify. Changes to CI or permission configuration are a separate Task and PR ([git-workflow.md](../../../rules/git-workflow.md), rule 7) unless a finding requires them.

## Top 10 CI/CD Security Risks

Source: <https://owasp.org/www-project-top-10-ci-cd-security-risks/>. Look at the CI file (`.gitlab-ci.yml` in the two bases), `Dockerfile`, `.npmrc`, lockfiles, and `lib/` (vendored packages) in the repo; the Git host's project settings are outside the checkout, so ask the owner rather than assume.

| Risk | What to look at here | Top 10:2025 |
|---|---|---|
| CICD-SEC-1 Insufficient Flow Control Mechanisms | Can code reach `develop`, `release/*`, a tag, or a production image without review? Jobs that build and push on every push to a protected branch; who may create tags. | A08 |
| CICD-SEC-2 Inadequate Identity and Access Management | Who can push, run pipelines, and edit CI variables; shared or stale accounts. Ask the owner. | A01 / A07 |
| CICD-SEC-3 Dependency Chain Abuse | `npm ci` or `yarn install --frozen-lockfile` vs. a plain install; scoped registry in `.npmrc` (dependency confusion on `@aisoft/*`); vendored packages in `lib/`; two lockfiles in one repo. | A03 |
| CICD-SEC-4 Poisoned Pipeline Execution | Can a branch or MR change `.gitlab-ci.yml` or a script that then runs with protected variables or on a protected runner? | A08 |
| CICD-SEC-5 Insufficient PBAC (Pipeline-Based Access Controls) | Runners shared across environments (`develop` vs. `release` tags); `CI_JOB_TOKEN` scope; privileged `docker:dind`. | A01 / A02 |
| CICD-SEC-6 Insufficient Credential Hygiene | Secrets in the repo or in `example.env`; `docker login -p` on the command line instead of `--password-stdin`; secrets as build args instead of BuildKit `--secret`; a token left in an image layer (an `.npmrc` with a literal token copied into the final stage); variables not masked or protected. | A04 / A02 |
| CICD-SEC-7 Insecure System Configuration | Base images without a digest pin; containers running as root; packages installed without versions; dind privileges. | A02 |
| CICD-SEC-8 Ungoverned Usage of 3rd Party Services | Remote `include:` templates, external integrations, service tokens (push, error reporting, registry) with broad scope. | A03 |
| CICD-SEC-9 Improper Artifact Integrity Validation | Deploying mutable tags (`latest`, branch slug) instead of a digest; no image signing or provenance; source maps uploaded or served. | A08 |
| CICD-SEC-10 Insufficient Logging and Visibility | Who changed CI variables or settings, pipeline and registry audit logs, retention. Ask the owner. | A09 |

Observed in the two bases (`aisoft-backend` `12e39182`, `base-web` `594c47c7`; re-verify in the repo you review): both CI files log in with `docker login -u ... -p $CI_REGISTRY_PASSWORD` instead of `--password-stdin` and push a mutable `latest` tag; the BE build passes the npm token as a BuildKit secret (`--secret id=npm_token`) and installs with `npm ci`; the FE Dockerfile runs a plain `yarn install`, and its CI uses `docker:24-dind`.

## DevSecOps scans

A scan is evidence for what it exercised: a clean run does not prove the code is safe, and a hit is a lead to confirm in the code before it becomes a finding. Proposing a scan is advisory; adding it to `.gitlab-ci.yml` is a separate Task unless a finding requires it.

| Scan | Catches | When | Gate to propose | Maps to |
|---|---|---|---|---|
| SAST (source) | Injection sinks, `eval`, unsafe regex, weak crypto calls, disabled TLS verification | Every MR, on the diff; a full run on a schedule | Block new High/Critical after triage; a false positive is suppressed in code with a reason | A05, A04, A01; SAMM Security Testing |
| SCA (dependencies) | Known-vulnerable, unmaintained, or unexpected-registry packages; licenses; an SBOM | Every MR that changes a manifest or lockfile, plus a scheduled run on `develop` | Block a newly added vulnerable package that has a fix; existing ones follow the documented remediation time frames (15.1.1 [L1], 15.2.1 [L1]); one SBOM per image (15.1.2 [L2]) | A03; CICD-SEC-3 |
| Secret scanning | Keys, tokens, passwords in commits, history, `example.env`, Dockerfiles, CI files | Pre-commit hook on developer machines, every MR, and one full-history scan | Block; a leaked secret is rotated, not only deleted from the file (13.3.1 [L2]) | A04 / A02; CICD-SEC-6 |
| Container image scanning | OS and runtime CVEs in the base image and final layers, root user, secrets left in a layer | After the build, before the push; a scheduled rescan of deployed tags | Block Critical with a fix in a newer base image; pin base images by digest | A02, A03; CICD-SEC-7 |
| IaC scanning | `Dockerfile`, `docker-compose.yml`, Nginx, and Kubernetes or Helm config: privileged containers, published ports, no resource limits, secrets in env | Every MR that touches those files | Warn first, then block on agreed rules | A02; CICD-SEC-7 |
| DAST | Runtime misconfiguration (headers, CORS, exposed Swagger, error leakage) and some injection | Against a disposable or team-owned test environment, on a schedule or before a release | Report; never against production or a shared environment without the owner's written authorization | A02, A05; API8 |
| Penetration test | Business logic, chained access-control flaws, what scanners miss | Before a major release or yearly, by a qualified tester with a written scope | Results go to the security owner, who assigns finding codes | All |

- **Tools.** GitLab's built-in security scanning (SAST, Secret Detection, Dependency Scanning, Container Scanning, IaC Scanning, DAST) or open-source equivalents (Semgrep, gitleaks, OSV-Scanner or `npm audit`, Trivy or Grype, Checkov or KICS, ZAP). What GitLab offers, and whether results appear in the MR widget and vulnerability report, depends on its tier and version. The tier does not change any code fix and does not block a proposal: when it is unknown, propose the open-source tools, which run as plain CI jobs on any tier and publish their report as an artifact. A proposal names the job, the stage, the gate, and who triages the results.
- **Running a scan during a task.** Only when the user approves, on the local checkout, and read-only (no `--fix`, no `npm audit fix`). `npm audit` and OSV-Scanner send the dependency list to an outside service, and image scanners download a vulnerability database; say so when asking. Never upload source code or findings to a hosted scanner. Record the command, tool version, and result as [validation-evidence.md](../../../rules/validation-evidence.md) requires; never run DAST or any active scan against a shared or production environment.

Neither base CI file contains a SAST, secret detection, dependency, container, or IaC scanning job. Check a repo with `grep -ciE 'sast|secret[-_ ]detection|dependency[-_ ]scanning|container[-_ ]scanning|trivy|gitleaks|semgrep|npm audit|yarn audit|sonar' <repo>/.gitlab-ci.yml`; a remote `include:` may add jobs the grep does not show.

## SAMM v2

Source: <https://owaspsamm.org/model/>. When a finding's root cause is a process gap rather than one line of code (the same defect copied into many repos, no dependency policy, no security tests), add one recommendation naming the SAMM practice. Do not score maturity; that needs the team.

| Business function | Practice | Typical recommendation here |
|---|---|---|
| Governance | Strategy and Metrics | Track findings by code, severity, and time to fix across repos |
| Governance | Policy and Compliance | Adopt ASVS 5.0.0 L2 as the requirement baseline; set remediation time frames for vulnerable components (ASVS 15.1.1) |
| Governance | Education and Guidance | Keep these skills and cheat sheet links as the team's secure-coding guide |
| Design | Threat Assessment | Threat-model new sensitive flows (payment, registration, approval) before building |
| Design | Security Requirements | Put the ASVS requirement IDs into task acceptance criteria |
| Design | Security Architecture | Fix shared defects once in the base and propagate, instead of patching every derived repo separately |
| Implementation | Secure Build | Install from lockfile, dependency scanning in CI, pinned base images, an SBOM per image |
| Implementation | Secure Deployment | Secrets from a secrets store, deploy by digest, environment-specific config (Swagger, CORS) |
| Implementation | Defect Management | One finding code per defect with owner and due date, linked to its fix PR |
| Verification | Architecture Assessment | Review guard chains and service boundaries against ASVS V8 and V13 |
| Verification | Requirements-driven Testing | A regression test per finding; an authorization test matrix (role × action × owner) |
| Verification | Security Testing | SAST and dependency scans in CI; DAST only against a disposable environment |
| Operations | Incident Management | A path for reporting and handling a security incident |
| Operations | Environment Management | Patch base images and runtimes; harden Nginx and container settings |
| Operations | Operational Management | Retire unused services, old API versions, and data past retention |
