"""
Recommendation modes: preset weightings over the four hybrid signals.

Each mode maps to weights (collaborative, content, sentiment, location) that
sum to 1.0. 'budget' additionally turns on a price-fit boost handled in the
hybrid engine.
"""

MODES = {
    "balanced": {
        "label": "Balanced",
        "weights": {"collaborative": 0.35, "content": 0.30, "sentiment": 0.20, "location": 0.15},
        "price_boost": False,
    },
    "nearby": {
        "label": "Nearby",
        "weights": {"collaborative": 0.15, "content": 0.15, "sentiment": 0.10, "location": 0.60},
        "price_boost": False,
    },
    "foodie": {
        "label": "Foodie",
        "weights": {"collaborative": 0.20, "content": 0.40, "sentiment": 0.30, "location": 0.10},
        "price_boost": False,
    },
    "top_rated": {
        "label": "Top Rated",
        "weights": {"collaborative": 0.45, "content": 0.15, "sentiment": 0.30, "location": 0.10},
        "price_boost": False,
    },
    "budget": {
        "label": "Budget Friendly",
        "weights": {"collaborative": 0.30, "content": 0.25, "sentiment": 0.15, "location": 0.10},
        "price_boost": True,  # remaining 0.20 weight goes to price-fit
    },
    "trending": {
        "label": "Trending",
        "weights": {"collaborative": 0.50, "content": 0.20, "sentiment": 0.20, "location": 0.10},
        "price_boost": False,
    },
}

DEFAULT_MODE = "balanced"


def get_mode(name: str | None) -> dict:
    """Return a mode config, falling back to balanced for unknown names."""
    if not name:
        return MODES[DEFAULT_MODE]
    return MODES.get(name.lower(), MODES[DEFAULT_MODE])


def list_modes() -> list[dict]:
    """Lightweight list for the frontend (id + label)."""
    return [{"id": k, "label": v["label"]} for k, v in MODES.items()]
