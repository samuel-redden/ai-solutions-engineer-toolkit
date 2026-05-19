"""Multi-agent — an orchestrator delegating to specialist agents.

When one agent's instructions sprawl across too many concerns, quality drops:
the prompt gets long, tool choice gets noisy, and behavior gets hard to test.
Splitting into specialists with narrow remits — each its own system prompt and
its own (small) tool set — restores focus.

Topology here is **orchestrator + specialists**:

    orchestrator  — routes the task to the right specialist, then composes
    researcher    — gathers facts
    writer        — turns facts into a polished deliverable

This is deliberately not a free-for-all of agents messaging each other. That
is hard to debug and easy to make loop. A supervised tree — one orchestrator,
leaf specialists — is the pattern that survives contact with production.

Runnable standalone: `python patterns/agents/multi-agent/main.py`.
"""

from __future__ import annotations

from dataclasses import dataclass

from dotenv import load_dotenv

from lib.observability import CostTracker
from lib.providers import Message, Role, get_provider

load_dotenv()


@dataclass
class Agent:
    """A specialist: a name, a narrow system prompt, and nothing else."""

    name: str
    system: str

    def respond(self, prompt: str, llm, tracker: CostTracker) -> str:
        resp = llm.complete(
            [Message(Role.USER, prompt)],
            system=self.system,
            temperature=0.3,
            max_tokens=500,
        )
        tracker.record(resp.usage, resp.model, resp.provider, label=f"agent:{self.name}")
        return resp.text


RESEARCHER = Agent(
    name="researcher",
    system=("You are a research specialist. Given a topic, produce a concise, "
            "factual bullet list of the key points. No prose, no preamble."),
)

WRITER = Agent(
    name="writer",
    system=("You are a writing specialist. Given a bullet list of facts, write "
            "a single tight, client-ready paragraph. Do not invent facts."),
)


def orchestrate(task: str) -> str:
    """Run the pipeline: researcher gathers, writer composes."""
    llm = get_provider()
    tracker = CostTracker(session_id="multi-agent")

    # Hop 1: the researcher gathers raw facts.
    facts = RESEARCHER.respond(f"Topic: {task}", llm, tracker)
    print(f"[researcher]\n{facts}\n")

    # Hop 2: the writer turns those facts into the deliverable.
    deliverable = WRITER.respond(f"Facts:\n{facts}", llm, tracker)
    print(f"[writer]\n{deliverable}\n")

    print(f"[cost] {tracker.summary()}")
    return deliverable


def main() -> None:
    task = "the security benefits of running AI inference inside a VPC"
    print(f"Task: {task}\n")
    orchestrate(task)


if __name__ == "__main__":
    main()
