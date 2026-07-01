"""Unit tests for the algorithmic components (no DB required)."""
import numpy as np

from app.services.location.location_service import (
    calculate_distance, calculate_location_score,
)
from app.ml.svd_model import SVDRecommender


# ---------- Location ----------
def test_haversine_known_distances():
    nyc_la = calculate_distance(40.7128, -74.0060, 34.0522, -118.2437)
    assert 3800 < nyc_la < 4000
    lon_par = calculate_distance(51.5074, -0.1278, 48.8566, 2.3522)
    assert 320 < lon_par < 360


def test_haversine_zero_distance():
    assert calculate_distance(10, 20, 10, 20) == 0.0


def test_location_score_anchors():
    assert calculate_location_score(0) == 1.0
    assert calculate_location_score(50) == 0.0
    assert calculate_location_score(100) == 0.0
    # monotonic decreasing
    scores = [calculate_location_score(d) for d in [0, 2, 5, 10, 20, 50]]
    assert all(scores[i] >= scores[i + 1] for i in range(len(scores) - 1))


# ---------- SVD ----------
def test_svd_predicts_in_range():
    rng = np.random.default_rng(0)
    samples = [(u, i, float(rng.integers(1, 6)))
               for u in range(30) for i in range(20) if rng.random() < 0.5]
    model = SVDRecommender(n_factors=10, n_epochs=15).fit(samples)
    for u, i, _ in samples[:50]:
        p = model.predict(u, i)
        assert 1.0 <= p <= 5.0


def test_svd_cold_start_returns_global_mean():
    samples = [(0, 0, 5.0), (0, 1, 4.0), (1, 0, 3.0)]
    model = SVDRecommender(n_factors=5, n_epochs=5).fit(samples)
    pred = model.predict(9999, 8888)  # unseen user and item
    assert abs(pred - model.global_mean) < 1e-9


def test_svd_beats_baseline_on_structured_data():
    rng = np.random.default_rng(1)
    P, Q = rng.normal(0, 1, (40, 3)), rng.normal(0, 1, (30, 3))
    samples = []
    for u in range(40):
        for i in range(30):
            if rng.random() < 0.5:
                r = float(np.clip(3 + 0.5 * P[u] @ Q[i] + rng.normal(0, 0.3), 1, 5))
                samples.append((u, i, r))
    rng.shuffle(samples)
    split = int(len(samples) * 0.8)
    train, test = samples[:split], samples[split:]
    model = SVDRecommender(n_factors=3, n_epochs=40).fit(train)
    preds = np.array([model.predict(u, i) for u, i, _ in test])
    actual = np.array([r for _, _, r in test])
    rmse = np.sqrt(np.mean((preds - actual) ** 2))
    baseline = np.sqrt(np.mean((actual - np.mean([r for _, _, r in train])) ** 2))
    assert rmse <= baseline
