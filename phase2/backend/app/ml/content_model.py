"""
Content-based filtering via Sentence-Transformers (all-MiniLM-L6-v2).

Combines cuisine + description + tags into one document per restaurant, encodes
to a 384-dim embedding, and ranks by cosine similarity.
"""
import numpy as np

from app.config import settings

_model = None


def get_model():
    """Lazily load the sentence-transformer (heavy import; load once)."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(settings.embedding_model)
    return _model


def build_document(cuisine: str, description: str | None, tags: list | None) -> str:
    parts = [cuisine or ""]
    if description:
        parts.append(description)
    if tags:
        parts.append(" ".join(tags))
    return ". ".join(p for p in parts if p)


def embed_text(text: str) -> list[float]:
    vec = get_model().encode(text, normalize_embeddings=True)
    return vec.astype(float).tolist()


def embed_batch(texts: list[str]) -> list[list[float]]:
    vecs = get_model().encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return [v.astype(float).tolist() for v in vecs]


def cosine_similarity(a: list[float], b: list[float]) -> float:
    va, vb = np.asarray(a), np.asarray(b)
    denom = (np.linalg.norm(va) * np.linalg.norm(vb))
    if denom == 0:
        return 0.0
    return float(np.dot(va, vb) / denom)
