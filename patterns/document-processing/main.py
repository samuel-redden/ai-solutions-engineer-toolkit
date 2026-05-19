"""Document processing pipeline — load, clean, classify, extract, route.

A single composable pipeline for the "stack of mixed documents" problem that
shows up in nearly every engagement: contracts, invoices, forms, reports —
arriving as PDFs and Word files, needing different handling each.

The stages, each a small pure function so they're independently testable:

    load    -> normalize raw bytes to text         (lib.loaders.*)
    clean   -> strip boilerplate, fix whitespace
    classify-> what kind of document is this?      (patterns/classification)
    extract -> pull the fields for that doc type   (patterns/extraction)
    route   -> hand the result to the right system

Composability is the point: an engagement keeps the spine and swaps the
extractor for its document types. Built on `lib/`, so observability and cost
tracking come for free.

Runnable standalone: `python patterns/document-processing/main.py`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from dotenv import load_dotenv

from lib.observability import CostTracker
from lib.observability.tracing import trace
from lib.providers import Message, Role, get_provider

load_dotenv()


@dataclass
class ProcessedDoc:
    """Carries a document through the pipeline, accumulating results."""

    source: str
    raw_text: str
    clean_text: str = ""
    doc_type: str = ""
    fields: dict = field(default_factory=dict)
    routed_to: str = ""


# --- Stage 2: clean ---------------------------------------------------------
def clean(text: str) -> str:
    """Collapse whitespace and drop obvious page-furniture lines."""
    lines = [ln.strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln and not re.fullmatch(r"page \d+( of \d+)?", ln.lower())]
    return re.sub(r"[ \t]+", " ", "\n".join(lines))


# --- Stage 3: classify ------------------------------------------------------
DOC_TYPES = ["invoice", "contract", "report", "other"]


def classify(llm, text: str, tracker: CostTracker) -> str:
    resp = llm.complete(
        [Message(Role.USER, text[:1500])],  # the head is enough to classify
        system=f"Classify this document as one of: {', '.join(DOC_TYPES)}. "
               "Reply with the type word only.",
        temperature=0.0,
        max_tokens=8,
    )
    tracker.record(resp.usage, resp.model, resp.provider, label="classify")
    label = resp.text.strip().lower()
    return label if label in DOC_TYPES else "other"


# --- Stage 4: extract (per type) -------------------------------------------
def extract(llm, doc: ProcessedDoc, tracker: CostTracker) -> dict:
    """Type-specific extraction. Swap these per engagement."""
    instructions = {
        "invoice": "Extract: invoice_number, vendor, total. As 'key: value' lines.",
        "contract": "Extract: parties, effective_date, term. As 'key: value' lines.",
        "report": "Extract: title, one-line summary. As 'key: value' lines.",
    }
    instruction = instructions.get(doc.doc_type)
    if not instruction:
        return {}
    resp = llm.complete(
        [Message(Role.USER, f"{instruction}\n\nDocument:\n{doc.clean_text}")],
        temperature=0.0,
        max_tokens=200,
    )
    tracker.record(resp.usage, resp.model, resp.provider, label="extract")
    fields = {}
    for line in resp.text.splitlines():
        if ":" in line:
            key, _, value = line.partition(":")
            fields[key.strip().lower()] = value.strip()
    return fields


# --- Stage 5: route ---------------------------------------------------------
def route(doc: ProcessedDoc) -> str:
    return {
        "invoice": "accounts-payable",
        "contract": "legal-review",
        "report": "knowledge-base",
    }.get(doc.doc_type, "manual-triage")


def process(source: str, raw_text: str) -> ProcessedDoc:
    """Run one document through every stage."""
    llm = get_provider()
    tracker = CostTracker(session_id="doc-pipeline")
    doc = ProcessedDoc(source=source, raw_text=raw_text)

    with trace("document-processing", source=source) as tr:
        with tr.span("clean"):
            doc.clean_text = clean(doc.raw_text)
        with tr.span("classify"):
            doc.doc_type = classify(llm, doc.clean_text, tracker)
        with tr.span("extract", doc_type=doc.doc_type):
            doc.fields = extract(llm, doc, tracker)
        with tr.span("route"):
            doc.routed_to = route(doc)

    print(f"[cost] {source}: {tracker.summary()}")
    return doc


SAMPLES = {
    "doc-a.pdf": "INVOICE #INV-9001\nFrom: Contoso Ltd\nPage 1 of 1\nAmount due: $4,200.00",
    "doc-b.pdf": "SERVICE AGREEMENT\nBetween Acme Corp and Globex Inc\n"
                 "Effective: 2026-01-15\nInitial term: 24 months",
}


def main() -> None:
    for source, text in SAMPLES.items():
        doc = process(source, text)
        print(f"  {source}: type={doc.doc_type}, fields={doc.fields}, "
              f"routed_to={doc.routed_to}\n")


if __name__ == "__main__":
    main()
