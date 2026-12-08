"""Load docs and logs from data/, chunk + embed them, and store them in PostgreSQL.

Run from the backend/ folder:  python -m rag.ingest
Re-running is safe: each file's old chunks are replaced, not duplicated.
"""
import os
from pathlib import Path

from rag.chunking import chunk_lines, chunk_text
from rag.db import connect
from rag.embed import embed

DATA = Path(os.getenv("DATA_DIR", Path(__file__).resolve().parents[2] / "data"))
MAX_LOG_LINES = 2000  # keeps the demo fast
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "100"))
LOG_LINES_PER_CHUNK = int(os.getenv("LOG_LINES_PER_CHUNK", "30"))

SOURCES = [
    ("doc", "docs", "*.md"),
    ("log", "logs", "*.log"),
]


def load_chunks(path: Path, doc_type: str) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="ignore")
    if doc_type == "doc":
        return chunk_text(text, size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)
    return chunk_lines(text.splitlines()[:MAX_LOG_LINES], LOG_LINES_PER_CHUNK)


def ingest() -> None:
    conn = connect()
    total = 0
    for doc_type, folder, pattern in SOURCES:
        for path in sorted((DATA / folder).glob(pattern)):
            chunks = load_chunks(path, doc_type)
            if not chunks:
                continue
            vectors = embed(chunks)
            # One transaction per file: either all its chunks land, or none do.
            with conn.transaction():
                doc_id = conn.execute(
                    """INSERT INTO documents (source, doc_type) VALUES (%s, %s)
                       ON CONFLICT (source) DO UPDATE SET doc_type = EXCLUDED.doc_type
                       RETURNING id""",
                    (path.name, doc_type),
                ).fetchone()[0]
                conn.execute("DELETE FROM chunks WHERE document_id = %s", (doc_id,))
                with conn.cursor() as cur:
                    cur.executemany(
                        """INSERT INTO chunks (document_id, chunk_index, content, embedding)
                           VALUES (%s, %s, %s, %s)""",
                        [(doc_id, i, c, v) for i, (c, v) in enumerate(zip(chunks, vectors))],
                    )
            total += len(chunks)
            print(f"{doc_type:>3}  {path.name}: {len(chunks)} chunks")
    print(f"Done: {total} chunks stored.")


if __name__ == "__main__":
    ingest()
