"""Text embeddings with a small, free model that runs on a laptop CPU."""
import os
from functools import lru_cache

# 384-dimensional embeddings; must match vector(384) in db/schema.sql.
MODEL_NAME = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")


@lru_cache(maxsize=1)
def _model():
    # Imported here so the model only loads when it is first needed
    # (keeps unit tests and API start-up fast).
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(MODEL_NAME)


def embed(texts: list[str]):
    """Return one normalised vector per text (numpy array, shape [n, 384])."""
    return _model().encode(texts, normalize_embeddings=True)
