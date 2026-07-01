from datetime import datetime

from pydantic import BaseModel, ConfigDict


class RestaurantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    cuisine: str
    description: str | None = None
    tags: list[str] | None = None
    price_range: str
    city: str
    locality: str | None = None
    address: str
    latitude: float
    longitude: float
    rating: float
    image_url: str | None = None
    images: dict | None = None
    is_vegetarian: int | None = None
    popular_dishes: list[str] | None = None
    average_sentiment: float | None = None


class SimilarRestaurant(BaseModel):
    restaurant: RestaurantOut
    similarity_score: float


class CollaborativeRec(BaseModel):
    restaurant: RestaurantOut
    predicted_rating: float
    collaborative_score: float


class HybridRec(BaseModel):
    restaurant: RestaurantOut
    final_score: float
    distance_km: float | None = None
    reasons: list[str]


class SentimentBreakdown(BaseModel):
    average_sentiment: float | None = None
    food_sentiment: float | None = None
    service_sentiment: float | None = None
    ambience_sentiment: float | None = None
    pricing_sentiment: float | None = None


class LocationRequest(BaseModel):
    user_id: int
    latitude: float
    longitude: float
    top_n: int = 20
    mode: str | None = None


class RatingIn(BaseModel):
    user_id: int
    restaurant_id: int
    rating: float


class ReviewIn(BaseModel):
    user_id: int
    restaurant_id: int
    review_text: str


class InteractionIn(BaseModel):
    user_id: int
    restaurant_id: int
    interaction_type: str  # view/click/bookmark/order/visit


class MessageOut(BaseModel):
    status: str
    id: int | None = None
    detail: str | None = None
