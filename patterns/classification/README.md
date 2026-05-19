# Classification & routing

Label text against a fixed set, then dispatch on the label.

## Run it

```bash
python patterns/classification/main.py
```

## The rules

- **Constrain the labels.** Put the exact allowed set in the prompt; ask for
  the label *only*. Never a free-text "what category is this?"
- **Guard the boundary.** Validate the model's answer against the label set
  and fall back to a safe default (`other`) — models drift off-list.
- **`temperature=0.0`, tiny `max_tokens`.** It's a label, not an essay.

## When an LLM is the wrong tool

| Situation                              | Better tool |
|----------------------------------------|-------------|
| Millions of items/day, latency-critical| Fine-tuned small classifier |
| Stable label set, lots of examples     | Embedding similarity to label centroids |
| Labels change weekly, nuanced inputs   | LLM (this pattern) |

## Known failure modes

- **Off-list labels** — handled here by the validation fallback.
- **Ambiguous multi-label inputs** — a message that is both billing *and*
  technical. If real, switch to multi-label output and route to both.
- **Label-set drift** — as categories grow, descriptions overlap and accuracy
  drops. Re-run the eval set whenever the label set changes.
