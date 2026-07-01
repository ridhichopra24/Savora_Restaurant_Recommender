"""Track user interactions (impressions, clicks, bookmarks, visits, ratings)."""
from sqlalchemy.orm import Session

from app.models import UserInteraction

VALID_TYPES = {"view", "click", "bookmark", "order", "visit"}


class InteractionService:
    @staticmethod
    def record(db: Session, user_id: int, restaurant_id: int, interaction_type: str):
        if interaction_type not in VALID_TYPES:
            raise ValueError(
                f"Invalid interaction_type '{interaction_type}'. "
                f"Must be one of {sorted(VALID_TYPES)}."
            )
        row = UserInteraction(
            user_id=user_id,
            restaurant_id=restaurant_id,
            interaction_type=interaction_type,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        return row

    @staticmethod
    def ctr(db: Session) -> float:
        """Click-through rate across all interactions (clicks / impressions)."""
        views = db.query(UserInteraction).filter(
            UserInteraction.interaction_type == "view").count()
        clicks = db.query(UserInteraction).filter(
            UserInteraction.interaction_type == "click").count()
        return round(clicks / views, 4) if views else 0.0
