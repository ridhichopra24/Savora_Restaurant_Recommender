"""
Run the full retraining pipeline end-to-end:
  1. process reviews -> sentiment aggregates
  2. content embeddings
  3. SVD collaborative model

Usage:
    python -m app.scripts.retrain_models

Schedule on Windows with Task Scheduler, or on Linux with cron, e.g. nightly:
    0 3 * * *  cd /path/to/backend && python -m app.scripts.retrain_models
"""
from app.scripts import process_reviews, train_content_model, train_svd_model


def run():
    print("=== [1/3] Processing reviews ===")
    process_reviews.run()
    print("=== [2/3] Training content embeddings ===")
    train_content_model.run()
    print("=== [3/3] Training SVD model ===")
    train_svd_model.run()
    print("=== Retraining complete ===")


if __name__ == "__main__":
    run()
