"""Multi-turn conversation — memory and context management.

A chatbot is easy until the conversation gets long. Then two problems hit at
once: the history outgrows the context window, and even within the window a
huge history is slow and expensive.

The standard answer is a **sliding window with a rolling summary**:

  - Keep the last N turns verbatim — recent context must stay exact.
  - When older turns fall out of the window, fold them into a running summary
    that rides along as a system-prompt addendum.

So the model always sees: [system + summary of old turns] + [recent N turns].
The conversation can run indefinitely at bounded cost.

`ConversationManager` below is lifted straight into the FastAPI and Slack-bot
demos — this is the production memory primitive, not a toy.

Runnable standalone: `python patterns/conversation/main.py`.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from dotenv import load_dotenv

from lib.providers import Message, Role, get_provider

load_dotenv()


@dataclass
class ConversationManager:
    """Bounded-memory multi-turn conversation state.

    `window_turns` user+assistant pairs are kept verbatim; anything older is
    compressed into `_summary` before it scrolls off.
    """

    system_prompt: str
    window_turns: int = 6
    _history: list[Message] = field(default_factory=list)
    _summary: str = ""

    def _llm(self):
        return get_provider()

    def _effective_system(self) -> str:
        """System prompt plus the rolling summary of older turns."""
        if not self._summary:
            return self.system_prompt
        return f"{self.system_prompt}\n\nSummary of earlier conversation:\n{self._summary}"

    def _compress_overflow(self) -> None:
        """Fold turns beyond the window into the rolling summary."""
        # Keep the window measured in messages (2 per turn).
        keep = self.window_turns * 2
        if len(self._history) <= keep:
            return
        overflow, self._history = self._history[:-keep], self._history[-keep:]

        transcript = "\n".join(f"{m.role.value}: {m.content}" for m in overflow)
        resp = self._llm().complete(
            [Message(Role.USER,
                     f"Prior summary:\n{self._summary or '(none)'}\n\n"
                     f"New turns to fold in:\n{transcript}")],
            system="Maintain a running summary of a conversation. Be concise; "
                   "preserve facts, names, decisions, and open questions.",
            temperature=0.0,
            max_tokens=300,
        )
        self._summary = resp.text.strip()

    def send(self, user_text: str) -> str:
        """Add a user turn, get the assistant reply, manage memory."""
        self._history.append(Message(Role.USER, user_text))
        resp = self._llm().complete(
            self._history,
            system=self._effective_system(),
            temperature=0.7,
            max_tokens=400,
        )
        self._history.append(Message(Role.ASSISTANT, resp.text))
        self._compress_overflow()
        return resp.text

    @property
    def summary(self) -> str:
        return self._summary or "(nothing compressed yet)"


def main() -> None:
    convo = ConversationManager(
        system_prompt="You are a concise assistant for a security consultancy.",
        window_turns=2,  # tiny window so compression visibly kicks in
    )
    for turn in [
        "My name is Sam and I'm scoping a RAG project for a bank.",
        "The bank requires all data to stay in their AWS account.",
        "What inference option does that point to?",
        "What was the client's name and constraint again?",  # tests memory
    ]:
        print(f"User: {turn}")
        print(f"Bot:  {convo.send(turn)}\n")

    print(f"[rolling summary] {convo.summary}")


if __name__ == "__main__":
    main()
