"""Confluence loader.

Confluence is where a lot of clients keep their actual institutional knowledge
— runbooks, architecture notes, onboarding docs. That makes it a prime RAG
source and a prime place to leak access: Confluence pages have space- and
page-level permissions, and a naive loader will happily index a restricted HR
space into a chatbot everyone can query.

Rule: load with a service account scoped to *exactly* the spaces in scope, and
carry the space key into metadata so retrieval-time access control is possible.

Uses `atlassian-python-api`. Page bodies come back as storage-format HTML;
this strips them to text.
"""

from __future__ import annotations

import os
import re

from . import Document

_TAGS = re.compile(r"<[^>]+>")


def load_confluence(
    space_key: str,
    *,
    base_url: str | None = None,
    username: str | None = None,
    api_token: str | None = None,
    limit: int = 200,
) -> list[Document]:
    """Load pages from one Confluence space.

    Credentials default to the CONFLUENCE_* env vars. Scope the token to only
    the spaces the engagement is authorized to index.
    """
    from atlassian import Confluence

    client = Confluence(
        url=base_url or os.environ["CONFLUENCE_BASE_URL"],
        username=username or os.environ["CONFLUENCE_USER"],
        password=api_token or os.environ["CONFLUENCE_API_TOKEN"],
        cloud=True,
    )

    docs: list[Document] = []
    pages = client.get_all_pages_from_space(
        space_key, limit=limit, expand="body.storage,version"
    )
    for page in pages:
        html = page.get("body", {}).get("storage", {}).get("value", "")
        text = _TAGS.sub("", html).strip()
        docs.append(Document(
            content=text,
            source=f"confluence:{space_key}:{page['id']}",
            metadata={
                "title": page["title"],
                "space": space_key,
                "page_id": page["id"],
                "version": page.get("version", {}).get("number"),
            },
        ))
    return docs
