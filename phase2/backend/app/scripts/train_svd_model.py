"""
Train the SVD collaborative-filtering model on stored ratings and save it.

Usage:
    python -m app.scripts.train_svd_model
"""
import os

import numpy as np

from app.config import settings
from app.database.session import SessionLocal
from app.models import Rating
from app.ml.svd_model import SVDRecommender


def run():
    db = SessionLocal()
    try:
        rows = db.query(Rating.user_id, Rating.restaurant_id, Rating.rating).all()
        samples = [(u, i, float(r)) for u, i, r in rows]
        if not samples:
            print("No ratings to train on. Seed the database first.")
            return
        print(f"Training SVD on {len(samples)} ratings...")

        # Hold out 20% for a quick RMSE check
        rng = np.random.default_rng(42)
        rng.shuffle(samples)
        split = int(len(samples) * 0.8)
        train, test = samples[:split], samples[split:]

        model = SVDRecommender(n_factors=50, n_epochs=30).fit(train)

        preds = np.array([model.predict(u, i) for u, i, _ in test])
        actual = np.array([r for _, _, r in test])
        rmse = float(np.sqrt(np.mean((preds - actual) ** 2)))
        mae = float(np.mean(np.abs(preds - actual)))
        print(f"Holdout RMSE={rmse:.3f}  MAE={mae:.3f}")

        # Retrain on all data before saving (more signal for production)
        model = SVDRecommender(n_factors=50, n_epochs=30).fit(samples)
        path = os.path.join(settings.model_dir, "svd_model.pkl")
        model.save(path)
        print(f"Saved SVD model to {path}")
    finally:
        db.close()


if __name__ == "__main__":
    run()
