# Template — new agent project

Starting point for an agentic / tool-use engagement.

## What to copy in

| Need              | Source |
|-------------------|--------|
| One tool round-trip | `patterns/agents/tool-use-basic/` |
| The iterated loop   | `patterns/agents/react-loop/` |
| Specialist topology | `patterns/agents/multi-agent/` |
| Provider calls      | `lib/providers/` |
| Tracing & cost      | `lib/observability/` |
| Guardrails          | `lib/guardrails/` |

## Build order

1. **Define the tools.** Each tool is a name, a description, and a strict JSON
   Schema. The tool set *is* the agent's capability and its blast radius.
2. **Start with `tool-use-basic`** — one round-trip. Confirm the model calls
   the right tool with the right args before adding the loop.
3. **Add the `react-loop`** only when the task genuinely needs iteration.
4. **Set a step budget** from day one. Non-negotiable.
5. **Split into specialists** (`multi-agent`) only if one agent's remit sprawls.

## Decisions to make early

- **Tool surface** — least privilege. What is the worst a bad plan can do? That
  is bounded by the tools, not the prompt.
- **Step budget** — what is the maximum acceptable cost per task?
- **Human-in-the-loop** — which tool actions require confirmation before
  execution? (Anything irreversible or outward-facing.)

## The rules

From `patterns/agents/README.md` — step budgets, cost tracking, least-privilege
tools, treat tool output as untrusted, prefer supervised trees. Re-read them
before shipping.
