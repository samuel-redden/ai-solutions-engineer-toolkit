---
id: code-generation/implement-from-spec
version: 1
task_type: code-generation
tested_against:
  - { model: claude-opus-4-7, result: "not yet benchmarked — add eval set" }
status: draft
---

## Rationale

Unconstrained "write code that does X" produces code that works in isolation
but doesn't match the surrounding codebase — wrong error-handling style, wrong
naming, invented dependencies. This prompt pins the constraints that matter:
match existing conventions, no new dependencies without flagging them, and
state assumptions instead of silently guessing.

The "state assumptions" instruction is the highest-value line. A model that
guesses silently produces subtly wrong code; one that surfaces its assumptions
lets the engineer correct course before reviewing 200 lines.

## Failure modes

- **Phantom dependencies** — the model imports a library that isn't in the
  project. The explicit "no new dependencies without flagging" line counters
  this; still verify imports against the manifest.
- **Over-engineering** — asked for a function, the model delivers a framework.
  Constrain scope: "only what the spec requires."
- **Silent assumptions** — covered by the assumptions instruction, but review
  the assumptions list before the code.
- **Stale APIs** — the model may use a deprecated API. Always run the result.

## Prompt

```
Implement the following specification.

Specification:
{spec}

Existing code for context and conventions:
{context_code}

Requirements:
- Match the conventions of the context code: naming, error handling, typing,
  comment density.
- Use only dependencies already present. If the task genuinely needs a new
  one, stop and say so instead of importing it.
- Implement only what the spec requires — no speculative extensibility.
- Before the code, list any assumptions you made where the spec was ambiguous.
- After the code, note anything you could not verify and that should be tested.
```

## Changelog

- v1: initial draft.
