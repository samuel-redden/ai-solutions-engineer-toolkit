# Threat model — RAG system (STRIDE)

A reusable STRIDE analysis for a standard retrieval-augmented generation
deployment. Adapt the data-flow and residual-risk sections per engagement.

## System under analysis

```
User -> API service -> [guardrails] -> Retriever -> Vector store
                                    -> Model provider API
        Loaders -> Vector store  (ingestion path)
```

## Trust boundaries

1. User ↔ API service.
2. API service ↔ model provider (third party, public internet).
3. API service ↔ vector store (internal).
4. Ingestion (loaders) ↔ source systems (SharePoint, Confluence, S3).

## Threats and mitigations

### Spoofing
- **T:** Stolen model API key used to run up cost or exfiltrate prompts.
  **M:** Keys in a secret manager, rotated; prefer IAM/workload identity;
  egress allowlist limits blast radius.
- **T:** Unauthenticated caller hits the API.
  **M:** Auth at the API boundary, tied to the client IdP.

### Tampering
- **T:** Indirect prompt injection — a poisoned document in the corpus carries
  instructions that retrieval feeds to the model.
  **M:** Treat retrieved content as untrusted; `lib/guardrails/prompt_injection`
  screening; input/output separation; least-privilege tools.
- **T:** Corpus / index poisoning at ingestion.
  **M:** Trusted ingestion sources only; provenance in chunk metadata;
  review/approval before indexing external content.

### Repudiation
- **T:** No record of who asked what or what the model was shown.
  **M:** Audit logging per `security/audit-logging/` — actor, hashed I/O,
  retrieved chunk ids, immutable and shipped off-host.

### Information disclosure
- **T:** Over-broad retrieval returns documents the user isn't entitled to.
  **M:** Permission-aware retrieval — ACLs in chunk metadata, query-time filter
  from the caller's identity (`security/rbac/`).
- **T:** Model reveals its system prompt or another session's context.
  **M:** No secrets in the system prompt; per-session isolation; output
  screening.
- **T:** Sensitive data sent to a third-party model provider.
  **M:** PII redaction before the provider call (`lib/guardrails/pii_detection`);
  a provider with a no-training data agreement, or Bedrock/Vertex for residency.

### Denial of service
- **T:** Token/cost-exhaustion attack — expensive queries run up the bill.
  **M:** Per-user rate limits and a cost ceiling (`CostTracker` alert
  threshold); `max_tokens` caps; agent step budgets.

### Elevation of privilege
- **T:** Injection escalates an agent's effective permissions via its tools.
  **M:** Least-privilege tool design; tool-arg validation; the agent's
  authority bounded by the tool surface, not the prompt.

## Residual risk (fill in per engagement)

- Indirect prompt injection cannot be fully eliminated, only contained — note
  the residual risk and the compensating controls explicitly.
- [client-specific items]
