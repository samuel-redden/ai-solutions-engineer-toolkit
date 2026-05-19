# Tests

Tests for the `lib/` code and the eval framework.

## Layout

| Directory      | Contents |
|----------------|----------|
| `unit/`        | Fast, no network, no credentials. Run on every change and in CI. |
| `integration/` | Hit live providers. Cost money, need `.env`. Marked `integration`. |
| `fixtures/`    | Shared test data. |

## Running

```bash
make test        # unit only — fast, the default
make test-int    # integration — needs .env with real keys
pytest tests/unit/test_guardrails.py -q   # one file
```

## Conventions

- **Unit tests never touch the network.** If a function needs a provider, the
  test belongs in `integration/`. This keeps `make test` fast and runnable in
  a bare checkout with no keys.
- **Integration tests are marked** `@pytest.mark.integration` and skip cleanly
  when the relevant key is absent — a partial `.env` is not a failure.
- CI runs `unit/` on every PR; `integration/` runs on a schedule (it costs
  money and needs secrets). See `deployments/ci-cd/`.

## What is covered

The unit suite covers the pure-logic core: guardrails, chunkers, cost
estimation, scorers, and the eval harness. That is the code most likely to be
lifted into a client project, so it is the code most worth a regression net.
