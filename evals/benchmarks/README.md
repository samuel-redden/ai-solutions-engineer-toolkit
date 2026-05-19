# Benchmarks

Standard task benchmarks run across models — the data behind "which model
should we use?"

Where `evals/datasets/` tests a *specific* prompt or pipeline, benchmarks here
test *models* against standardized tasks so they can be compared apples-to-
apples. The numbers feed `benchmarks/` (repo root) and the model-comparison
notebooks.

## What belongs here

- A fixed task battery: extraction, classification, summarization, reasoning.
- Each run records model, date, and the harness version.
- Results compare quality **and** cost **and** latency together — a model
  that is 2% more accurate at 5x the cost is rarely the right call.

## How to run

Define a benchmark suite in `evals/framework/run.py` that holds the *prompt*
constant and varies the *model* (via `get_provider(model=...)`), then run it
for each candidate. Diff the reports in `evals/reports/`.

## Discipline

When a new model ships, run the benchmark battery before recommending it to
any client. "Newer" is not "better on your task" — prove it with numbers.
