"""
Compute and store sentence-transformer embeddings for every restaurant.

Usage:
    python -m app.scripts.train_content_model
"""
from app.database.session import SessionLocal
from app.models import Restaurant
from app.ml.content_model import build_document, embed_batch


def run(batch_size: int = 128):
    db = SessionLocal()
    try:
        restaurants = db.query(Restaurant).all()
        print(f"Embedding {len(restaurants)} restaurants...")
        for start in range(0, len(restaurants), batch_size):
            batch = restaurants[start:start + batch_size]
            docs = [build_document(r.cuisine, r.description, r.tags) for r in batch]
            vectors = embed_batch(docs)
            for r, vec in zip(batch, vectors):
                r.embedding_vector = vec
            db.commit()
            print(f"  embedded {min(start + batch_size, len(restaurants))}/{len(restaurants)}")
        print("Content embeddings stored.")
    finally:
        db.close()


if __name__ == "__main__":
    run()
