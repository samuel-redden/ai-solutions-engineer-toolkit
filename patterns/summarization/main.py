"""Summarization — including documents larger than the context window.

A single-call summary works until the document doesn't fit in the context
window (or fits but is so large the model loses the thread). Then you need a
strategy. This file shows two:

  - **map-reduce** — split into chunks, summarize each ("map"), then summarize
    the summaries ("reduce"). Parallelizable, scales to any length. Weakness:
    cross-chunk connections can be lost at the map step.

  - **refine** — summarize the first chunk, then walk the rest, each time
    updating the running summary with the new chunk. Preserves narrative flow
    better. Weakness: sequential (no parallelism) and later chunks can dominate.

Rule of thumb: map-reduce for independent material (a folder of reports);
refine for a single document with a throughline (a contract, a transcript).

Runnable standalone: `python patterns/summarization/main.py`.
"""

from __future__ import annotations

from dotenv import load_dotenv

from lib.providers import Message, Role, get_provider
from lib.retrieval.chunkers import chunk_recursive

load_dotenv()

# A stand-in long document. Real input comes from lib.loaders.*
DOCUMENT = ("Cloud cost overruns usually trace to three causes. " * 15
            + "First, idle resources left running. " * 15
            + "Second, oversized instances chosen for peak load. " * 15
            + "Third, egress fees that nobody modelled up front. " * 15)


def _summarize(llm, text: str, instruction: str) -> str:
    resp = llm.complete(
        [Message(Role.USER, f"{instruction}\n\n{text}")],
        system="You are a precise summarizer. Be faithful and concise.",
        temperature=0.0,
        max_tokens=300,
    )
    return resp.text.strip()


def map_reduce_summary(text: str, *, chunk_tokens: int = 200) -> str:
    """Summarize each chunk, then summarize the summaries."""
    llm = get_provider()
    chunks = chunk_recursive(text, max_tokens=chunk_tokens)
    print(f"map-reduce: {len(chunks)} chunks")

    partials = [_summarize(llm, c.text, "Summarize this section in 1-2 sentences:")
                for c in chunks]
    combined = "\n".join(f"- {p}" for p in partials)
    return _summarize(llm, combined, "Combine these section summaries into one paragraph:")


def refine_summary(text: str, *, chunk_tokens: int = 200) -> str:
    """Build the summary incrementally, refining it chunk by chunk."""
    llm = get_provider()
    chunks = chunk_recursive(text, max_tokens=chunk_tokens)
    print(f"refine: {len(chunks)} chunks")

    summary = _summarize(llm, chunks[0].text, "Summarize this:")
    for chunk in chunks[1:]:
        summary = _summarize(
            llm,
            f"Existing summary:\n{summary}\n\nNew section:\n{chunk.text}",
            "Update the existing summary to incorporate the new section:",
        )
    return summary


def main() -> None:
    print("=== map-reduce ===")
    print(map_reduce_summary(DOCUMENT), "\n")
    print("=== refine ===")
    print(refine_summary(DOCUMENT))


if __name__ == "__main__":
    main()
