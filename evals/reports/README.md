# Reports

Historical eval results. Every `run_suite` call writes a timestamped JSON
report here: `<suite>-<YYYYMMDDThhmmss>.json`.

## Why keep them

Comparison over time is the whole point of an eval framework:

- **Prompt edits** — did v3 of a prompt actually beat v2? Diff two reports.
- **Model upgrades** — did moving Opus 4.6 → 4.7 help, hurt, or wash out?
- **Regression detection** — a provider silently changes a model; your
  pass-rate drops; the report shows it before a client does.

## Structure

Each report file:

```json
{
  "summary": { "suite": "...", "pass_rate": 0.0, "mean_scores": {}, ... },
  "results": [ { "case_id": "...", "actual": "...", "scores": {}, ... } ]
}
```

## Note on version control

Summary reports are committed — they're small and the history is the value.
Raw per-run dumps go in `evals/reports/raw/`, which `.gitignore` excludes.
Keep this directory's committed contents to summaries.
