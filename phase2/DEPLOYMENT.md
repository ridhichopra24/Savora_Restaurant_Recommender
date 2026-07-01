# Deployment Guide — Savora Phase 2

## Local development

See `README.md` for the local (Windows) and Docker quick-start. This document
covers production concerns.

---

## Docker deployment

The included `docker-compose.yml` brings up three services: `db` (PostgreSQL 18),
`backend` (FastAPI/Uvicorn), and `frontend` (Vite).

```bash
docker compose up --build -d
docker compose exec backend alembic upgrade head
docker compose exec backend python -m app.scripts.seed_data
docker compose exec backend python -m app.scripts.retrain_models
```

### Production hardening checklist

- **Frontend**: build static assets (`npm run build`) and serve via Nginx or a CDN
  instead of the Vite dev server. Replace the frontend Dockerfile's `CMD` with a
  build + `nginx` stage.
- **Backend**: run Uvicorn behind Gunicorn with multiple workers, e.g.
  `gunicorn app.main:app -k uvicorn.workers.UvicornWorker -w 4`.
- **CORS**: set `CORS_ORIGINS` to your real frontend domain, not `localhost`.
- **Secrets**: move `DATABASE_URL` and any keys into a secrets manager or `.env`
  that is never committed.
- **Database**: use a managed Postgres (RDS, Cloud SQL, Neon) and set
  `pool_pre_ping` (already on) plus a sane pool size.
- **Model artifacts**: `app/ml/artifacts/svd_model.pkl` must persist across deploys.
  Mount a volume or store in object storage and load at startup.

---

## Model lifecycle

The embedding model (`all-MiniLM-L6-v2`, ~90 MB) and PyTorch download on first use.
In Docker, pre-download during the image build to avoid slow cold starts:

```dockerfile
RUN python -c "from sentence_transformers import SentenceTransformer; \
    SentenceTransformer('all-MiniLM-L6-v2')"
RUN python -c "import nltk; nltk.download('vader_lexicon')"
```

(VADER ships its lexicon with `vaderSentiment`, so the NLTK download is only needed
if you switch to NLTK's own VADER.)

### Scheduled retraining

Retrain as ratings/reviews accumulate. Example cron (Linux host):

```
0 3 * * *  cd /srv/savora/backend && /srv/venv/bin/python -m app.scripts.retrain_models
```

On Windows, use Task Scheduler to run `python -m app.scripts.retrain_models` in the
backend directory with the venv activated.

---

## Scaling notes

- **Content similarity** currently loads all embeddings into memory per request.
  For >50k restaurants, move embeddings into a vector index (FAISS, pgvector, or
  Qdrant) and query top-k there.
- **SVD** is retrained in full each run. For very large rating sets, switch to
  incremental updates or a scheduled batch job on a worker, not the web process.
- **Sentiment** is precomputed and stored, so read paths stay fast.

---

## Environment variables

| Variable | Service | Example |
|----------|---------|---------|
| `DATABASE_URL` | backend | `postgresql://user:pass@host:5432/restaurant_db` |
| `CORS_ORIGINS` | backend | `https://savora.example.com` |
| `MODEL_DIR` | backend | `app/ml/artifacts` |
| `EMBEDDING_MODEL` | backend | `all-MiniLM-L6-v2` |
| `VITE_API_BASE_URL` | frontend | `https://api.savora.example.com` |
