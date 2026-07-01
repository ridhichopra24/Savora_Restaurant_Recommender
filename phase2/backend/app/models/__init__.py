from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Float, Text, DateTime, ForeignKey, JSON, Index
)
from sqlalchemy.orm import relationship

from app.database.session import Base


class Restaurant(Base):
    __tablename__ = "restaurants"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    cuisine = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=True)
    tags = Column(JSON, nullable=True)               # list[str]
    price_range = Column(String(10), nullable=False, index=True)
    city = Column(String(100), nullable=False, index=True)
    address = Column(String(300), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    rating = Column(Float, nullable=False, default=0.0, index=True)
    image_url = Column(String(500), nullable=True)
    images = Column(JSON, nullable=True)   # {cover, thumbnail, gallery[], fallback}
    locality = Column(String(120), nullable=True, index=True)
    is_vegetarian = Column(Integer, nullable=True)   # 1 = pure veg, 0 = non-veg
    popular_dishes = Column(JSON, nullable=True)     # list[str]

    # ML-derived columns
    embedding_vector = Column(JSON, nullable=True)    # list[float], 384-dim
    average_sentiment = Column(Float, nullable=True)
    food_sentiment = Column(Float, nullable=True)
    service_sentiment = Column(Float, nullable=True)
    ambience_sentiment = Column(Float, nullable=True)
    pricing_sentiment = Column(Float, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    ratings = relationship("Rating", back_populates="restaurant", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="restaurant", cascade="all, delete-orphan")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), nullable=False, unique=True, index=True)
    email = Column(String(200), nullable=False, unique=True)
    password_hash = Column(String(255), nullable=True)   # null for seeded demo users
    profile_image = Column(String(500), nullable=True)
    city = Column(String(100), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)

    # Onboarding preferences
    preferred_cuisines = Column(JSON, nullable=True)       # list[str]
    preferred_price_range = Column(String(10), nullable=True)
    dietary_preference = Column(String(30), nullable=True)  # veg/non-veg/vegan/eggetarian
    spice_preference = Column(String(20), nullable=True)    # mild/medium/spicy
    favorite_dishes = Column(JSON, nullable=True)           # list[str]
    onboarded = Column(Integer, nullable=False, default=0)  # 0/1

    created_at = Column(DateTime, default=datetime.utcnow)

    ratings = relationship("Rating", back_populates="user", cascade="all, delete-orphan")
    reviews = relationship("Review", back_populates="user", cascade="all, delete-orphan")


class Rating(Base):
    __tablename__ = "ratings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    rating = Column(Float, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="ratings")
    restaurant = relationship("Restaurant", back_populates="ratings")

    __table_args__ = (Index("ix_ratings_user_restaurant", "user_id", "restaurant_id"),)


class Review(Base):
    __tablename__ = "reviews"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    review_text = Column(Text, nullable=False)
    sentiment_score = Column(Float, nullable=True)
    sentiment_label = Column(String(20), nullable=True)   # positive/neutral/negative
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="reviews")
    restaurant = relationship("Restaurant", back_populates="reviews")


class UserInteraction(Base):
    __tablename__ = "user_interactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    restaurant_id = Column(Integer, ForeignKey("restaurants.id"), nullable=False, index=True)
    interaction_type = Column(String(20), nullable=False)   # view/click/bookmark/order/visit
    created_at = Column(DateTime, default=datetime.utcnow)

    __table_args__ = (Index("ix_interactions_user_type", "user_id", "interaction_type"),)
