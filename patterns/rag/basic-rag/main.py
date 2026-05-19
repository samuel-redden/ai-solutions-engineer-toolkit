"""Basic RAG — retrieval-augmented generation, end to end.

The minimum viable RAG loop, built entirely on `lib/`:

    ingest:  documents -> chunk -> embed -> store
    query:   question -> embed -> retrieve top-k -> stuff into prompt -> answer

Runnable standalone: `python patterns/rag/basic-rag/main.py`. It uses an
in-script corpus and a local Chroma store, so it needs only an embedding key
and a model key in `.env` — nothing else.

What this pattern is for: a first POC, a baseline to measure against. What it
is NOT for: production. It has no reranking, no hybrid search, no citations
beyond source strings, no handling of "the answer isn't in the documents."
Reach for `hybrid-search/` and `multi-hop/` once the baseline shows its limits.
"""

from __future__ import annotations

from dotenv import load_dotenv

from lib.observability import CostTracker
from lib.providers import Message, Role, get_provider
from lib.retrieval.chunkers import chunk_recursive
from lib.retrieval.embedders import get_embedder
from lib.retrieval.stores import SearchResult, VectorRecord, get_store

load_dotenv()

# A tiny in-script corpus stands in for "the client's documents" so the
# pattern runs with zero setup. Swap for lib.loaders.* in a real engagement.
CORPUS = {
    "soc2": (
        "SOC 2 is an auditing standard from the AICPA. A SOC 2 report evaluates "
        "a service organization against five Trust Services Criteria: security, "
        "availability, processing integrity, confidentiality, and privacy. A "
        "Type I report assesses control design at a point in time; a Type II "
        "report assesses operating effectiveness over a period, typically 3-12 "
        "months."
    ),
    "rag": (
        "Retrieval-augmented generation grounds a language model in external "
        "data retrieved at query time. It reduces hallucination and lets the "
        "model answer questions about private or recent information without "
        "retraining. Retrieval quality is the dominant factor in RAG accuracy."
    ),
    "prompt-injection": (
        "Prompt injection is an attack where untrusted input overrides a "
        "model's instructions. In RAG systems the untrusted input can be a "
        "retrieved document, making it a data-poisoning vector. Mitigations "
        "include input/output separation and least-privilege tool access."
    ),
}

SYSTEM_PROMPT = (
    "You answer strictly from the provided context. If the context does not "
    "contain the answer, say so plainly — do not guess. Cite the source id of "
    "each passage you use, in square brackets."
)


def ingest(store, embedder) -> None:
    """Chunk, embed, and upsert the corpus into the vector store."""
    records: list[VectorRecord] = []
    for doc_id, text in CORPUS.items():
        for chunk in chunk_recursive(text, max_tokens=128, metadata={"doc_id": doc_id}):
            embedding = embedder.embed_query(chunk.text)
            records.append(VectorRecord(
                id=f"{doc_id}-{chunk.index}",
                embedding=embedding,
                text=chunk.text,
                metadata={"doc_id": doc_id},
            ))
    store.upsert(records)
    print(f"Ingested {len(records)} chunks from {len(CORPUS)} documents.\n")


def retrieve(store, embedder, question: str, *, top_k: int = 3) -> list[SearchResult]:
    """Embed the question and pull the closest chunks."""
    return store.query(embedder.embed_query(question), top_k=top_k)


def build_context(hits: list[SearchResult]) -> str:
    """Format retrieved chunks into a context block the model can cite."""
    return "\n\n".join(f"[{h.metadata.get('doc_id', h.id)}] {h.text}" for h in hits)


def answer(question: str, store, embedder, llm, tracker: CostTracker) -> str:
    """Run one RAG query and return the grounded answer."""
    hits = retrieve(store, embedder, question)
    context = build_context(hits)
    prompt = f"Context:\n{context}\n\nQuestion: {question}"

    resp = llm.complete(
        [Message(Role.USER, prompt)],
        system=SYSTEM_PROMPT,
        max_tokens=400,
        temperature=0.0,  # factual task — no need for sampling diversity
    )
    tracker.record(resp.usage, resp.model, resp.provider, label="basic-rag")
    return resp.text


def main() -> None:
    embedder = get_embedder()
    store = get_store("chroma", collection="basic-rag-demo")
    llm = get_provider()
    tracker = CostTracker(session_id="basic-rag-demo")

    ingest(store, embedder)

    for question in [
        "What is the difference between a SOC 2 Type I and Type II report?",
        "Why is prompt injection dangerous specifically in RAG systems?",
        "What is the capital of France?",  # not in the corpus — should decline
    ]:
        print(f"Q: {question}")
        print(f"A: {answer(question, store, embedder, llm, tracker)}\n")

    print(f"Cost summary: {tracker.summary()}")


if __name__ == "__main__":
    main()
