# Security baselines

This directory is the differentiator. Most AI engineers underweight security;
an AI engineer with a security background should not.

The contents here are **templates and patterns**, not a compliance product.
They give an engagement a defensible starting posture and a vocabulary for the
security review that any serious deployment will face.

## Contents

| Directory             | What it covers |
|-----------------------|----------------|
| `network-policies/`   | Egress controls for AI workloads — which destinations a model service may reach. |
| `secrets-management/` | Patterns for Vault, AWS Secrets Manager, Doppler — and a flat "no keys in code" rule. |
| `audit-logging/`      | Compliance-ready logging: who asked what, what the model saw, what it returned. |
| `rbac/`               | Role-based access to models and data. |
| `threat-models/`      | STRIDE analyses for the common AI architectures. |

## The security posture, in five rules

1. **No secret ever touches the repo.** `.env` is gitignored; CI scans every
   commit. Keys come from a secret manager at runtime.
2. **Least privilege everywhere.** Tool permissions, IAM roles, data-source
   scopes, vector-store access — all scoped to the minimum the task needs.
3. **Egress is controlled and known.** An AI workload reaches model APIs and
   nothing else. The allowed destination list is explicit and auditable.
4. **Everything is logged for audit.** Every request, every model interaction,
   every data access — immutable, retained per the client's regime.
5. **Untrusted input is treated as untrusted.** Retrieved documents and tool
   results can carry prompt injections. See `lib/guardrails/`.

## Why this wins engagements

When a client's security team reviews an AI deployment, the engineer who
already has threat models, egress policies, and audit-logging templates ready
closes faster — and at a higher rate — than the one improvising answers in
the review meeting.
