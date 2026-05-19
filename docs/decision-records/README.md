# Architecture Decision Records

ADRs capture *why* a non-obvious choice was made — the context a future reader
(including future-you) would otherwise have to reverse-engineer.

## When to write one

When you make a decision that someone could reasonably question later:
a framework choice, an abstraction boundary, a build-vs-buy call, a security
trade-off. Not for routine choices with an obvious answer.

## How

1. Copy `0000-template.md` to `NNNN-kebab-title.md` with the next number.
2. Fill in context, decision, consequences, alternatives. Keep it short.
3. ADRs are immutable once accepted. To change a decision, write a new ADR and
   mark the old one `superseded by ADR-NNNN`.

## Index

- [ADR-0001](./0001-provider-abstraction-layer.md) — provider abstraction layer.
