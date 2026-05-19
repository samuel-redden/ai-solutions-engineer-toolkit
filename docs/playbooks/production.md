# Playbook — Production

Goal: take a POC that proved its value and make it something the client can
run, trust, and pass a security review on.

## What changes from POC to production

A POC answers "does this work?". Production answers "can this be operated
safely at scale?". The model and prompts may barely change; everything around
them does.

## The hardening checklist

### Reliability
- [ ] Retries with backoff on every provider call (`lib/utils/retry`).
- [ ] Graceful degradation — a provider outage returns a useful error, not a 500.
- [ ] Step budgets on every agent loop.
- [ ] Load tested at the expected peak.

### Security
- [ ] Secrets in a secret manager, not `.env` (`security/secrets-management/`).
- [ ] Egress controls in place (`security/network-policies/`).
- [ ] Audit logging wired and shipping off-host (`security/audit-logging/`).
- [ ] RBAC enforced at the API boundary (`security/rbac/`).
- [ ] Guardrails on input and output (`lib/guardrails/`).
- [ ] A threat model delivered (`security/threat-models/`).

### Observability
- [ ] Tracing on every request (`lib/observability/tracing`).
- [ ] Structured logs to the client's aggregator.
- [ ] Cost tracking with an alert threshold (`lib/observability/cost_tracking`).
- [ ] Dashboards for latency, error rate, and spend.

### Quality
- [ ] The eval suite runs in CI and gates deploys.
- [ ] A regression baseline captured (`evals/reports/`).
- [ ] A plan for re-evaluating on provider model updates.

### Operations
- [ ] Deployed from `deployments/` — reproducible, IaC where possible.
- [ ] CI/CD with secret scanning (`deployments/ci-cd/`).
- [ ] Runbooks written (`docs/` — incident response, rollback, key rotation).
- [ ] A named owner for the system after handover.

## Handover

Production isn't done at deploy — it's done at handover. The client's team
must be able to operate it: runbooks, an architecture doc, the threat model,
and a walk-through. Then do the extraction step — generalize anything reusable
back into this repo.
