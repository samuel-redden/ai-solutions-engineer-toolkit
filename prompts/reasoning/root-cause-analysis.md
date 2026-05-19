---
id: reasoning/root-cause-analysis
version: 1
task_type: reasoning
tested_against:
  - { model: claude-opus-4-7, result: "not yet benchmarked — add eval set" }
status: draft
---

## Rationale

For analysis tasks, jumping to a conclusion is the failure. This prompt forces
the model to enumerate hypotheses *before* committing, and to separate
evidence from inference. The structure is borrowed from incident-review
practice: it surfaces alternatives the model would otherwise skip past.

Modern models do this reasoning internally; the value of the explicit
structure is an *auditable* trace — a client can follow why the conclusion was
reached, which matters for a deliverable.

## Failure modes

- **Anchoring** — the model fixates on the first hypothesis. The "list at
  least three" instruction is a deliberate counter; don't drop it.
- **Confident single cause** — real incidents are often multi-causal. The
  prompt explicitly allows contributing factors.
- **Evidence/inference blur** — without the separation instruction the model
  presents inferences as facts. Keep that instruction verbatim.

## Prompt

```
Analyze the root cause of the issue described below.

Work in this order — do not skip ahead:

1. Restate the observed problem in one sentence.
2. List at least three distinct candidate causes. For each, note what evidence
   would confirm or rule it out.
3. Evaluate each candidate against the evidence actually provided. Clearly
   mark what is stated evidence versus your inference.
4. State the most likely root cause, and any contributing factors. If the
   evidence is insufficient to decide, say so and name what is missing.

Issue:
{issue_description}
```

## Changelog

- v1: initial draft.
