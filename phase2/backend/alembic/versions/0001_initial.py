"""initial schema (Indian + auth)

Revision ID: 0001_initial
Revises:
Create Date: 2026-06-25
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "restaurants",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("name", sa.String(200), nullable=False),
        sa.Column("cuisine", sa.String(100), nullable=False),
        sa.Column("description", sa.Text),
        sa.Column("tags", sa.JSON),
        sa.Column("price_range", sa.String(10), nullable=False),
        sa.Column("city", sa.String(100), nullable=False),
        sa.Column("locality", sa.String(120)),
        sa.Column("address", sa.String(300), nullable=False),
        sa.Column("latitude", sa.Float, nullable=False),
        sa.Column("longitude", sa.Float, nullable=False),
        sa.Column("rating", sa.Float, nullable=False, server_default="0"),
        sa.Column("image_url", sa.String(500)),
        sa.Column("images", sa.JSON),
        sa.Column("is_vegetarian", sa.Integer),
        sa.Column("popular_dishes", sa.JSON),
        sa.Column("embedding_vector", sa.JSON),
        sa.Column("average_sentiment", sa.Float),
        sa.Column("food_sentiment", sa.Float),
        sa.Column("service_sentiment", sa.Float),
        sa.Column("ambience_sentiment", sa.Float),
        sa.Column("pricing_sentiment", sa.Float),
        sa.Column("created_at", sa.DateTime),
    )
    op.create_index("ix_restaurants_name", "restaurants", ["name"])
    op.create_index("ix_restaurants_cuisine", "restaurants", ["cuisine"])
    op.create_index("ix_restaurants_city", "restaurants", ["city"])
    op.create_index("ix_restaurants_locality", "restaurants", ["locality"])

    op.create_table(
        "users",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("username", sa.String(100), nullable=False, unique=True),
        sa.Column("email", sa.String(200), nullable=False, unique=True),
        sa.Column("password_hash", sa.String(255)),
        sa.Column("profile_image", sa.String(500)),
        sa.Column("city", sa.String(100)),
        sa.Column("latitude", sa.Float),
        sa.Column("longitude", sa.Float),
        sa.Column("preferred_cuisines", sa.JSON),
        sa.Column("preferred_price_range", sa.String(10)),
        sa.Column("dietary_preference", sa.String(30)),
        sa.Column("spice_preference", sa.String(20)),
        sa.Column("favorite_dishes", sa.JSON),
        sa.Column("onboarded", sa.Integer, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime),
    )

    op.create_table(
        "ratings",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("restaurant_id", sa.Integer, sa.ForeignKey("restaurants.id"), nullable=False),
        sa.Column("rating", sa.Float, nullable=False),
        sa.Column("created_at", sa.DateTime),
    )

    op.create_table(
        "reviews",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("restaurant_id", sa.Integer, sa.ForeignKey("restaurants.id"), nullable=False),
        sa.Column("review_text", sa.Text, nullable=False),
        sa.Column("sentiment_score", sa.Float),
        sa.Column("sentiment_label", sa.String(20)),
        sa.Column("created_at", sa.DateTime),
    )

    op.create_table(
        "user_interactions",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("user_id", sa.Integer, sa.ForeignKey("users.id"), nullable=False),
        sa.Column("restaurant_id", sa.Integer, sa.ForeignKey("restaurants.id"), nullable=False),
        sa.Column("interaction_type", sa.String(20), nullable=False),
        sa.Column("created_at", sa.DateTime),
    )


def downgrade() -> None:
    op.drop_table("user_interactions")
    op.drop_table("reviews")
    op.drop_table("ratings")
    op.drop_table("users")
    op.drop_table("restaurants")
