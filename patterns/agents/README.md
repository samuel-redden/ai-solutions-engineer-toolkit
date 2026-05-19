# Agent patterns

Agentic workflows: the model decides *what to do*, not just what to say.

| Pattern           | Shape                                  | Reach for it when |
|-------------------|----------------------------------------|-------------------|
| `tool-use-basic/` | one tool round-trip                    | The model needs one external fact or action. |
| `react-loop/`     | reason → act → observe, iterated       | The task needs several steps and re-planning. |
| `multi-agent/`    | orchestrator + specialists             | One agent's remit has sprawled across concerns. |

Each `main.py` runs standalone with just a model key in `.env`.

## Rules that keep agents from becoming liabilities

1. **Always set a step budget.** An unbounded loop is an unbounded bill and a
   potential incident. `react-loop/` enforces one and fails loud when hit.
2. **Track cost per run.** Every pattern here wires `CostTracker`. "What does
   this agent cost per task?" must have a real answer before it ships.
3. **Least-privilege tools.** A bad plan is bounded by what the tools allow.
   Give an agent the narrowest tool surface that does the job.
4. **Treat tool output as untrusted.** A tool result or retrieved document can
   carry a prompt injection — see `lib/guardrails/prompt_injection`.
5. **Prefer supervised trees over free-form agent chatter.** One orchestrator
   delegating to leaf specialists is debuggable; a mesh of agents messaging
   each other is not.

## Known failure modes

- **Looping** — the agent calls the same tool with the same args forever.
  Mitigation: step budget + detect repeated identical calls.
- **Premature answer** — the agent answers before gathering enough. Mitigation:
  a system prompt that demands evidence before a final answer.
- **Tool-arg hallucination** — the model invents arguments. Mitigation: strict
  JSON Schema on tool params and validation before execution.
