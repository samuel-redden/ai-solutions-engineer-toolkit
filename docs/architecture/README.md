# Architecture

Reference architecture diagrams and the conventions for producing them.

## Contents

- `reference-rag-architecture.md` — the default production RAG architecture,
  with a component-to-code map.

## Conventions

- **Author in Mermaid** for anything that lives in the repo — it renders in
  Markdown, diffs cleanly in git, and never rots into a stale binary.
- **draw.io** for polished, client-facing versions. Commit the `.drawio`
  source next to any exported image; keep a Mermaid version too.
- Every architecture doc maps its boxes to the code that implements them, the
  way the reference architecture does. A diagram a client can't trace to
  running code is decoration.

## Add a new reference architecture when

A second engagement reuses the same shape — agent platform, document-
processing pipeline, classification service. Generalize it, map it to `lib/`
and `patterns/`, and add it here.
