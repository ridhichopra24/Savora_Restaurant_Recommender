# Savora — Upgrade Guide (Indian Data + Auth + Geolocation)

This update transforms Savora from a demo into a real product:

- **Indian restaurant data** — 1000 restaurants across 9 cities (40% Bangalore),
  with real localities, Indian names, dishes, and review text.
- **Cuisine-specific images** — each restaurant gets a unique, deterministic image
  set (cover + thumbnail + 4-image gallery) with a labeled fallback.
- **Real accounts** — JWT signup/login, refresh tokens, hashed passwords.
- **Onboarding wizard** — captures cuisines, budget, diet, spice level → used for
  cold-start recommendations before you've rated anything.
- **Browser geolocation** — "nearby" now uses your actual location (falls back to
  Bangalore if you decline).

---

## What changed (files)

**Backend**
- `app/scripts/indian_data.py` — NEW: cities, localities, names, dishes, reviews
- `app/scripts/seed_data.py` — REWRITTEN for Indian data
- `app/ml/images.py` — NEW: deterministic image system
- `app/models/__init__.py` — added auth + onboarding columns, restaurant images/locality
- `app/services/security.py` — NEW: bcrypt hashing + JWT
- `app/services/auth_deps.py` — NEW: current-user dependency
- `app/api/auth.py` — NEW: signup/login/refresh/me/onboarding/profile
- `app/schemas/auth.py` — NEW: auth schemas
- `app/services/recommendation/hybrid_rec.py` — cold-start via preferences
- `alembic/versions/0001_initial.py` — updated schema

**Frontend**
- `src/hooks/useAuth.jsx`, `src/hooks/useGeolocation.js` — NEW
- `src/pages/Login.jsx`, `Signup.jsx`, `Onboarding.jsx` — NEW
- `src/services/api.js` — token handling + refresh
- `src/App.jsx`, `src/main.jsx` — auth-aware routing
- `src/components/RecommendationCard.jsx`, `src/pages/Recommendations.jsx` — updated

---

## How to apply on your machine

You're on a fresh Neon database, so this is clean. In the **backend** folder with
your `(venv)` active:

```powershell
# 1. Install the new auth dependencies
pip install -r requirements.txt

# 2. Reset the schema to the new shape.
#    Easiest on a dev DB: drop and recreate all tables.
alembic downgrade base
alembic upgrade head

# 3. Re-seed with Indian data (clears old data automatically)
python -m app.scripts.seed_data

# 4. Re-train models on the new data
python -m app.scripts.retrain_models

# 5. Run the API
uvicorn app.main:app --reload
```

> If `alembic downgrade base` errors because tables were created outside Alembic,
> just drop the database in Neon's SQL editor (`DROP SCHEMA public CASCADE;
> CREATE SCHEMA public;`) and run `alembic upgrade head` fresh.

**Frontend** — no new packages needed:

```powershell
npm run dev
```

---

## New user flow

1. Open the app → you're sent to **/login**.
2. Click **Sign up**, create an account.
3. The **onboarding wizard** asks for cuisines, budget, diet, spice.
4. You land on **Discover**, which now greets you by name, asks for location
   permission, and recommends Indian restaurants based on what you chose —
   even before you've rated anything.

---

## Notes

- `JWT_SECRET` in `.env` defaults to a placeholder. For anything beyond local dev,
  set a long random string.
- Images use placeholder/stock services (picsum + placehold.co) and require
  internet to display, but always fall back to a labeled cuisine image.
- Seeded users have no passwords (`password_hash` is null) — they exist only to
  power collaborative filtering. You log in as your own real account.
