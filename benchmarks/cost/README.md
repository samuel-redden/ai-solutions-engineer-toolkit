# Cost benchmarks

Cost per request and per 1,000 operations, by model.

## What to record

| Field | Notes |
|-------|-------|
| model | exact id + version |
| task  | standard task id |
| avg_input_tokens / avg_output_tokens | the cost drivers |
| cost_per_request_usd | from `lib.observability.cost_tracking` |
| cost_per_1k_usd | the number clients extrapolate from |
| cache_enabled | prompt caching changes input cost ~10x — record it |
| date | provider pricing changes |

## Notes

- Cost is produced directly by `lib/observability/cost_tracking.py` — the
  `estimate_cost` function and the `PRICING` table are the source of truth.
- **Prompt caching matters.** For RAG and agent workloads with a stable prefix,
  caching can cut input cost by ~90%. Benchmark both with and without.
- The number a client cares about is **cost at their scale** — record per-1k
  so it multiplies cleanly.
- The `PRICING` table dates fast. Re-confirm against the provider's page
  before putting a cost number in a deliverable.
