# Audit logging

Compliance-ready logging for AI systems. An audit log answers, after the fact
and without re-running anything: **who asked what, what data the model saw,
what it returned, and what it cost.**

## What an AI audit event must capture

| Field            | Why it matters |
|------------------|----------------|
| `timestamp`      | Ordering, retention, incident timelines. |
| `actor`          | The user / service identity that made the request. |
| `session_id`     | Ties multi-turn interactions together. |
| `input_hash`     | Prove what was asked without storing raw (possibly sensitive) input. |
| `retrieved_ids`  | Which documents/chunks the model was given — the data-access record. |
| `model`          | Exact model + version; provider responses change over time. |
| `output_hash`    | Prove what was returned. |
| `tokens`, `cost` | Usage accounting and chargeback. |
| `decision`       | For agents: which tools were called, with what args. |
| `guardrail_flags`| Injection / PII / moderation hits. |

## Principles

- **Immutable and append-only.** Ship logs off the host (CloudWatch, a SIEM, a
  WORM bucket) so a compromised workload cannot rewrite its own trail.
- **Hash, don't store, sensitive payloads.** `input_hash` / `output_hash` prove
  *what happened* without making the audit log itself a PII liability. Store
  raw text only where the compliance regime explicitly requires it, and then
  with the same access controls as the source data.
- **Separate from application logs.** Audit logs have their own retention and
  their own, tighter access control.
- **Retention matches the regime.** SOC 2, HIPAA, and GDPR differ — set it per
  client. The Terraform reference uses 365 days as a placeholder.

## Implementation

`lib/observability/` produces the raw material — structured logs, traces, and
cost records. Audit logging is those streams, given a stricter destination and
retention policy. The `decision` and `retrieved_ids` fields come straight from
the tracing spans in `lib/observability/tracing.py`.

## Review answer

> "Every request is logged with actor, hashed input/output, the documents
> retrieved, the model version, and cost. Logs are append-only, shipped to a
> SIEM, retained for [N] days, and access-controlled separately from
> application logs."
