"""PDF loader.

PDFs are the single most common source on an engagement and the most
treacherous. Three buckets:

  1. Born-digital, text-layer present  -> `pypdf` extracts cleanly. (This file.)
  2. Scanned images, no text layer     -> needs OCR (Tesseract / a cloud OCR /
     a vision model). Detect by an empty extraction and route accordingly.
  3. Complex layout — tables, columns   -> text order gets mangled; reach for
     a layout-aware parser (Unstructured, LlamaParse, Azure Doc Intelligence).

This loader handles bucket 1 and *flags* bucket 2 (page extracted to empty
string) so the caller can route. One `Document` per page keeps page numbers
for citations.
"""

from __future__ import annotations

from pathlib import Path

from . import Document


def load_pdf(path: str | Path, *, per_page: bool = True) -> list[Document]:
    """Load a PDF into `Document`s — one per page when `per_page` is True.

    A page that extracts to an empty string almost certainly needs OCR; the
    metadata flag `needs_ocr` makes that explicit for the caller.
    """
    from pypdf import PdfReader

    path = Path(path)
    reader = PdfReader(str(path))
    docs: list[Document] = []

    for i, page in enumerate(reader.pages):
        text = (page.extract_text() or "").strip()
        meta = {
            "page": i + 1,
            "total_pages": len(reader.pages),
            "filename": path.name,
            "needs_ocr": not text,
        }
        docs.append(Document(content=text, source=str(path), metadata=meta))

    if per_page:
        return docs
    # Collapse to a single document, preserving page breaks.
    joined = "\n\n".join(d.content for d in docs)
    return [Document(content=joined, source=str(path),
                     metadata={"filename": path.name, "total_pages": len(docs)})]
