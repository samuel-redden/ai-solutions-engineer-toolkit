# Threat models

STRIDE analyses for the AI architectures that recur across engagements. A
threat model done once, generalized, and kept ready is worth days in a client
security review.

## Files

- `stride-rag-system.md` — STRIDE analysis of a RAG architecture.

## How to use these

1. Start from the closest existing model.
2. Adjust the data-flow diagram to the client's actual architecture.
3. Re-walk each STRIDE category — the *threats* generalize, the *mitigations*
   and *residual risk* are client-specific.
4. Deliver it as part of the security documentation (see `docs/security/`).

## STRIDE, applied to AI systems

| Category               | The AI-specific shape it takes |
|------------------------|--------------------------------|
| **S**poofing           | Stolen API keys; impersonating a user to an agent. |
| **T**ampering          | Prompt injection; poisoning the document corpus or vector index. |
| **R**epudiation        | No audit trail of who asked what — cannot prove or disprove an action. |
| **I**nformation disclosure | Model leaks training data, system prompt, or other users' context; over-broad retrieval. |
| **D**enial of service  | Token-exhaustion / cost-exhaustion attacks; unbounded agent loops. |
| **E**levation of privilege | Injection escalates an agent's tool permissions; retrieval bypasses RBAC. |

## The threats unique to LLM systems

Beyond classic STRIDE, every AI threat model must address:

- **Prompt injection** — direct and indirect (via retrieved content / tool
  output). The highest-frequency AI-specific threat.
- **Excessive agency** — an agent with more tool power than its task needs.
- **Cost as an attack surface** — tokens cost money, so resource exhaustion is
  a financial DoS, not just an availability one.
- **The supply chain** — model providers, embedding APIs, and vector DB SaaS
  are all third parties in the trust boundary.

See OWASP's "Top 10 for LLM Applications" for the current consensus list;
these threat models map to it.
