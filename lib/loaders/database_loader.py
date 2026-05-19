"""Database loader.

Pulls rows from a SQL database and turns each into a `Document`. The common
engagement need is "make this table searchable" — a products table, a ticket
history, a knowledge base stored in Postgres.

Two design choices worth noting:
  - The query is the caller's responsibility. Pass a SELECT; this never builds
    SQL from user input (that's an injection vector).
  - `content_columns` decides what becomes searchable text; everything else on
    the row is kept in `metadata` for filtering and citations.

Uses SQLAlchemy so the same code works against Postgres, MySQL, SQLite, etc.
"""

from __future__ import annotations

from collections.abc import Sequence

from . import Document


def load_database(
    dsn: str,
    query: str,
    *,
    content_columns: Sequence[str],
    id_column: str | None = None,
) -> list[Document]:
    """Run `query` against `dsn` and map each row to a `Document`.

    `content_columns` are concatenated into searchable text; the full row is
    preserved in metadata. `query` must be a trusted, parameter-free SELECT.
    """
    from sqlalchemy import create_engine, text

    engine = create_engine(dsn)
    docs: list[Document] = []

    with engine.connect() as conn:
        for row in conn.execute(text(query)).mappings():
            content = "\n".join(
                f"{col}: {row[col]}" for col in content_columns if row.get(col) is not None
            )
            source = str(row[id_column]) if id_column and id_column in row else "db-row"
            docs.append(Document(
                content=content,
                source=source,
                metadata={k: v for k, v in dict(row).items() if k not in content_columns},
            ))
    return docs
