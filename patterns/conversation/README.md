# Multi-turn conversation

Memory and context management for conversations that run indefinitely.

## Run it

```bash
python patterns/conversation/main.py
```

## The pattern: sliding window + rolling summary

- Keep the last N turns **verbatim** — recent context must be exact.
- When older turns scroll off the window, **fold them into a running summary**
  carried as a system-prompt addendum.

The model always sees `[system + summary] + [recent N turns]`, so cost and
latency stay bounded no matter how long the conversation runs.

`ConversationManager` is the reusable primitive — the FastAPI and Slack-bot
demos import it directly.

## Tuning `window_turns`

- Too small → the model forgets things that just happened; the summary churns.
- Too large → cost and latency climb.
- Start at 6–10 turns; tune against real transcripts.

## Known failure modes

- **Lossy compression** — a detail the user assumed was remembered gets
  summarized away. Mitigation: instruct the summarizer to preserve names,
  numbers, decisions, and open questions explicitly.
- **Summary drift** — repeated re-summarization slowly distorts facts.
  Mitigation: always feed the *prior summary + new turns*, never summarize a
  summary of a summary blindly.
- **No durable store** — this keeps state in memory. For production, persist
  `_history` and `_summary` per session (Redis, a DB) so it survives restarts.
