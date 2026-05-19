# System-prompt components

Reusable building blocks for system prompts. Compose these rather than writing
each engagement's system prompt from scratch — consistency here pays off in
predictable behavior and easier debugging.

## Components

Each file in this directory is one component. Common ones:

- **`grounded-answering.md`** — "answer only from provided context; if it's not
  there, say so." The backbone of any RAG system prompt.
- **`refusal-and-scope.md`** — defines what the assistant will and won't do,
  and how to decline gracefully.
- **`output-discipline.md`** — formatting and verbosity constraints.
- **`tone-professional.md`** — register for client-facing assistants.

## How to compose

Build a system prompt by concatenating components, most general first:

```
[role + scope]  +  [grounded-answering]  +  [output-discipline]  +  [tone]
```

Keep each component a few sentences. If a component grows past a paragraph it
is probably two components.

## Why split them out

- **Reuse** — the grounded-answering rule is identical across every RAG
  engagement. Write it once, get it right once.
- **A/B testing** — swap one component, hold the rest constant, measure with
  `evals/`. You learn which component caused a change.
- **Auditability** — a client security review can inspect each behavioral
  constraint independently.

> Start `grounded-answering.md` from the system prompt in
> `patterns/rag/basic-rag/main.py` — it is already a working version.
