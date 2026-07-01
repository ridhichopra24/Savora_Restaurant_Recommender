"""Aggregate metrics for the analytics dashboard."""
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models import Restaurant, User, Rating, Review, UserInteraction
from app.services.interaction_service import InteractionService


class AnalyticsService:
    @staticmethod
    def top_cuisines(db: Session, limit: int = 10):
        rows = (db.query(Restaurant.cuisine, func.count(Restaurant.id))
                .group_by(Restaurant.cuisine)
                .order_by(func.count(Restaurant.id).desc()).limit(limit).all())
        return [{"cuisine": c, "count": n} for c, n in rows]

    @staticmethod
    def top_restaurants(db: Session, limit: int = 10):
        rows = (db.query(Restaurant.name, Restaurant.rating)
                .order_by(Restaurant.rating.desc()).limit(limit).all())
        return [{"name": n, "rating": r} for n, r in rows]

    @staticmethod
    def most_active_users(db: Session, limit: int = 10):
        rows = (db.query(User.username, func.count(UserInteraction.id))
                .join(UserInteraction, UserInteraction.user_id == User.id)
                .group_by(User.username)
                .order_by(func.count(UserInteraction.id).desc()).limit(limit).all())
        return [{"username": u, "interactions": n} for u, n in rows]

    @staticmethod
    def average_rating(db: Session):
        avg = db.query(func.avg(Rating.rating)).scalar()
        return round(float(avg), 3) if avg is not None else None

    @staticmethod
    def sentiment_distribution(db: Session):
        rows = (db.query(Review.sentiment_label, func.count(Review.id))
                .group_by(Review.sentiment_label).all())
        return {label or "unknown": n for label, n in rows}

    @staticmethod
    def interaction_distribution(db: Session):
        rows = (db.query(UserInteraction.interaction_type, func.count(UserInteraction.id))
                .group_by(UserInteraction.interaction_type).all())
        return {t: n for t, n in rows}

    @classmethod
    def dashboard(cls, db: Session):
        return {
            "top_cuisines": cls.top_cuisines(db),
            "top_restaurants": cls.top_restaurants(db),
            "most_active_users": cls.most_active_users(db),
            "average_rating": cls.average_rating(db),
            "sentiment_distribution": cls.sentiment_distribution(db),
            "interaction_distribution": cls.interaction_distribution(db),
            "recommendation_ctr": InteractionService.ctr(db),
        }
