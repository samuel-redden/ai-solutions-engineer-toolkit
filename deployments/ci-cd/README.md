# CI/CD templates

Reference pipelines. Copy into a client project and adapt.

## `github-actions-ci.yml`

Two jobs:

- **test** — lint (ruff), type check (mypy), unit tests. Runs on every PR.
- **security-scan** — secret scan (gitleaks) and dependency audit (pip-audit).

## Design choices worth keeping

- **Unit tests on every PR; integration tests are not.** Integration tests hit
  live providers, cost money, and need secrets. Run them on a schedule or a
  manual dispatch, not on every push.
- **Secret scanning is a hard fail.** On an engagement, a committed client
  credential is a security incident. `fetch-depth: 0` scans full history.
- **Dependency audit starts as report-only** (`|| true`), then tightens to a
  hard fail once the existing findings are triaged — otherwise the first run
  blocks everything.

## GitLab CI

The same three stages map directly to a `.gitlab-ci.yml` with `lint`, `test`,
and `security` stages. Add one here when an engagement needs it.
