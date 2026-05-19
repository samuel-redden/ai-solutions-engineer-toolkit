# Security review response — <Client> / <System>

> A pre-built response to the questions a client security team asks about an
> AI deployment. Fill in the specifics; the structure and most answers
> generalize across engagements. Maps to the templates in `/security/`.

- **System:** <name>
- **Prepared by:** Samuel Redden
- **Date:** <YYYY-MM-DD>

## 1. Data flow

> Where does data go? Include the architecture diagram. Name every trust
> boundary and every third party in scope.

- User data path: <...>
- Third parties in the trust boundary: <model provider(s), embedding API,
  vector DB SaaS>
- Data residency: <region(s); whether data leaves the client's cloud>

## 2. Data handling at the model provider

- **Training:** <provider> does not train on API data under <the agreement /
  the enterprise terms / Bedrock / Vertex>. <Cite it.>
- **Retention:** <provider retention policy / zero-retention option if used>.
- **PII:** PII is detected and redacted before any provider call —
  see `lib/guardrails/pii_detection`.

## 3. Secrets

- API keys are held in <secret manager>, never in code, images, or VCS.
- <Workload identity / IAM roles> used where the provider supports it.
- CI scans every commit for committed secrets (gitleaks).
- Rotation: <process and frequency>.

## 4. Network

- The inference workload runs with default-deny egress; it can reach only the
  model provider endpoints, over TLS. See `security/network-policies/`.
- Internal services (vector store, database) are reached over private
  networking.

## 5. Access control

- Authentication: <client IdP — Entra ID / Okta>.
- Authorization: role-based; enforced at the API boundary.
- Retrieval is permission-aware — users retrieve only documents they are
  entitled to. See `security/rbac/`.

## 6. Audit logging

- Every request logged: actor, hashed input/output, retrieved document ids,
  model version, cost. Append-only, shipped to <SIEM>, retained <N> days.
  See `security/audit-logging/`.

## 7. AI-specific threats

- **Prompt injection** — direct and indirect — screened
  (`lib/guardrails/prompt_injection`); retrieved content treated as untrusted;
  least-privilege tools. Residual risk acknowledged in the threat model.
- **Excessive agency** — agents have step budgets and minimal tool surfaces.
- **Cost-exhaustion DoS** — per-user rate limits, token caps, cost alerts.
- Full STRIDE analysis: `security/threat-models/stride-rag-system.md`.

## 8. Compliance

- Applicable regime: <SOC 2 / HIPAA / GDPR / ...>.
- <How the system supports it; what is the client's responsibility.>

## 9. Open items / residual risk

> List honestly. A review response that claims zero residual risk is not
> believed. Name each residual risk and its compensating control.
