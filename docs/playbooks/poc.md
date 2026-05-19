# Playbook — Proof of Concept

Goal: prove or disprove the idea fast, against the success metric set in
discovery. A POC is an experiment, not a small production system.

## Principles

- **Time-box it.** One to three weeks. A POC that runs longer has become a
  project without the planning of one.
- **Optimize for learning, not polish.** A Streamlit demo that answers the
  question beats a half-built production service that doesn't.
- **Measure against the discovery metric.** "It looks good" is not a result;
  an eval number is.

## Steps

1. **Scaffold.** `scripts/bootstrap-client-project.sh <client>` — a fresh
   project from `templates/new-client-engagement/`.
2. **Connect the data.** Use `lib/loaders/` for the real sources. Use a small
   real sample, not synthetic data — synthetic data hides the real problems.
3. **Build the smallest thing that tests the hypothesis.** Lift the matching
   pattern from `patterns/`. Resist scope creep.
4. **Build the eval set early.** A golden set in `evals/datasets/` from real
   examples. This is the POC's scoreboard — build it before tuning.
5. **Iterate against the eval.** Tune retrieval, prompts, model. Every change
   is justified by a number from `evals/`.
6. **Demo it.** A `demos/` scaffold turns the result into something the client
   can click.
7. **Report cost.** `CostTracker` gives the real per-request cost — extrapolate
   to the client's volume for the "what will this cost at scale" answer.

## The POC report

Deliver, in writing:

- The eval result against the discovery success metric — pass, fail, or
  partial, with the number.
- Projected cost at the client's stated scale.
- What worked, what didn't, what surprised you.
- A clear recommendation: productionize, iterate further, or stop.

## Common failure modes

- **Demo-data trap** — works on clean samples, falls over on real data.
  Mitigation: use real data from step 2.
- **No eval set** — "it feels better" with no number. Mitigation: step 4.
- **Scope creep** — the POC quietly becomes the product. Mitigation: time-box;
  the production hardening is a separate phase.
