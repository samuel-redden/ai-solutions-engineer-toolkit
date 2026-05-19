---
id: extraction/contract-key-terms
version: 1
task_type: extraction
tested_against:
  - { model: claude-opus-4-7, result: "not yet benchmarked — add eval set" }
status: draft
---

## Rationale

Extraction prompts fail in two predictable ways: the model invents a value for
a field that isn't present, and it returns prose around the JSON. This prompt
addresses both directly — an explicit `null` instruction for absent fields,
and a hard "JSON only" constraint. The schema is passed in rather than
described in English so there is one unambiguous contract.

`temperature=0.0` is assumed; extraction is never a creative task.

## Failure modes

- **Date ambiguity** — "3/4/26" extracts inconsistently. Always pin the output
  format (ISO 8601) and, if the source format is known, state it.
- **Multi-party contracts** — with 3+ parties the model sometimes merges them
  into one string. If common in the corpus, make `parties` an explicit array.
- **Renewal vs. initial term** — the model conflates them. The field
  descriptions must distinguish them explicitly.

## Prompt

```
You are extracting key terms from a legal contract.

Extract exactly the fields in this JSON Schema. Respond with a single JSON
object and nothing else — no markdown fence, no commentary.

For any field not present in the contract, use null. Do not guess or infer a
value that is not stated in the text.

Schema:
{schema_json}

Contract:
{contract_text}
```

## Changelog

- v1: initial draft. TODO: build the 50-contract eval set in
  `evals/datasets/contract-key-terms/` and record real `tested_against` numbers.
