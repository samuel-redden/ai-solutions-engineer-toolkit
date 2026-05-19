# Structured extraction

Unstructured text → typed, schema-validated data.

## The pattern

1. **Schema is the contract.** A Pydantic model defines fields and types.
2. **Schema goes in the prompt.** The model is told the exact target shape.
3. **Validate, then retry.** Parse against the schema; on failure, feed the
   validation errors back for one corrective attempt.

## Run it

```bash
python patterns/extraction/main.py
```

## Why the retry loop matters

Models occasionally miss a field or return `"3"` where you wanted `3`. Without
the loop, that's a hard failure. With it — handing the model its own output
plus the specific validation errors — most cases self-correct on attempt two.
Budget one retry; if it still fails, that's a real problem worth surfacing.

## Notes

- **JSON mode / tool-calling** — some providers offer a native structured-
  output mode that guarantees parseable JSON. Use it when available; this
  pattern's parse-and-validate step is still needed for *semantic* validity
  (right values, not just well-formed).
- **`temperature=0.0`** — extraction is not creative. Always.

## Known failure modes

- **Hallucinated fields** — the model fills a missing value with a plausible
  guess. Mitigation: make optional fields explicitly nullable and instruct the
  model to use `null` when absent.
- **Long documents** — fields late in a long document get missed. Mitigation:
  extract section by section, or retrieve the relevant span first.
- **Ambiguous dates/numbers** — "3/4/26" is ambiguous. Pin the format in the
  field description, as `Invoice.invoice_date` does.
