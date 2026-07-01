"""Review sentiment analysis using NLTK VADER, with aspect-based breakdown."""
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()

# Aspect keyword buckets
ASPECT_KEYWORDS = {
    "food": ["food", "delicious", "tasty", "fresh", "flavor", "dish", "meal", "cuisine", "menu"],
    "service": ["staff", "service", "waiter", "waitress", "server", "friendly", "attentive", "slow"],
    "ambience": ["ambience", "ambiance", "environment", "interior", "music", "decor", "atmosphere", "cozy"],
    "pricing": ["expensive", "cheap", "worth", "price", "value", "overpriced", "affordable", "pricey"],
}

POSITIVE_THRESHOLD = 0.05
NEGATIVE_THRESHOLD = -0.05


def analyze_review(text: str) -> dict:
    """Return compound sentiment score and label for a single review."""
    scores = _analyzer.polarity_scores(text or "")
    compound = scores["compound"]
    if compound >= POSITIVE_THRESHOLD:
        label = "positive"
    elif compound <= NEGATIVE_THRESHOLD:
        label = "negative"
    else:
        label = "neutral"
    return {"score": compound, "label": label, "raw": scores}


def _aspect_sentiment(reviews: list[str], keywords: list[str]) -> float | None:
    """Average compound score over sentences mentioning any aspect keyword."""
    relevant = []
    for text in reviews:
        lowered = (text or "").lower()
        # Split into sentence-ish chunks so one aspect word doesn't grab the whole review
        for chunk in lowered.replace("!", ".").replace("?", ".").split("."):
            if any(kw in chunk for kw in keywords) and chunk.strip():
                relevant.append(_analyzer.polarity_scores(chunk)["compound"])
    if not relevant:
        return None
    return sum(relevant) / len(relevant)


def calculate_restaurant_sentiment(reviews: list[str]) -> dict:
    """Aggregate overall + per-aspect sentiment for a restaurant's reviews."""
    if not reviews:
        return {
            "average_sentiment": None, "food_sentiment": None,
            "service_sentiment": None, "ambience_sentiment": None,
            "pricing_sentiment": None,
        }
    overall = [analyze_review(r)["score"] for r in reviews]
    return {
        "average_sentiment": sum(overall) / len(overall),
        "food_sentiment": _aspect_sentiment(reviews, ASPECT_KEYWORDS["food"]),
        "service_sentiment": _aspect_sentiment(reviews, ASPECT_KEYWORDS["service"]),
        "ambience_sentiment": _aspect_sentiment(reviews, ASPECT_KEYWORDS["ambience"]),
        "pricing_sentiment": _aspect_sentiment(reviews, ASPECT_KEYWORDS["pricing"]),
    }
