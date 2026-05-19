---
id: classification/support-intent
version: 1
task_type: classification
tested_against:
  - { model: claude-haiku-4-5, result: "not yet benchmarked — add eval set" }
status: draft
---

## Rationale

Classification prompts drift when the label set is described loosely. This
prompt pins three things: the exact allowed labels, a one-line definition of
each (so boundary cases resolve consistently), and a single-word output
constraint. The definitions are doing the real work — without them the model
applies its own intuition and two similar messages get split.

A small fast model (Haiku) is the right default here; classification rarely
needs a frontier model, and support volume makes latency and cost matter.

## Failure modes

- **Off-list output** — rare with this prompt, but always validate the result
  against the label set in code and fall back to `other`.
- **Genuinely multi-intent messages** — "I was double-charged and also can't
  log in" is both `billing` and `account`. If frequent, switch to multi-label.
- **Label-set growth** — past ~8 labels, definitions overlap and accuracy
  drops. Re-run the eval set whenever a label is added.

## Prompt

```
Classify the customer support message into exactly one category.

Categories:
- billing: invoices, charges, refunds, payment methods, pricing.
- technical: bugs, errors, outages, how-to and configuration questions.
- account: login, password, profile, permissions, account closure.
- other: anything that does not clearly fit the categories above.

Respond with the category name only — one word, lowercase, nothing else.

Message:
{message}
```

## Changelog

- v1: initial draft.
