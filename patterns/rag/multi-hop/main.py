"""Multi-hop RAG — decompose, retrieve per sub-question, synthesize.

Single-shot RAG fails on questions whose answer is spread across documents and
requires *chaining*: "Which vendor in our SOC 2 scope had the longest audit
period, and what was their exception count?" One retrieval can't surface all
the needed facts because the query embedding is a blurry average of several
distinct information needs.

Multi-hop fixes this in three steps:
  1. Decompose — the model breaks the question into atomic sub-questions.
  2. Retrieve  — run RAG independently for each sub-question.
  3. Synthesize— the model answers the original question from the union of
                 all retrieved evidence.

Runnable standalone: `python patterns/rag/multi-hop/main.py`.
"""

from __future__ import annotations

from dotenv import load_dotenv

from lib.guardrails import validate_json_output
from lib.providers import Message, Role, get_provider
from lib.retrieval.embedders import get_embedder
from lib.retrieval.stores import VectorRecord, get_store

load_dotenv()

CORPUS = {
    "vendor-acme": "Vendor Acme completed a SOC 2 Type II audit covering a "
                   "12-month period with 2 noted exceptions.",
    "vendor-globex": "Vendor Globex completed a SOC 2 Type II audit covering a "
                     "6-month period with 0 exceptions.",
    "policy": "Vendors with any audit exceptions require a remediation plan "
              "reviewed by the security team within 30 days.",
}


def decompose(llm, question: str) -> list[str]:
    """Ask the model to split a complex question into atomic sub-questions."""
    resp = llm.complete(
        [Message(Role.USER, f"Question: {question}")],
        system=(
            "Break the question into the minimal set of atomic sub-questions "
            "needed to answer it. Respond with a JSON array of strings only."
        ),
        temperature=0.0,
    )
    parsed = validate_json_output(resp.text)
    return parsed.value if parsed.ok and isinstance(parsed.value, list) else [question]


def retrieve(store, embedder, query: str, *, top_k: int = 2) -> list[str]:
    hits = store.query(embedder.embed_query(query), top_k=top_k)
    return [f"[{h.id}] {h.text}" for h in hits]


def main() -> None:
    embedder = get_embedder()
    store = get_store("chroma", collection="multihop-demo")
    store.upsert([
        VectorRecord(id=d, embedding=embedder.embed_query(t), text=t)
        for d, t in CORPUS.items()
    ])
    llm = get_provider()

    question = ("Which vendor in our SOC 2 scope had the longer audit period, "
                "and does that vendor need a remediation plan?")

    sub_questions = decompose(llm, question)
    print(f"Decomposed into {len(sub_questions)} hops:")
    for sq in sub_questions:
        print(f"  - {sq}")

    evidence: list[str] = []
    for sq in sub_questions:
        evidence.extend(retrieve(store, embedder, sq))
    evidence = list(dict.fromkeys(evidence))  # dedupe, preserve order

    context = "\n".join(evidence)
    resp = llm.complete(
        [Message(Role.USER, f"Evidence:\n{context}\n\nOriginal question: {question}")],
        system="Answer the original question using only the evidence. Cite source ids.",
        temperature=0.0,
    )
    print(f"\nSynthesized answer:\n{resp.text}")


if __name__ == "__main__":
    main()
