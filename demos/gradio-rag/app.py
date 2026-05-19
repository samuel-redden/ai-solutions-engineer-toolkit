"""Gradio RAG demo — upload a document, ask questions about it.

The fastest way to show grounded question-answering: a client drops in their
own PDF or text file and immediately queries it. Built on `lib/` retrieval and
the basic-RAG pattern.

Run:  python demos/gradio-rag/app.py
"""

from __future__ import annotations

import gradio as gr
from dotenv import load_dotenv

from lib.loaders import Document
from lib.loaders.pdf_loader import load_pdf
from lib.providers import Message, Role, get_provider
from lib.retrieval.chunkers import chunk_recursive
from lib.retrieval.embedders import get_embedder
from lib.retrieval.stores import VectorRecord, get_store

load_dotenv()

embedder = get_embedder()
llm = get_provider()
# A fresh in-memory-ish collection per process keeps the demo self-contained.
store = get_store("chroma", collection="gradio-rag-demo")


def ingest(file_obj) -> str:
    """Load an uploaded file, chunk, embed, and index it."""
    if file_obj is None:
        return "Upload a file first."

    path = file_obj.name
    docs: list[Document] = (
        load_pdf(path) if path.lower().endswith(".pdf")
        else [Document(content=open(path, encoding="utf-8", errors="replace").read(),
                       source=path)]
    )

    records: list[VectorRecord] = []
    for doc in docs:
        for chunk in chunk_recursive(doc.content, max_tokens=256):
            records.append(VectorRecord(
                id=f"{doc.source}-{chunk.index}",
                embedding=embedder.embed_query(chunk.text),
                text=chunk.text,
                metadata={"source": doc.source},
            ))
    store.upsert(records)
    return f"Indexed {len(records)} chunks. Ask a question below."


def answer(question: str) -> str:
    """Retrieve relevant chunks and answer the question, grounded."""
    if not question.strip():
        return "Ask a question."
    hits = store.query(embedder.embed_query(question), top_k=4)
    if not hits:
        return "Nothing indexed yet — upload a document first."

    context = "\n\n".join(h.text for h in hits)
    resp = llm.complete(
        [Message(Role.USER, f"Context:\n{context}\n\nQuestion: {question}")],
        system="Answer only from the context. If it's not there, say so.",
        temperature=0.0,
    )
    return resp.text


with gr.Blocks(title="RAG demo") as demo:
    gr.Markdown("# 📄 Document Q&A\nUpload a document, then ask questions about it.")
    with gr.Row():
        file_in = gr.File(label="Document (PDF or text)")
        status = gr.Textbox(label="Status", interactive=False)
    file_in.upload(ingest, inputs=file_in, outputs=status)

    question = gr.Textbox(label="Question", placeholder="What does this document say about...?")
    output = gr.Textbox(label="Answer", interactive=False, lines=6)
    question.submit(answer, inputs=question, outputs=output)


if __name__ == "__main__":
    demo.launch()
