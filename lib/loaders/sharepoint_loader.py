"""SharePoint / OneDrive loader.

The most permission-sensitive connector in this directory. SharePoint document
libraries inherit a labyrinth of site-, library-, folder-, and item-level
permissions, plus Microsoft sensitivity labels. A loader that ignores all that
will cheerfully index a "Board — Confidential" folder into a RAG index.

Rules for this connector on every engagement:
  - Use an Entra ID app registration with the *minimum* Graph scope
    (`Sites.Selected`, granted per-site — not the tenant-wide `Sites.Read.All`).
  - Carry the site/library path into metadata so retrieval-time filtering can
    enforce access.
  - Confirm in writing which libraries are in scope before the first run.

Auth is client-credentials (app-only) against Microsoft Graph. Downloaded
files are routed to the format-specific loaders.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from . import Document


def load_sharepoint(
    site_url: str,
    library: str = "Shared Documents",
    *,
    tenant_id: str | None = None,
    client_id: str | None = None,
    client_secret: str | None = None,
) -> list[Document]:
    """Load files from one SharePoint document library.

    Credentials default to the SHAREPOINT_* env vars. Scope the app
    registration to only the sites this engagement is authorized to read.
    """
    from office365.runtime.auth.client_credential import ClientCredential
    from office365.sharepoint.client_context import ClientContext

    from .docx_loader import load_docx
    from .pdf_loader import load_pdf

    creds = ClientCredential(
        client_id or os.environ["SHAREPOINT_CLIENT_ID"],
        client_secret or os.environ["SHAREPOINT_CLIENT_SECRET"],
    )
    ctx = ClientContext(site_url).with_credentials(creds)

    docs: list[Document] = []
    folder = ctx.web.get_folder_by_server_relative_url(library)
    files = folder.files
    ctx.load(files)
    ctx.execute_query()

    for f in files:
        name = f.properties["Name"]
        suffix = Path(name).suffix.lower()
        with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
            f.download(tmp).execute_query()
            tmp_path = Path(tmp.name)
        try:
            if suffix == ".pdf":
                loaded = load_pdf(tmp_path)
            elif suffix == ".docx":
                loaded = load_docx(tmp_path)
            else:
                loaded = [Document(
                    content=tmp_path.read_text(encoding="utf-8", errors="replace"),
                    source=name,
                )]
            for d in loaded:
                d.source = f"sharepoint:{site_url}/{library}/{name}"
                d.metadata.setdefault("site", site_url)
                d.metadata.setdefault("library", library)
            docs.extend(loaded)
        finally:
            tmp_path.unlink(missing_ok=True)
    return docs
