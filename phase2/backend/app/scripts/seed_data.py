"""
Generate realistic INDIAN seed data (batched + cloud-friendly).

Defaults are sized for a free cloud database (Neon): smaller volumes and small
committed batches so a dropped connection can't lose a large uncommitted chunk.

Usage:
    python -m app.scripts.seed_data
    python -m app.scripts.seed_data --full   (large dataset, local DB only)
"""
import sys
import random

from app.database.session import Base, SessionLocal, engine
from app.models import Restaurant, User, Rating, Review
from app.ml.images import build_images
from app.scripts.indian_data import (
    CITY_LOCALITIES, CUISINES, NAME_PREFIX, NAME_SUFFIX, CUISINE_DISHES,
    POSITIVE_REVIEWS, NEUTRAL_REVIEWS, NEGATIVE_REVIEWS,
    INDIAN_FIRST_NAMES, INDIAN_LAST_NAMES,
)

random.seed(42)

PRICE_RANGES = ["\u20b9", "\u20b9\u20b9", "\u20b9\u20b9\u20b9", "\u20b9\u20b9\u20b9\u20b9"]
VEG_CUISINES = {"South Indian", "Gujarati", "Street Food", "Desserts", "Cafe"}

BATCH = 100  # rows per commit — keeps each network round-trip small


def _weighted_cities(n):
    cities = list(CITY_LOCALITIES.keys())
    others = [c for c in cities if c != "Bangalore"]
    picks = []
    for _ in range(n):
        picks.append("Bangalore" if random.random() < 0.40 else random.choice(others))
    return picks


def _make_name(used):
    for _ in range(80):
        name = f"{random.choice(NAME_PREFIX)} {random.choice(NAME_SUFFIX)}"
        if name not in used:
            used.add(name)
            return name
    name = f"{random.choice(NAME_PREFIX)} {random.choice(NAME_SUFFIX)} {random.randint(2, 999)}"
    used.add(name)
    return name


def _review_text(cuisine, city, locality):
    bucket = random.choices(
        [POSITIVE_REVIEWS, NEUTRAL_REVIEWS, NEGATIVE_REVIEWS],
        weights=[0.6, 0.25, 0.15])[0]
    dish = random.choice(CUISINE_DISHES[cuisine])
    return random.choice(bucket).format(dish=dish, cuisine=cuisine, city=city, locality=locality)


def _commit_in_batches(db, rows, label):
    """Add rows in small batches, committing each, so cloud DBs stay happy."""
    for start in range(0, len(rows), BATCH):
        db.add_all(rows[start:start + BATCH])
        db.commit()
        print(f"  {label}: {min(start + BATCH, len(rows))}/{len(rows)}")


def seed(n_restaurants=300, n_users=300, n_ratings=3000, n_reviews=4000):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        print("Clearing existing data...")
        for table in (Review, Rating, Restaurant, User):
            db.query(table).delete()
        db.commit()

        # ---- Restaurants ----
        print(f"Creating {n_restaurants} restaurants...")
        used_names = set()
        cities = _weighted_cities(n_restaurants)
        restaurants = []
        for city in cities:
            locality, lat, lon = random.choice(CITY_LOCALITIES[city])
            cuisine = random.choice(CUISINES)
            dishes = random.sample(CUISINE_DISHES[cuisine], k=min(4, len(CUISINE_DISHES[cuisine])))
            is_veg = 1 if (cuisine in VEG_CUISINES or random.random() < 0.35) else 0
            restaurants.append(Restaurant(
                name=_make_name(used_names),
                cuisine=cuisine,
                description=f"Popular {cuisine} spot in {locality}, {city}, known for "
                            f"{dishes[0]} and {dishes[1]}.",
                tags=random.sample(
                    ["family-friendly", "romantic", "casual", "rooftop", "pure-veg",
                     "buffet", "late-night", "budget", "fine-dining", "outdoor-seating"],
                    k=random.randint(2, 4)),
                price_range=random.choice(PRICE_RANGES),
                city=city, locality=locality,
                address=f"{random.randint(1, 300)}, {locality}, {city}",
                latitude=lat + random.uniform(-0.012, 0.012),
                longitude=lon + random.uniform(-0.012, 0.012),
                rating=round(random.uniform(3.2, 4.9), 1),
                is_vegetarian=is_veg, popular_dishes=dishes,
            ))
        _commit_in_batches(db, restaurants, "restaurants")

        # Attach images (ids now exist); commit in batches
        print("Attaching images...")
        for start in range(0, len(restaurants), BATCH):
            for r in restaurants[start:start + BATCH]:
                imgs = build_images(r.id, r.cuisine)
                r.images = imgs
                r.image_url = imgs["cover"]
            db.commit()

        # ---- Users ----
        print(f"Creating {n_users} users...")
        users = []
        for i in range(n_users):
            city = random.choice(list(CITY_LOCALITIES.keys()))
            locality, lat, lon = random.choice(CITY_LOCALITIES[city])
            fn, ln = random.choice(INDIAN_FIRST_NAMES), random.choice(INDIAN_LAST_NAMES)
            users.append(User(
                username=f"{fn.lower()}{ln.lower()}{i}",
                email=f"{fn.lower()}.{ln.lower()}{i}@example.in",
                city=city, latitude=lat, longitude=lon,
                preferred_cuisines=random.sample(CUISINES, k=random.randint(1, 3)),
                preferred_price_range=random.choice(PRICE_RANGES),
                dietary_preference=random.choice(["veg", "non-veg", "eggetarian"]),
                spice_preference=random.choice(["mild", "medium", "spicy"]),
                onboarded=1,
            ))
        _commit_in_batches(db, users, "users")

        rest_ids = [r.id for r in restaurants]
        user_ids = [u.id for u in users]

        # ---- Ratings ----
        print(f"Creating up to {n_ratings} ratings...")
        seen = set()
        ratings = []
        attempts = 0
        while len(ratings) < n_ratings and attempts < n_ratings * 3:
            attempts += 1
            u, ri = random.choice(user_ids), random.choice(rest_ids)
            if (u, ri) in seen:
                continue
            seen.add((u, ri))
            ratings.append(Rating(user_id=u, restaurant_id=ri, rating=float(random.randint(1, 5))))
        _commit_in_batches(db, ratings, "ratings")

        # ---- Reviews ----
        print(f"Creating {n_reviews} reviews...")
        from app.services.sentiment.sentiment_service import analyze_review
        rlookup = {r.id: r for r in restaurants}
        reviews = []
        for _ in range(n_reviews):
            ri = random.choice(rest_ids)
            r = rlookup[ri]
            text = _review_text(r.cuisine, r.city, r.locality)
            s = analyze_review(text)
            reviews.append(Review(user_id=random.choice(user_ids), restaurant_id=ri,
                                  review_text=text, sentiment_score=s["score"],
                                  sentiment_label=s["label"]))
        _commit_in_batches(db, reviews, "reviews")

        bglr = sum(1 for c in cities if c == "Bangalore")
        print(f"\nDone. Seeded {n_restaurants} Indian restaurants ({bglr} in Bangalore), "
              f"{n_users} users, {len(ratings)} ratings, {n_reviews} reviews.")
    except Exception as e:
        db.rollback()
        print("Seeding failed:", e)
        raise
    finally:
        db.close()


if __name__ == "__main__":
    if "--full" in sys.argv:
        seed(n_restaurants=1000, n_users=1000, n_ratings=10000, n_reviews=20000)
    else:
        seed()
