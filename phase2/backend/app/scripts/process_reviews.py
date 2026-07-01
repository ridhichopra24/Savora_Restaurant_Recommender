"""
Recompute per-review sentiment and roll up restaurant-level aggregates.

Usage:
    python -m app.scripts.process_reviews
"""
from app.database.session import SessionLocal
from app.models import Restaurant, Review
from app.services.sentiment.sentiment_service import (
    analyze_review, calculate_restaurant_sentiment,
)


def run():
    db = SessionLocal()
    try:
        # Ensure each review has a sentiment score/label
        reviews = db.query(Review).all()
        print(f"Scoring {len(reviews)} reviews...")
        for rv in reviews:
            if rv.sentiment_score is None or rv.sentiment_label is None:
                s = analyze_review(rv.review_text)
                rv.sentiment_score = s["score"]
                rv.sentiment_label = s["label"]
        db.commit()

        # Roll up to restaurants
        restaurants = db.query(Restaurant).all()
        print(f"Aggregating sentiment for {len(restaurants)} restaurants...")
        for r in restaurants:
            texts = [rv.review_text for rv in r.reviews]
            agg = calculate_restaurant_sentiment(texts)
            r.average_sentiment = agg["average_sentiment"]
            r.food_sentiment = agg["food_sentiment"]
            r.service_sentiment = agg["service_sentiment"]
            r.ambience_sentiment = agg["ambience_sentiment"]
            r.pricing_sentiment = agg["pricing_sentiment"]
        db.commit()
        print("Sentiment aggregates stored.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
