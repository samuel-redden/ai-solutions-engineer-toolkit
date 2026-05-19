# Next.js frontend demo

A scaffold for a polished web frontend — for when a client demo needs to look
like a product, not a Streamlit app.

## Architecture

```
Next.js app  ->  /api proxy route  ->  FastAPI service (demos/fastapi-service)
```

The Python backend stays the source of truth. The Next.js layer is **UI only**
and never holds a provider API key — all model calls go through the FastAPI
service, which keeps secrets server-side and centralizes guardrails, cost
tracking, and tracing.

## Suggested stack

- Next.js (App Router) + TypeScript.
- The Vercel AI SDK (`ai` package) for streaming chat UI primitives.
- Tailwind for styling.

## Setup outline

1. `npx create-next-app@latest` inside this directory.
2. Add a route handler at `app/api/chat/route.ts` that proxies to the FastAPI
   `/query` endpoint — never call a model provider directly from the browser.
3. Build the chat UI with the AI SDK's `useChat` hook against `/api/chat`.
4. Set `BACKEND_URL` in `.env.local` pointing at the FastAPI service.

## Why a README, not code

This directory holds JavaScript/TypeScript; `create-next-app` scaffolds it
better than a checked-in skeleton would, and a stale `node_modules`-era
skeleton rots fast. The architectural decision worth recording — **frontend
calls your backend, never the provider** — is the content above.

## The rule

The browser never sees a provider key. Every model call is server-side, behind
the FastAPI service, so guardrails and cost tracking can't be bypassed.
