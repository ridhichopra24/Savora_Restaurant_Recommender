# API Documentation — Savora Phase 2

Base URL (local): `http://localhost:8000`
Interactive docs: `http://localhost:8000/docs`

---

## Recommendations

### GET /recommendations/content/{restaurant_id}
Top 20 restaurants similar to the given one (content-based, embedding cosine similarity).

**Response**
```json
[
  {
    "restaurant": { "id": 42, "name": "...", "cuisine": "Italian", "...": "..." },
    "similarity_score": 0.8731
  }
]
```
`404` if the restaurant doesn't exist.

---

### GET /recommendations/collaborative/{user_id}
Top 20 restaurants by predicted rating from the SVD model.

**Response**
```json
[
  {
    "restaurant": { "id": 17, "name": "...", "...": "..." },
    "predicted_rating": 4.62,
    "collaborative_score": 0.924
  }
]
```
`503` if the SVD model hasn't been trained yet (run `app.scripts.train_svd_model`).

---

### GET /recommendations/hybrid/{user_id}
Top 20 hybrid recommendations with explanations. Uses the user's stored location.

**Response**
```json
[
  {
    "restaurant": { "id": 88, "name": "Bella Cucina", "cuisine": "Italian", "...": "..." },
    "final_score": 0.91,
    "distance_km": 1.8,
    "reasons": [
      "You frequently rate Italian restaurants highly.",
      "Users with similar preferences rated this restaurant 4.7/5.",
      "This restaurant is only 1.8 km away."
    ]
  }
]
```
`404` if the user has no candidate recommendations.

---

### POST /recommendations/location
Hybrid recommendations re-ranked around an explicit location.

**Request**
```json
{ "user_id": 1, "latitude": 40.7128, "longitude": -74.0060, "top_n": 20 }
```
**Response** — same shape as `/recommendations/hybrid/{user_id}`.

---

## Restaurants

### GET /restaurants/{id}/sentiment
Aspect-level sentiment for a restaurant (each value is a VADER compound score, −1..1).

**Response**
```json
{
  "average_sentiment": 0.42,
  "food_sentiment": 0.61,
  "service_sentiment": 0.38,
  "ambience_sentiment": 0.29,
  "pricing_sentiment": -0.12
}
```
A field is `null` when no review mentions that aspect.

---

## Writes & feedback loop

### POST /ratings
```json
{ "user_id": 1, "restaurant_id": 42, "rating": 4.5 }
```
`rating` must be 0–5. Returns `{ "status": "created", "id": 123 }`.

### POST /reviews
```json
{ "user_id": 1, "restaurant_id": 42, "review_text": "Great food, slow service." }
```
Sentiment is computed on write; returns the label in `detail`.

### POST /interactions
```json
{ "user_id": 1, "restaurant_id": 42, "interaction_type": "click" }
```
`interaction_type` ∈ `view | click | bookmark | order | visit`. `422` otherwise.

---

## Analytics

### GET /analytics/dashboard
```json
{
  "top_cuisines": [{ "cuisine": "Italian", "count": 92 }],
  "top_restaurants": [{ "name": "...", "rating": 4.9 }],
  "most_active_users": [{ "username": "...", "interactions": 41 }],
  "average_rating": 3.51,
  "sentiment_distribution": { "positive": 12010, "neutral": 5020, "negative": 2970 },
  "interaction_distribution": { "view": 800, "click": 220 },
  "recommendation_ctr": 0.275
}
```

---

## Health

### GET /
```json
{ "status": "ok", "service": "Hybrid Restaurant Recommendation Platform", "version": "2.0.0" }
```

---

## Error format

| Status | Meaning |
|--------|---------|
| 404 | Resource not found |
| 422 | Validation error (bad rating, bad interaction type) |
| 503 | Model not trained yet |
| 500 | Unhandled error: `{ "detail": "Internal server error", "error": "..." }` |
