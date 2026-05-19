# Datasets

Golden datasets and test cases for the eval framework.

## Format

One JSONL file per dataset, one case per line:

```json
{"id": "unique-id", "input": "...", "expected": "...", "metadata": {}}
```

- `id` — stable and unique; reports key on it across runs.
- `input` — what gets passed to the system under test.
- `expected` — the reference output. For free-text tasks, a representative
  good answer; semantic / LLM-judge scorers compare against it.
- `metadata` — optional; e.g. `{"difficulty": "hard", "source": "client-X"}`.

## Building a good golden set

- **50+ cases minimum** for a number you'd quote a client. 10 tells you the
  harness runs; it does not tell you the system works.
- **Cover the edges.** Include the ambiguous, the multi-intent, the
  out-of-scope. `support-intent.jsonl` has an `other` case for exactly this.
- **Scrub it.** No client names, no real PII, no real credentials. Datasets
  are committed; treat them as public.
- **Freeze it.** Once a golden set is in use, changing cases breaks historical
  comparison. Add cases in a new file or a clearly versioned one.

## Current datasets

| File                    | Task                         | Cases |
|-------------------------|------------------------------|-------|
| `support-intent.jsonl`  | support-message classification | 10  |
