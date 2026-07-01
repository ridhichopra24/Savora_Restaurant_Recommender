"""Content-based recommendations from stored embeddings."""
import numpy as np
from sqlalchemy.orm import Session

from app.models import Restaurant


def _matrix(restaurants):
    """Stack stored embedding vectors into a matrix, skipping any missing."""
    valid = [r for r in restaurants if r.embedding_vector]
    if not valid:
        return valid, None
    mat = np.array([r.embedding_vector for r in valid], dtype=float)
    return valid, mat


def get_content_score(db: Session, restaurant_id: int) -> dict[int, float]:
    """Return {restaurant_id: cosine_similarity} relative to the given restaurant."""
    target = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if target is None or not target.embedding_vector:
        return {}
    others = db.query(Restaurant).filter(Restaurant.id != restaurant_id).all()
    valid, mat = _matrix(others)
    if mat is None:
        return {}
    tvec = np.array(target.embedding_vector, dtype=float)
    # vectors are normalized at encode time, so dot product == cosine
    sims = mat @ tvec
    return {r.id: float(s) for r, s in zip(valid, sims)}


def get_similar_restaurants(db: Session, restaurant_id: int, top_n: int = 20):
    """Top-n most similar restaurants with similarity scores."""
    scores = get_content_score(db, restaurant_id)
    if not scores:
        return []
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)[:top_n]
    id_map = {r.id: r for r in db.query(Restaurant).filter(
        Restaurant.id.in_([rid for rid, _ in ranked])).all()}
    out = []
    for rid, score in ranked:
        r = id_map.get(rid)
        if r:
            out.append({"restaurant": r, "similarity_score": round(score, 4)})
    return out
