# AI Solutions Engineering

> The codified version of an AI engagement playbook. Every reusable pattern,
> every hardened utility, every demo scaffold — extracted once, reused forever.

## Philosophy

The work repeats across engagements even when the domain doesn't. A contract
extraction pipeline for a law firm and an invoice extraction pipeline for a
manufacturer are 90% the same code. This repo is where that 90% lives.

The discipline: every time you solve a problem at a client, ask **"would I
solve this the same way next time?"** If yes, generalize it, strip the
client-specific bits, and add it here. After a year of disciplined extraction,
time-to-value on new engagements drops from weeks to days.

## What's in here

| Directory      | Purpose |
|----------------|---------|
| `patterns/`    | Runnable reference implementations — RAG, agents, extraction, classification, summarization, conversation, document processing. |
| `prompts/`     | Versioned prompt library with rationale, failure modes, and tested-model notes. |
| `lib/`         | Core reusable code: provider abstraction, retrieval, loaders, guardrails, observability, utils. |
| `evals/`       | Evaluation harness — scorers, datasets, benchmarks, historical reports. |
| `deployments/` | Reference deployments: Docker, Kubernetes, serverless, Terraform, CI/CD. |
| `demos/`       | POC scaffolds — Streamlit chat, Gradio RAG, FastAPI service, Slack bot. |
| `security/`    | The differentiator: egress controls, secrets, audit logging, RBAC, threat models. |
| `benchmarks/`  | Reference latency / accuracy / cost numbers across models. |
| `notebooks/`   | Exploration and prototyping — kept deliberately separate from production code. |
| `templates/`   | Project starter templates, including a full client-engagement scaffold. |
| `scripts/`     | Operational utilities — env setup, client bootstrap, eval runs, cost estimates. |
| `docs/`        | Architecture diagrams, playbooks, ADRs, client templates, security write-ups. |

## Quick start

```bash
# 1. Set up the dev environment (Python 3.11+)
make install

# 2. Copy the env template and fill in keys
cp .env.example .env

# 3. Run a pattern standalone
python patterns/rag/basic-rag/main.py

# 4. Run the eval suite
make eval

# 5. Launch a demo
make demo
```

See the [Makefile](./Makefile) for the full command list.

## How to use this repo on an engagement

1. **Discovery** — pull the relevant playbook from `docs/playbooks/`.
2. **POC** — scaffold from `templates/new-client-engagement/` via
   `scripts/bootstrap-client-project.sh`, then lift the patterns you need.
3. **Production** — harden with `lib/guardrails/`, wire up `lib/observability/`,
   deploy from `deployments/`.
4. **Extraction** — after the engagement, generalize anything reusable back
   into this repo. That last step is the whole point.

## Conventions

- Python 3.11+. Dependencies pinned in `pyproject.toml`.
- Every pattern is runnable standalone with a `main.py` and a local `README.md`.
- No secrets in code. Everything flows through `.env` (see `.env.example`).
- The provider abstraction (`lib/providers/`) means application code never
  imports a vendor SDK directly.

See [CONTRIBUTING.md](./CONTRIBUTING.md) for the bar a new pattern has to clear.
