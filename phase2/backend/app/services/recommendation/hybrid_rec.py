"""
Hybrid recommendation engine.

Combines collaborative, content, sentiment, and location signals:

    final = 0.35*collab + 0.30*content + 0.20*sentiment + 0.15*location

All component scores are min-max normalized across candidates before weighting.
"""
import numpy as np
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Restaurant, User, Rating
from app.services.location.location_service import (
    calculate_distance, calculate_location_score,
)
from app.services.recommendation.explain import generate_explanation
from app.services.recommendation import collaborative_rec
from app.services.recommendation.modes import get_mode


# Price ranges in order, for computing price-fit distance
_PRICE_ORDER = {"\u20b9": 0, "\u20b9\u20b9": 1, "\u20b9\u20b9\u20b9": 2, "\u20b9\u20b9\u20b9\u20b9": 3}


def _price_fit_raw(restaurants, preferred: str | None) -> dict[int, float]:
    """1.0 when a restaurant's price matches the user's preference, decaying with distance."""
    if not preferred or preferred not in _PRICE_ORDER:
        return {r.id: 0.5 for r in restaurants}
    target = _PRICE_ORDER[preferred]
    out = {}
    for r in restaurants:
        rp = _PRICE_ORDER.get(r.price_range, target)
        out[r.id] = max(0.0, 1.0 - abs(rp - target) / 3.0)
    return out


def _normalize(values: dict[int, float]) -> dict[int, float]:
    if not values:
        return {}
    arr = np.array(list(values.values()), dtype=float)
    lo, hi = arr.min(), arr.max()
    if hi == lo:
        return {k: 0.5 for k in values}
    return {k: float((v - lo) / (hi - lo)) for k, v in values.items()}


def _sentiment_raw(restaurants) -> dict[int, float]:
    # Map avg sentiment (-1..1) to 0..1; missing -> neutral 0.5
    out = {}
    for r in restaurants:
        s = r.average_sentiment
        out[r.id] = 0.5 if s is None else (s + 1.0) / 2.0
    return out


def generate_hybrid_recommendations(
    db: Session, user_id: int, top_n: int = 20,
    user_lat: float | None = None, user_lon: float | None = None,
    mode: str | None = None,
):
    mode_cfg = get_mode(mode)
    weights = mode_cfg["weights"]
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        return []
    if user_lat is None:
        user_lat = user.latitude
    if user_lon is None:
        user_lon = user.longitude

    rated = {r.restaurant_id for r in
             db.query(Rating).filter(Rating.user_id == user_id).all()}
    candidates = [r for r in db.query(Restaurant).all() if r.id not in rated]
    if not candidates:
        return []

    # --- Cold start: no ratings yet -> lean on onboarding preferences ---
    is_cold_start = len(rated) == 0
    pref_cuisines = set(user.preferred_cuisines or [])

    # --- Collaborative component (predicted ratings) ---
    collab_raw = {}
    try:
        model = collaborative_rec.load_model()
        for r in candidates:
            collab_raw[r.id] = model.predict(user_id, r.id)
    except FileNotFoundError:
        collab_raw = {r.id: r.rating for r in candidates}  # fallback to avg rating

    # --- Content component: similarity to the user's best-rated restaurant ---
    content_raw = {r.id: 0.0 for r in candidates}
    best = (db.query(Rating).filter(Rating.user_id == user_id)
            .order_by(Rating.rating.desc()).first())
    anchor_name = None
    if best is not None:
        from app.services.recommendation.content_rec import get_content_score
        anchor = db.query(Restaurant).filter(Restaurant.id == best.restaurant_id).first()
        anchor_name = anchor.name if anchor else None
        sims = get_content_score(db, best.restaurant_id)
        for rid in content_raw:
            content_raw[rid] = sims.get(rid, 0.0)
    elif pref_cuisines:
        # Cold start: score by whether the restaurant matches a preferred cuisine
        for r in candidates:
            content_raw[r.id] = 1.0 if r.cuisine in pref_cuisines else 0.0

    # --- Sentiment + location components ---
    sentiment_raw = _sentiment_raw(candidates)
    location_raw = {}
    distances = {}
    for r in candidates:
        if user_lat is not None and user_lon is not None:
            d = calculate_distance(user_lat, user_lon, r.latitude, r.longitude)
            distances[r.id] = d
            location_raw[r.id] = calculate_location_score(d)
        else:
            location_raw[r.id] = 0.5

    # --- Normalize and combine ---
    c = _normalize(collab_raw)
    ct = _normalize(content_raw)
    s = _normalize(sentiment_raw)
    loc = _normalize(location_raw)

    # Budget mode adds a price-fit component using the leftover weight (0.20).
    price_fit = {}
    if mode_cfg.get("price_boost"):
        price_fit = _normalize(_price_fit_raw(candidates, user.preferred_price_range))

    final = {}
    for r in candidates:
        score = (
            weights["collaborative"] * c.get(r.id, 0)
            + weights["content"] * ct.get(r.id, 0)
            + weights["sentiment"] * s.get(r.id, 0)
            + weights["location"] * loc.get(r.id, 0)
        )
        if price_fit:
            # weights here sum to 0.80; price-fit fills the remaining 0.20
            score += 0.20 * price_fit.get(r.id, 0.5)
        final[r.id] = score

    ranked = sorted(final.items(), key=lambda kv: kv[1], reverse=True)[:top_n]
    cand_map = {r.id: r for r in candidates}

    results = []
    for rid, score in ranked:
        r = cand_map[rid]
        reasons = generate_explanation(
            user, r,
            collaborative_score=c.get(rid),
            predicted_rating=collab_raw.get(rid),
            content_score=ct.get(rid),
            sentiment_score=r.average_sentiment,
            distance_km=distances.get(rid),
            similar_to_name=anchor_name,
            mode_label=mode_cfg["label"] if mode and mode != "balanced" else None,
        )
        results.append({
            "restaurant": r,
            "final_score": round(score, 4),
            "distance_km": round(distances[rid], 2) if rid in distances else None,
            "reasons": reasons,
        })
    return results
