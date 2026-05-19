# Latency benchmarks

Time-to-first-token (TTFT) and total completion latency, by model and task.

## What to record

| Field | Notes |
|-------|-------|
| model | exact id + version |
| task  | standard task id |
| ttft_ms | time to first token — what a user feels in a streaming UI |
| total_ms | full completion time |
| p50 / p95 | always report a tail percentile, not just the mean |
| date, region | latency varies by both |

## Notes

- **TTFT is the UX number.** For a streaming chat UI, time-to-first-token
  matters more than total time. Report both.
- **p95, not just mean.** Provider latency has a long tail; the mean hides it.
- Self-hosted model latency is a function of hardware — record the GPU.

Store results as CSV or JSON here; the curated summary goes in the table above.
