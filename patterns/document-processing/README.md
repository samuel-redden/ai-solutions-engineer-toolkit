# Document processing pipeline

A composable pipeline for the "stack of mixed documents" problem.

## The pipeline

```
load -> clean -> classify -> extract -> route
```

Each stage is a small pure function, independently testable. Keep the spine;
swap the extractor for the document types an engagement actually has.

## Run it

```bash
python patterns/document-processing/main.py
```

## Relationship to other patterns

This pattern *composes* others — `patterns/classification/` for the classify
stage, `patterns/extraction/` for extract — and pulls inputs from
`lib/loaders/`. It is the integration example: how the pieces fit together
into something a client can run over a real document corpus.

## Production notes

- **OCR routing** — `lib/loaders/pdf_loader` flags pages with no text layer
  (`needs_ocr`). Wire those to an OCR step before `clean`.
- **Idempotency** — give each document a stable id (content hash) so
  reprocessing doesn't duplicate downstream records.
- **Dead-letter queue** — documents that fail extraction should land in
  `manual-triage`, never be silently dropped. The `route` default does this.
- **Cost at scale** — the pipeline makes 2 model calls per document. At 10k
  docs that is a real number; `CostTracker` gives you the per-doc figure to
  multiply.

## Known failure modes

- **Misclassification cascades** — a wrong `doc_type` means the wrong
  extractor. Mitigation: an `other`/low-confidence path to human review.
- **Boilerplate bleed** — headers/footers not stripped pollute extraction.
  Mitigation: extend `clean()` per client document template.
