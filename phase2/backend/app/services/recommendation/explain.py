"""Generate human-readable reasons for each recommendation."""
from app.models import Restaurant, User


def generate_explanation(
    user: User,
    restaurant: Restaurant,
    *,
    collaborative_score: float | None = None,
    predicted_rating: float | None = None,
    content_score: float | None = None,
    sentiment_score: float | None = None,
    distance_km: float | None = None,
    similar_to_name: str | None = None,
    mode_label: str | None = None,
) -> list[str]:
    reasons = []

    if mode_label:
        reasons.append(f"Matches your {mode_label} mode.")

    if user and user.preferred_cuisines and restaurant.cuisine in user.preferred_cuisines:
        reasons.append(f"You told us you love {restaurant.cuisine} food.")

    if predicted_rating is not None and predicted_rating >= 4.0:
        reasons.append(
            f"Users with similar preferences rated this restaurant {predicted_rating:.1f}/5."
        )

    if content_score is not None and content_score >= 0.6 and similar_to_name:
        reasons.append(f"This restaurant is similar to {similar_to_name}, which you liked.")

    if restaurant.food_sentiment is not None and restaurant.food_sentiment >= 0.5:
        reasons.append("This restaurant has exceptionally positive food reviews.")
    elif sentiment_score is not None and sentiment_score >= 0.5:
        reasons.append("This restaurant has very positive reviews overall.")

    if restaurant.service_sentiment is not None and restaurant.service_sentiment >= 0.5:
        reasons.append("Diners praise the service here.")

    if distance_km is not None and distance_km <= 3.0:
        reasons.append(f"This restaurant is only {distance_km:.1f} km away.")

    if not reasons:
        reasons.append(f"A well-rated {restaurant.cuisine} option you haven't tried yet.")
    return reasons
