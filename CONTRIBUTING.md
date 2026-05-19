# Contributing

This repo only stays valuable if the bar for adding to it stays high. A pattern
that is half-finished or client-specific is worse than no pattern at all —
it costs time to discover it doesn't work.

## The bar for a new pattern

Before adding anything to `patterns/`, it must:

1. **Run standalone.** A `main.py` that works with nothing but `.env` and
   `make install`. No hidden dependency on a client's data or infra.
2. **Be commented for a reader, not the author.** Assume the next person has
   never seen it and is under deadline pressure. Explain *why*, not *what*.
3. **Use the abstraction layer.** Import from `lib/providers/`, never a vendor
   SDK directly. If you need a provider feature the abstraction doesn't expose,
   extend the abstraction.
4. **Have a local `README.md`** covering: what problem it solves, when to reach
   for it, when *not* to, and known limitations.
5. **Ship with an eval** in `evals/` if the pattern produces gradeable output.

## The bar for a new prompt

Every prompt in `prompts/` carries, in its frontmatter or header:

- **Task type** and intended use.
- **Rationale** — why it's shaped this way.
- **Known failure modes** — what breaks it, observed in practice.
- **Tested against** — which models, which versions, what the results were.

A prompt with no failure-mode notes hasn't been used enough to belong here yet.

## The extraction discipline

This repo grows from real engagements. The workflow:

1. Solve the problem at the client (in the client's repo).
2. Ask: *would I solve this the same way next time?*
3. If yes — strip the client-specific names, data, and credentials, generalize
   the interface, and open a PR here.
4. If no — leave it. Not everything generalizes.

## Code standards

- Python 3.11+, type hints on public functions.
- `make lint` and `make test` pass before a PR.
- No secrets, no client names, no client data. Ever. `make lint` includes a
  secret scan but it is not a substitute for judgement.
- ADRs (`docs/decision-records/`) for any choice future-you would question.

## Adding a decision record

When you make a non-obvious architectural choice, write an ADR. Copy
`docs/decision-records/0000-template.md`, number it sequentially, and keep it
short — context, decision, consequences.
