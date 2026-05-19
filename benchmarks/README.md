# Benchmarks

Reference performance data: latency, accuracy, and cost for standard tasks
across models. When a client asks "is this performance reasonable?", this is
where the real answer comes from.

## Directories

| Directory   | Holds |
|-------------|-------|
| `latency/`  | Time-to-first-token and total latency, by model and task. |
| `accuracy/` | Task accuracy / quality scores, by model. |
| `cost/`     | Cost per request / per 1k operations, by model. |

## Methodology

A benchmark number is only useful if it is reproducible. Every result records:

- **Model** — exact id and version (`claude-opus-4-7`, not "Claude").
- **Task** — which standard task, which dataset.
- **Date** — provider models change silently; a number has a shelf life.
- **Conditions** — region, prompt-caching on/off, batch vs. single, hardware
  for self-hosted models.

## How to reproduce

Benchmarks are produced by the eval framework, holding the prompt constant and
varying the model:

```bash
# Define a benchmark suite in evals/framework/run.py, then:
python -m evals.framework.run --suite <benchmark-suite>
```

The eval reports in `evals/reports/` are the raw source; the curated,
human-readable numbers land here.

## The discipline

- Re-run benchmarks when a new model ships — before recommending it.
- Never quote a single dimension. A model that is 2% more accurate at 5x the
  cost and 3x the latency is rarely the right answer. Quality, cost, and
  latency travel together.
- A benchmark with no date is not a benchmark.
