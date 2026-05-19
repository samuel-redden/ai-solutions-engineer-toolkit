# Streamlit chat demo

A streaming chat UI you can stand up in front of a client in minutes.

## Run

```bash
pip install -e ".[demos]"
streamlit run demos/streamlit-chat/app.py
```

## What it demonstrates

- **Streaming** — tokens render as they arrive (`lib.utils.streaming`).
- **Provider switching** — the sidebar dropdown swaps Anthropic / OpenAI /
  Bedrock / Vertex with no code change (`lib.providers`).
- **Live cost** — the sidebar shows running session spend (`CostTracker`).
- **Conversation memory** — full history is kept in Streamlit session state.

## Adapting for a client

- Swap the bare history for `ConversationManager` (`patterns/conversation/`)
  to get bounded-cost long conversations.
- Drop in a RAG retrieval step before the model call to ground answers in the
  client's documents.
- Add `lib.guardrails` input/output checks before going past a demo.
