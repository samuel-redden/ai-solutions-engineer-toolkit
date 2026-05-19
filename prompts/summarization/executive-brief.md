---
id: summarization/executive-brief
version: 1
task_type: summarization
tested_against:
  - { model: claude-opus-4-7, result: "not yet benchmarked — add eval set" }
status: draft
---

## Rationale

Generic "summarize this" produces a shorter version of the document in the
document's own register — useless to a busy executive. This prompt forces a
specific shape: lead with the decision/implication, then support it. It also
caps length hard, because an "executive summary" that runs a page is not one.

The audience and the desired action are parameters, not assumptions — the same
source document briefs a CISO and a CFO very differently.

## Failure modes

- **Hedging** — the model qualifies every sentence ("it appears that...").
  The "state conclusions directly" instruction counters this; reinforce it if
  the source itself is hedged.
- **Detail smuggling** — the model obeys the sentence cap by writing very long
  sentences. Cap words, not just sentences, if this recurs.
- **Invented implications** — asked for "implications", the model may
  extrapolate beyond the source. Constrain it to implications supported by the
  text.

## Prompt

```
Write an executive brief of the document below for this audience: {audience}.

Structure:
1. One sentence stating the single most important takeaway.
2. Three to five bullet points supporting it.
3. One sentence naming the recommended next action, if the document supports
   one. If it does not, omit this line — do not invent an action.

Rules:
- No more than 120 words total.
- State conclusions directly. Do not hedge.
- Use only what the document supports. Do not extrapolate.

Document:
{document_text}
```

## Changelog

- v1: initial draft.
