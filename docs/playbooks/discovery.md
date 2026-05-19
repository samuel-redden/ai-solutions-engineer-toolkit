# Playbook — Discovery

The first phase of an engagement. Goal: understand the problem well enough to
scope a POC that will actually prove or disprove the idea.

## Outcomes

By the end of discovery you have:

- A written problem statement the client agrees with.
- A clear success metric — what "this works" means, numerically.
- A picture of the data: sources, volume, sensitivity, quality.
- The constraints: cloud, procurement, compliance, latency, budget.
- A go / no-go on a POC, and if go, a scoped POC plan.

## Questions to ask

**The problem**
- What does a person do today that you want the AI system to do or assist?
- What does success look like? How will you measure it?
- What is the cost of the system being wrong? (This sets the guardrail bar.)

**The data**
- Where does the data live? (Maps to `lib/loaders/`.)
- How much of it, and how fast does it change?
- How sensitive is it? PII, PHI, regulated? (Sets the security posture.)
- Who is allowed to see what? (Drives `security/rbac/`.)

**The constraints**
- Which cloud? Any provider the data may *not* go to? (Drives the provider
  choice in `lib/providers/`.)
- Compliance regime — SOC 2, HIPAA, GDPR? (Drives `security/`.)
- Latency and volume expectations? (Drives the deployment target.)
- Budget — and is there an existing spend ceiling?

## Red flags

- **No success metric.** If the client can't say how they'll measure success,
  the POC has no finish line. Resolve this before scoping.
- **"Just make it like ChatGPT."** Translate vague asks into a concrete task
  type — RAG, extraction, classification, agent.
- **Data isn't ready.** If the data is scattered, dirty, or access-blocked,
  that *is* the first phase of work — name it.

## Deliverable

A short discovery memo: problem statement, success metric, data summary,
constraints, recommended POC scope (or a reasoned no-go). Use the SOW template
in `docs/client-templates/` to turn a go into an engagement.
