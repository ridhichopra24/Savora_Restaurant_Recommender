# 🍽️ Savora — AI Restaurant Discovery Platform (Final)

An AI-powered restaurant discovery app for Indian cities, with real accounts,
onboarding, recommendation modes, and a hybrid recommendation engine.

## Features in this build

- **Real accounts** — JWT signup/login, refresh tokens, bcrypt-hashed passwords.
- **Onboarding wizard** — captures cuisines, budget, diet, spice → cold-start recs.
- **Indian data** — Bangalore-weighted synthetic data, OR import real Bangalore
  restaurants from the Kaggle Zomato dataset.
- **Cuisine-specific images** — each restaurant gets a unique deterministic image set.
- **Real geolocation** — "nearby" uses the browser's actual location.
- **Recommendation modes** — Balanced, Nearby, Foodie, Top Rated, Budget, Trending.
- **Hybrid engine** — collaborative (SVD) + content (embeddings) + sentiment (VADER)
  + location (Haversine), each explained in plain language.
- **Analytics dashboard** with charts.

---

## Prerequisites
- Python 3.10+, Node.js 18+
- A PostgreSQL database — local, or a free **Neon** cloud database (recommended).

---

## Setup (Windows, local backend + Neon database)

### 1. Database
Create a Neon project at https://neon.tech and copy the **pooled** connection string.

### 2. Backend
```powershell
cd phase2\backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt        # includes the bcrypt==4.0.1 fix
copy .env.example .env
notepad .env                           # paste your Neon DATABASE_URL
```
Create the tables:
```powershell
alembic upgrade head
```

### 3. Seed data — choose ONE

**Option A — Synthetic Indian data (no download):**
```powershell
python -m app.scripts.seed_data
```

**Option B — Real Bangalore restaurants (Kaggle Zomato):**
1. Download `zomato.csv` from
   https://www.kaggle.com/datasets/himanshupoddar/zomato-bangalore-restaurants
2. Put it at `phase2\backend\data\zomato.csv`
3. Run:
```powershell
python -m app.scripts.import_zomato
```

### 4. Train models
```powershell
python -m app.scripts.retrain_models
```

### 5. Run the API
```powershell
uvicorn app.main:app --reload
```
API docs at http://localhost:8000/docs

### 6. Frontend (second terminal)
```powershell
cd phase2\frontend
npm install
copy .env.example .env
npm run dev
```
Open http://localhost:5173.

---

## Using the app
1. **Sign up** -> complete the **onboarding wizard**.
2. Allow **location access** (or it defaults to Bangalore).
3. On **Discover**, use the **mode bar** to re-rank recommendations instantly.
4. Open any restaurant for its detail page and sentiment breakdown.
5. Visit **Dashboard** for analytics.

---

## Recommendation modes

| Mode | Emphasis |
|------|----------|
| Balanced | A bit of everything (default) |
| Nearby | Distance dominates |
| Foodie | Cuisine match + reviews |
| Top Rated | Predicted rating + sentiment |
| Budget | Adds a price-fit boost to your budget |
| Trending | Popularity patterns |

Each mode re-weights the four hybrid signals (all weight sets sum to 1.0).

---

## Common issues
- **"Failed to fetch" on signup/login** — backend isn't running or crashed.
  Confirm http://localhost:8000/docs loads.
- **bcrypt error** — fixed via `bcrypt==4.0.1` in requirements; if it recurs run
  `pip install "bcrypt==4.0.1"`.
- **Neon "server closed the connection" while seeding** — scripts commit in small
  batches with modest volumes to stay within free-tier limits.
- **Schema errors after an update** — reset a dev DB (Neon SQL editor):
  `DROP SCHEMA public CASCADE; CREATE SCHEMA public;` then `alembic upgrade head`.

---

## Docs
- `API_DOCUMENTATION.md` — endpoints
- `DEPLOYMENT.md` — production notes
- `UPGRADE_GUIDE.md` — Indian + auth migration details
