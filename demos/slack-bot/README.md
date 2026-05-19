# Slack bot demo

A scaffold for an AI assistant that lives in Slack — a frequent client ask
because it meets users where they already are.

## Architecture

```
Slack event  ->  Slack Bolt app  ->  lib.providers / lib.retrieval  ->  reply
```

Use the [Slack Bolt for Python](https://slack.dev/bolt-python/) framework.
Two wiring modes:

- **Socket Mode** — no public URL needed; ideal for demos and internal tools.
- **Events API** — an HTTP endpoint Slack calls; pair with the FastAPI demo
  for production.

## Setup outline

1. Create a Slack app; add the bot scopes `app_mentions:read`, `chat:write`.
2. Enable Socket Mode; generate an app-level token.
3. Put `SLACK_BOT_TOKEN` and `SLACK_APP_TOKEN` in `.env`.
4. Implement `app.py`:
   - On `app_mention`, take the message text.
   - Maintain per-thread state with `ConversationManager`
     (`patterns/conversation/`) keyed by Slack `thread_ts`.
   - Run input through `lib.guardrails` before the model.
   - Reply in-thread; stream by editing the message if you want live tokens.

## Why it's a README, not code yet

The Slack wiring is boilerplate the Bolt docs cover well; the *reusable* parts
— provider calls, memory, guardrails — already live in `lib/` and
`patterns/conversation/`. Implement `app.py` against those on first use, then
generalize anything client-agnostic back into this scaffold.

## Production notes

- **Respond within 3 seconds** or Slack retries — ack immediately, then post
  the answer asynchronously.
- **Scope the bot** to specific channels; don't let it read everything.
- **Audit-log** every interaction via `lib/observability` — a bot in a
  workspace is a data-egress path security will ask about.
