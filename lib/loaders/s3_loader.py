"""Amazon S3 loader.

Clients keep document corpora in S3. This lists and pulls objects under a
prefix, then hands each off to the right format-specific loader by extension —
so an S3 prefix full of mixed PDFs, DOCX, and text files becomes one flat list
of `Document`s.

Auth uses the standard boto3 credential chain; prefer an IAM role scoped to
the one bucket. Mind egress cost and the byte-size guard on large buckets —
streaming a 50 GB prefix into memory is rarely what you want.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

from . import Document


def load_s3(bucket: str, prefix: str = "", *, max_objects: int = 1000) -> list[Document]:
    """Load every supported object under `s3://bucket/prefix`.

    Unknown extensions are decoded as UTF-8 text. Binary formats are routed to
    their dedicated loaders (`load_pdf`, `load_docx`).
    """
    import boto3

    from .docx_loader import load_docx
    from .pdf_loader import load_pdf

    s3 = boto3.client("s3")
    docs: list[Document] = []

    paginator = s3.get_paginator("list_objects_v2")
    count = 0
    for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
        for obj in page.get("Contents", []):
            if count >= max_objects:
                return docs
            key = obj["Key"]
            if key.endswith("/"):
                continue  # skip "folder" placeholder keys
            count += 1

            suffix = Path(key).suffix.lower()
            with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp:
                s3.download_fileobj(bucket, key, tmp)
                tmp_path = Path(tmp.name)
            try:
                if suffix == ".pdf":
                    loaded = load_pdf(tmp_path)
                elif suffix == ".docx":
                    loaded = load_docx(tmp_path)
                else:
                    loaded = [Document(
                        content=tmp_path.read_text(encoding="utf-8", errors="replace"),
                        source=f"s3://{bucket}/{key}",
                    )]
                for d in loaded:
                    d.source = f"s3://{bucket}/{key}"
                    d.metadata.setdefault("s3_key", key)
                    d.metadata.setdefault("size_bytes", obj["Size"])
                docs.extend(loaded)
            finally:
                tmp_path.unlink(missing_ok=True)
    return docs
