"""ReAct loop — reason + act, iterated until the task is done.

`tool-use-basic` does one tool round-trip. A ReAct agent does *many*: it keeps
calling tools, observing results, and re-planning until it can answer — or
until a step budget stops it.

The loop:

    while not done and steps < budget:
        model thinks, then either:
          - calls a tool  -> execute it, append the result, continue
          - returns text  -> that's the final answer, stop

Three things make this safe instead of a runaway:
  - **A hard step budget.** An agent with no budget can loop forever and burn
    real money. This is non-negotiable in production.
  - **A cost tracker.** Every model call is recorded; the budget is visible.
  - **Least-privilege tools.** The agent can only do what its tools allow, so
    a bad plan is bounded by the tool surface.

Runnable standalone: `python patterns/agents/react-loop/main.py`.
"""

from __future__ import annotations

from dotenv import load_dotenv

from lib.observability import CostTracker
from lib.observability.tracing import trace
from lib.providers import Message, Role, ToolDefinition, get_provider

load_dotenv()

TOOLS = [
    ToolDefinition(
        name="search",
        description="Search an internal knowledge base for a term.",
        parameters={
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"],
        },
    ),
    ToolDefinition(
        name="calculator",
        description="Evaluate an arithmetic expression, e.g. '3 * (4 + 1)'.",
        parameters={
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
        },
    ),
]

KB = {
    "headcount": "The security team has 8 engineers.",
    "ratio": "Industry guidance suggests 1 security engineer per 10 developers.",
}


def search(query: str) -> str:
    for key, value in KB.items():
        if key in query.lower():
            return value
    return "No results."


def calculator(expression: str) -> str:
    # Tightly constrained eval — digits and arithmetic operators only.
    if not set(expression) <= set("0123456789+-*/(). "):
        return "Rejected: expression contains disallowed characters."
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))  # noqa: S307
    except Exception as exc:  # noqa: BLE001
        return f"Error: {exc}"


TOOL_IMPLS = {"search": search, "calculator": calculator}

SYSTEM = (
    "You are a research agent. Reason step by step. Use the tools to gather "
    "facts before answering. When you have enough information, give a final "
    "answer in plain text without calling a tool."
)


def run_agent(task: str, *, max_steps: int = 6) -> str:
    """Run the ReAct loop until the model answers or the step budget is hit."""
    llm = get_provider()
    tracker = CostTracker(session_id="react-loop")
    messages = [Message(Role.USER, task)]

    with trace("react-agent", task=task) as tr:
        for step in range(1, max_steps + 1):
            with tr.span(f"step-{step}"):
                resp = llm.complete(messages, system=SYSTEM, tools=TOOLS, temperature=0.0)
                tracker.record(resp.usage, resp.model, resp.provider, label=f"step-{step}")

                if not resp.requested_tools:
                    print(f"[cost] {tracker.summary()}")
                    return resp.text  # final answer

                messages.append(Message(Role.ASSISTANT, resp.text, tool_calls=resp.tool_calls))
                for call in resp.tool_calls:
                    result = TOOL_IMPLS[call.name](**call.arguments)
                    print(f"  step {step}: {call.name}({call.arguments}) -> {result!r}")
                    messages.append(Message(Role.TOOL, result,
                                            tool_call_id=call.id, name=call.name))

    # Budget exhausted — fail loud, never silently. A real system would alert.
    return f"[stopped] Step budget of {max_steps} exhausted without a final answer."


def main() -> None:
    task = ("If we follow industry guidance, how many developers can our "
            "current security team support? Show the math.")
    print(f"Task: {task}\n")
    print(f"\nResult: {run_agent(task)}")


if __name__ == "__main__":
    main()
