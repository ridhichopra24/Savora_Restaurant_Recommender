from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models import Restaurant, Rating, Review, User
from app.schemas import (
    SentimentBreakdown, RatingIn, ReviewIn, InteractionIn, MessageOut,
)
from app.services.sentiment.sentiment_service import analyze_review
from app.services.interaction_service import InteractionService
from app.services.analytics.analytics_service import AnalyticsService

router = APIRouter(tags=["core"])


@router.get("/restaurants/{restaurant_id}/sentiment", response_model=SentimentBreakdown)
def restaurant_sentiment(restaurant_id: int, db: Session = Depends(get_db)):
    r = db.query(Restaurant).filter(Restaurant.id == restaurant_id).first()
    if not r:
        raise HTTPException(404, f"Restaurant {restaurant_id} not found")
    return SentimentBreakdown(
        average_sentiment=r.average_sentiment,
        food_sentiment=r.food_sentiment,
        service_sentiment=r.service_sentiment,
        ambience_sentiment=r.ambience_sentiment,
        pricing_sentiment=r.pricing_sentiment,
    )


@router.post("/ratings", response_model=MessageOut)
def create_rating(payload: RatingIn, db: Session = Depends(get_db)):
    if not (0 <= payload.rating <= 5):
        raise HTTPException(422, "rating must be between 0 and 5")
    row = Rating(user_id=payload.user_id, restaurant_id=payload.restaurant_id,
                 rating=payload.rating)
    db.add(row)
    db.commit()
    db.refresh(row)
    return MessageOut(status="created", id=row.id)


@router.post("/reviews", response_model=MessageOut)
def create_review(payload: ReviewIn, db: Session = Depends(get_db)):
    sentiment = analyze_review(payload.review_text)
    row = Review(
        user_id=payload.user_id, restaurant_id=payload.restaurant_id,
        review_text=payload.review_text,
        sentiment_score=sentiment["score"], sentiment_label=sentiment["label"],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return MessageOut(status="created", id=row.id, detail=sentiment["label"])


@router.post("/interactions", response_model=MessageOut)
def create_interaction(payload: InteractionIn, db: Session = Depends(get_db)):
    try:
        row = InteractionService.record(
            db, payload.user_id, payload.restaurant_id, payload.interaction_type)
    except ValueError as e:
        raise HTTPException(422, str(e))
    return MessageOut(status="recorded", id=row.id)


@router.get("/analytics/dashboard")
def analytics_dashboard(db: Session = Depends(get_db)):
    return AnalyticsService.dashboard(db)
