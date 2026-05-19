# Template — new extraction pipeline

Starting point for a structured-extraction engagement: documents in, typed
validated data out.

## What to copy in

| Need                | Source |
|---------------------|--------|
| The extraction loop | `patterns/extraction/` |
| Document handling   | `patterns/document-processing/` |
| Loaders             | `lib/loaders/` |
| Output validation   | `lib/guardrails/output_validation` |
| Batch processing    | `deployments/docker/worker/` |

## Build order

1. **Define the schema.** A Pydantic model for the target data. This is the
   contract — get the client to sign off on the fields.
2. **Build the golden set** (`evals/datasets/`) — real documents with
   hand-verified expected output. Extraction is exactly measurable; use that.
3. **Get `patterns/extraction/` working** on a few documents, with the
   validate-and-retry loop.
4. **Add document loading** (`lib/loaders/`) and the `clean` stage from
   `patterns/document-processing/`.
5. **Measure field-level accuracy** against the golden set. Tune.
6. **Scale out** with the `worker` image for the full corpus.

## Decisions to make early

- **Schema granularity** — too coarse loses information, too fine multiplies
  failure points. Match the downstream system's needs.
- **Missing-value policy** — explicit `null`, never a guess. State it in the
  schema field descriptions.
- **Human review threshold** — below what confidence does a document go to a
  person? Extraction is rarely 100%; design the exception path.
