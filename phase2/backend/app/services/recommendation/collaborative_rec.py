"""Collaborative filtering recommendations from the trained SVD model."""
import os

from sqlalchemy.orm import Session

from app.config import settings
from app.ml.svd_model import SVDRecommender
from app.models import Restaurant, Rating

_MODEL_PATH = os.path.join(settings.model_dir, "svd_model.pkl")
_cached_model = None


def load_model():
    global _cached_model
    if _cached_model is None:
        if not os.path.exists(_MODEL_PATH):
            raise FileNotFoundError(
                "SVD model not found. Run: python -m app.scripts.train_svd_model"
            )
        _cached_model = SVDRecommender.load(_MODEL_PATH)
    return _cached_model


def predict_rating(user_id: int, restaurant_id: int) -> float:
    return load_model().predict(user_id, restaurant_id)


def get_collaborative_recommendations(db: Session, user_id: int, top_n: int = 20):
    """Predict ratings for restaurants the user hasn't rated; return the top-n."""
    model = load_model()
    rated = {r.restaurant_id for r in
             db.query(Rating).filter(Rating.user_id == user_id).all()}

    candidates = model.known_items()
    preds = [(rid, model.predict(user_id, rid))
             for rid in candidates if rid not in rated]
    preds.sort(key=lambda kv: kv[1], reverse=True)
    top = preds[:top_n]

    id_map = {r.id: r for r in db.query(Restaurant).filter(
        Restaurant.id.in_([rid for rid, _ in top])).all()}
    out = []
    for rid, pred in top:
        r = id_map.get(rid)
        if r:
            out.append({
                "restaurant": r,
                "predicted_rating": round(pred, 3),
                "collaborative_score": round(pred / 5.0, 4),  # normalized 0..1
            })
    return out
