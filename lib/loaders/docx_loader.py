"""Word document (.docx) loader.

`.docx` is a zip of XML; `python-docx` reads it directly — no OCR concerns.
The catch is *tables*: a contract or a report often carries its real payload
in tables, and naive paragraph iteration silently skips them. This loader
flattens tables to pipe-delimited rows inline so nothing is lost.

`.doc` (the old binary format) is not supported — convert with LibreOffice
(`soffice --headless --convert-to docx`) first.
"""

from __future__ import annotations

from pathlib import Path

from . import Document


def load_docx(path: str | Path) -> list[Document]:
    """Load a .docx into a single `Document`, tables included."""
    from docx import Document as DocxDocument

    path = Path(path)
    docx = DocxDocument(str(path))

    parts: list[str] = [p.text for p in docx.paragraphs if p.text.strip()]
    for table in docx.tables:
        for row in table.rows:
            cells = [c.text.strip() for c in row.cells]
            if any(cells):
                parts.append(" | ".join(cells))

    return [Document(
        content="\n".join(parts),
        source=str(path),
        metadata={"filename": path.name, "tables": len(docx.tables)},
    )]
