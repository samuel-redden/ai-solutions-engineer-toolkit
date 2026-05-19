"""Classification and routing — label text, then act on the label.

Two jobs that share one mechanism:

  - **Classification** — assign text to one of a fixed label set (intent,
    sentiment, content category, priority).
  - **Routing** — use that label to dispatch to the right handler (a specialist
    prompt, a tool, a human queue).

The reliable way to do this with an LLM is *constrained* classification: give
the model the exact allowed labels, force a single-token-ish answer, and
reject anything off-list. A free-text "what category is this?" prompt will
invent labels and drift — don't.

For very high volume or latency-critical paths, a fine-tuned small classifier
or an embedding-similarity classifier beats an LLM call. Use the LLM when the
label set changes often or the inputs are nuanced.

Runnable standalone: `python patterns/classification/main.py`.
"""

from __future__ import annotations

from dotenv import load_dotenv

from lib.providers import Message, Role, get_provider

load_dotenv()

# The fixed label set. The model is never allowed to answer outside it.
LABELS = {
    "billing": "Questions about invoices, charges, refunds, payment methods.",
    "technical": "Bug reports, errors, outages, how-to questions.",
    "account": "Login, password, profile, permissions, account closure.",
    "other": "Anything that does not fit the categories above.",
}


def classify(text: str) -> str:
    """Return exactly one label from LABELS for `text`."""
    llm = get_provider()
    label_block = "\n".join(f"- {name}: {desc}" for name, desc in LABELS.items())
    system = (
        "Classify the support message into exactly one category. "
        f"Allowed categories:\n{label_block}\n\n"
        "Respond with the category name only — one word, nothing else."
    )
    resp = llm.complete([Message(Role.USER, text)], system=system,
                        temperature=0.0, max_tokens=10)

    label = resp.text.strip().lower()
    # Guard the boundary: never trust the model to stay on-list.
    return label if label in LABELS else "other"


# --- Routing: each label maps to a handler --------------------------------
def route(text: str) -> str:
    """Classify, then dispatch to the matching handler."""
    handlers = {
        "billing": lambda t: "-> Billing queue (priority: normal)",
        "technical": lambda t: "-> Engineering triage (priority: high)",
        "account": lambda t: "-> Identity team",
        "other": lambda t: "-> General support inbox",
    }
    label = classify(text)
    return f"[{label}] {handlers[label](text)}"


def main() -> None:
    for message in [
        "I was charged twice for my March subscription.",
        "The dashboard returns a 500 error when I export a report.",
        "How do I reset my password?",
        "Do you have an office in Berlin?",
    ]:
        print(f"{message}\n  {route(message)}\n")


if __name__ == "__main__":
    main()
