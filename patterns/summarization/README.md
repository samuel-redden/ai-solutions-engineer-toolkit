# Summarization

Strategies for summarizing documents — including ones larger than the context
window.

## Run it

```bash
python patterns/summarization/main.py
```

## Choosing a strategy

| Strategy     | How it works                              | Best for |
|--------------|-------------------------------------------|----------|
| single-call  | one prompt                                | Fits in context comfortably. |
| map-reduce   | summarize chunks, then summarize summaries| Independent material; parallelizable. |
| refine       | running summary updated chunk by chunk    | One document with a throughline. |
| hierarchical | map-reduce applied recursively            | Very large corpora (books, archives). |

## Trade-offs

- **map-reduce** loses cross-chunk connections at the map step — a fact that
  only matters in light of a later section may be dropped. It is parallelizable,
  so it's fast and scales without limit.
- **refine** preserves narrative flow but is sequential (no parallelism) and
  later chunks can crowd out earlier ones in the running summary.

## Known failure modes

- **Lossy reduce** — the final reduce step over-compresses and drops specifics.
  Mitigation: instruct the reduce step to preserve named entities and numbers.
- **Recency bias in refine** — the tail of the document dominates. Mitigation:
  instruct each refine step to keep earlier points unless contradicted.
- **Inconsistent granularity** — chunks summarized to wildly different lengths.
  Mitigation: a fixed length instruction at the map step.
