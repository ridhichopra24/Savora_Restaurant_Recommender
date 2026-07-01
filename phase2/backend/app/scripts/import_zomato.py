"""
Import real Bangalore restaurants from the Kaggle Zomato dataset.

Dataset: https://www.kaggle.com/datasets/himanshupoddar/zomato-bangalore-restaurants
Download 'zomato.csv' and place it at:  backend/data/zomato.csv

What this does:
  - Reads the messy real CSV and cleans ratings/costs/cuisines.
  - Maps each Zomato 'location' (locality) to coordinates we know.
  - De-duplicates restaurants (the raw file repeats rows per listing type).
  - Generates synthetic users + ratings + reviews so the recommender has the
    user-level signal the CSV doesn't contain.
  - Commits in small batches (cloud-DB friendly).

Usage:
    python -m app.scripts.import_zomato            # ~600 restaurants
    python -m app.scripts.import_zomato --limit 1200
"""
import os
import re
import sys
import random

import pandas as pd

from app.database.session import Base, SessionLocal, engine
from app.models import Restaurant, User, Rating, Review
from app.ml.images import build_images
from app.scripts.indian_data import (
    CITY_LOCALITIES, CUISINE_DISHES, POSITIVE_REVIEWS, NEUTRAL_REVIEWS,
    NEGATIVE_REVIEWS, INDIAN_FIRST_NAMES, INDIAN_LAST_NAMES,
)

random.seed(42)

CSV_PATH = os.path.join("data", "zomato.csv")
BATCH = 100

# Build a locality -> (lat, lon) lookup from our known Bangalore localities,
# matched case-insensitively against the dataset's 'location' column.
_BLR = {loc.lower(): (lat, lon) for loc, lat, lon in CITY_LOCALITIES["Bangalore"]}
_BLR_CENTER = (12.9716, 77.5946)


def _coords_for(location: str):
    if not isinstance(location, str):
        return _BLR_CENTER
    key = location.strip().lower()
    # exact or partial match against known localities
    if key in _BLR:
        return _BLR[key]
    for loc, coords in _BLR.items():
        if loc in key or key in loc:
            return coords
    return _BLR_CENTER


def clean_rate(val):
    if not isinstance(val, str):
        return None
    val = val.strip()
    if val in ("NEW", "-", "", "nan"):
        return None
    m = re.match(r"([0-9.]+)", val)
    return float(m.group(1)) if m else None


def clean_cost(val):
    if val is None:
        return None
    s = str(val).replace(",", "").strip()
    try:
        return float(s)
    except ValueError:
        return None


def cost_to_price_range(cost):
    if cost is None:
        return "\u20b9\u20b9"
    if cost < 400:
        return "\u20b9"
    if cost < 800:
        return "\u20b9\u20b9"
    if cost < 1500:
        return "\u20b9\u20b9\u20b9"
    return "\u20b9\u20b9\u20b9\u20b9"


def primary_cuisine(cuisines):
    if not isinstance(cuisines, str) or not cuisines.strip():
        return "Multi-cuisine"
    return cuisines.split(",")[0].strip()


def _dishes_for(cuisine, dish_liked):
    if isinstance(dish_liked, str) and dish_liked.strip():
        dishes = [d.strip() for d in dish_liked.split(",") if d.strip()][:4]
        if dishes:
            return dishes
    return CUISINE_DISHES.get(cuisine, ["Thali", "Biryani", "Dosa"])[:4]


def _review_text(cuisine, locality, dish):
    bucket = random.choices(
        [POSITIVE_REVIEWS, NEUTRAL_REVIEWS, NEGATIVE_REVIEWS],
        weights=[0.6, 0.25, 0.15])[0]
    return random.choice(bucket).format(
        dish=dish, cuisine=cuisine, city="Bangalore", locality=locality)


def _commit_in_batches(db, rows, label):
    for start in range(0, len(rows), BATCH):
        db.add_all(rows[start:start + BATCH])
        db.commit()
        print(f"  {label}: {min(start + BATCH, len(rows))}/{len(rows)}")


def run(limit=600, n_users=300, n_ratings=3000, n_reviews=4000):
    if not os.path.exists(CSV_PATH):
        print(f"ERROR: {CSV_PATH} not found.")
        print("Download 'zomato.csv' from the Kaggle Zomato Bangalore dataset")
        print("and place it at backend/data/zomato.csv, then re-run.")
        sys.exit(1)

    print("Reading CSV...")
    df = pd.read_csv(CSV_PATH)

    # Deduplicate on name+location (raw file repeats per listing type)
    df = df.drop_duplicates(subset=["name", "location"]).reset_index(drop=True)
    # Keep rows with a usable name
    df = df[df["name"].notna()]
    print(f"{len(df)} unique restaurants after dedup; importing up to {limit}.")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        print("Clearing existing data...")
        for table in (Review, Rating, Restaurant, User):
            db.query(table).delete()
        db.commit()

        # ---- Restaurants from CSV ----
        restaurants = []
        used = set()
        for _, row in df.iterrows():
            if len(restaurants) >= limit:
                break
            name = str(row["name"]).strip()
            location = row.get("location")
            key = (name.lower(), str(location).lower())
            if key in used:
                continue
            used.add(key)

            cuisine = primary_cuisine(row.get("cuisines"))
            cost = clean_cost(row.get("approx_cost(for two people)"))
            rate = clean_rate(row.get("rate"))
            lat, lon = _coords_for(location)
            locality = str(location).strip() if isinstance(location, str) else "Bangalore"
            dishes = _dishes_for(cuisine, row.get("dish_liked"))

            restaurants.append(Restaurant(
                name=name,
                cuisine=cuisine,
                description=f"{cuisine} restaurant in {locality}, Bangalore. "
                            f"Known for {dishes[0]}." if dishes else f"{cuisine} place in {locality}.",
                tags=[t for t in [
                    "online-order" if str(row.get("online_order")).strip() == "Yes" else None,
                    "table-booking" if str(row.get("book_table")).strip() == "Yes" else None,
                ] if t],
                price_range=cost_to_price_range(cost),
                city="Bangalore",
                locality=locality,
                address=str(row.get("address", locality))[:300],
                latitude=lat + random.uniform(-0.006, 0.006),
                longitude=lon + random.uniform(-0.006, 0.006),
                rating=rate if rate is not None else round(random.uniform(3.2, 4.2), 1),
                is_vegetarian=None,
                popular_dishes=dishes,
            ))
        _commit_in_batches(db, restaurants, "restaurants")

        # Images
        print("Attaching images...")
        for start in range(0, len(restaurants), BATCH):
            for r in restaurants[start:start + BATCH]:
                imgs = build_images(r.id, r.cuisine)
                r.images = imgs
                r.image_url = imgs["cover"]
            db.commit()

        # ---- Synthetic users (CSV has no per-user data) ----
        print(f"Creating {n_users} users...")
        users = []
        for i in range(n_users):
            loc, lat, lon = random.choice(CITY_LOCALITIES["Bangalore"])
            fn, ln = random.choice(INDIAN_FIRST_NAMES), random.choice(INDIAN_LAST_NAMES)
            users.append(User(
                username=f"{fn.lower()}{ln.lower()}{i}",
                email=f"{fn.lower()}.{ln.lower()}{i}@example.in",
                city="Bangalore", latitude=lat, longitude=lon,
                preferred_cuisines=random.sample(
                    [r.cuisine for r in random.sample(restaurants, min(5, len(restaurants)))], k=2),
                preferred_price_range=random.choice(["\u20b9", "\u20b9\u20b9", "\u20b9\u20b9\u20b9"]),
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
            dish = (r.popular_dishes or ["food"])[0]
            text = _review_text(r.cuisine, r.locality, dish)
            s = analyze_review(text)
            reviews.append(Review(user_id=random.choice(user_ids), restaurant_id=ri,
                                  review_text=text, sentiment_score=s["score"],
                                  sentiment_label=s["label"]))
        _commit_in_batches(db, reviews, "reviews")

        print(f"\nDone. Imported {len(restaurants)} real Bangalore restaurants, "
              f"{n_users} users, {len(ratings)} ratings, {n_reviews} reviews.")
    except Exception as e:
        db.rollback()
        print("Import failed:", e)
        raise
    finally:
        db.close()


if __name__ == "__main__":
    limit = 600
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    run(limit=limit)
