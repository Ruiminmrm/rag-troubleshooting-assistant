"""Find the chunks closest to a question with a SQL vector search."""
from rag.db import connect
from rag.embed import embed

_conn = None


def get_conn():
    global _conn
    if _conn is None or _conn.closed:
        _conn = connect()
    return _conn


def retrieve(question: str, k: int = 5, doc_type: str | None = None) -> list[dict]:
    """Return the k most similar chunks, optionally only docs or only logs.

    `<=>` is pgvector's cosine distance (0 = identical), so 1 - distance = similarity.
    """
    qvec = embed([question])[0]
    rows = get_conn().execute(
        """SELECT d.source, d.doc_type, c.chunk_index, c.content,
                  1 - (c.embedding <=> %(q)s) AS score
           FROM chunks c
           JOIN documents d ON d.id = c.document_id
           WHERE %(t)s::text IS NULL OR d.doc_type = %(t)s
           ORDER BY c.embedding <=> %(q)s
           LIMIT %(k)s""",
        {"q": qvec, "t": doc_type, "k": k},
    ).fetchall()
    return [
        {
            "source": r[0],
            "doc_type": r[1],
            "chunk_index": r[2],
            "content": r[3],
            "score": round(float(r[4]), 3),
        }
        for r in rows
    ]


def stats() -> list[dict]:
    """How many files and chunks are stored, per type."""
    rows = get_conn().execute(
        """SELECT d.doc_type, COUNT(DISTINCT d.id) AS files, COUNT(c.id) AS chunks
           FROM documents d
           LEFT JOIN chunks c ON c.document_id = d.id
           GROUP BY d.doc_type
           ORDER BY d.doc_type"""
    ).fetchall()
    return [{"doc_type": r[0], "files": r[1], "chunks": r[2]} for r in rows]
