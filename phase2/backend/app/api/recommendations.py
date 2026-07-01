from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.models import Restaurant
from app.schemas import (
    SimilarRestaurant, CollaborativeRec, HybridRec, LocationRequest, SentimentBreakdown,
)
from app.services.recommendation.content_rec import get_similar_restaurants
from app.services.recommendation import collaborative_rec
from app.services.recommendation.hybrid_rec import generate_hybrid_recommendations
from app.services.recommendation.modes import list_modes

router = APIRouter(prefix="/recommendations", tags=["recommendations"])


@router.get("/modes")
def recommendation_modes():
    """Available recommendation modes for the mode selector."""
    return list_modes()


@router.get("/content/{restaurant_id}", response_model=list[SimilarRestaurant])
def content_recommendations(restaurant_id: int, db: Session = Depends(get_db)):
    if not db.query(Restaurant).filter(Restaurant.id == restaurant_id).first():
        raise HTTPException(404, f"Restaurant {restaurant_id} not found")
    return get_similar_restaurants(db, restaurant_id, top_n=20)


@router.get("/collaborative/{user_id}", response_model=list[CollaborativeRec])
def collaborative_recommendations(user_id: int, db: Session = Depends(get_db)):
    try:
        return collaborative_rec.get_collaborative_recommendations(db, user_id, top_n=20)
    except FileNotFoundError as e:
        raise HTTPException(503, str(e))


@router.get("/hybrid/{user_id}", response_model=list[HybridRec])
def hybrid_recommendations(
    user_id: int,
    mode: str = Query("balanced", description="Recommendation mode"),
    db: Session = Depends(get_db),
):
    recs = generate_hybrid_recommendations(db, user_id, top_n=20, mode=mode)
    if not recs:
        raise HTTPException(404, f"No recommendations for user {user_id}")
    return recs


@router.post("/location", response_model=list[HybridRec])
def location_recommendations(req: LocationRequest, db: Session = Depends(get_db)):
    recs = generate_hybrid_recommendations(
        db, req.user_id, top_n=req.top_n,
        user_lat=req.latitude, user_lon=req.longitude,
        mode=getattr(req, "mode", None),
    )
    if not recs:
        raise HTTPException(404, f"No recommendations for user {req.user_id}")
    return recs
