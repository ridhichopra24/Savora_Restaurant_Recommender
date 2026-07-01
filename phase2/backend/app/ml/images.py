"""
Deterministic restaurant image system (placeholder-service based).

Each restaurant gets a stable, unique set of images derived from its id and
cuisine, so no two restaurants share the same picture and the image stays the
same across reloads. Uses picsum.photos (seeded) for real photos plus a
cuisine-labeled cover via placehold.co as a guaranteed fallback.

Returned structure (stored as JSON on the restaurant):
    {
      "cover":     "<url>",
      "thumbnail": "<url>",
      "gallery":   ["<url>", "<url>", "<url>", "<url>"]
    }
"""

# A per-cuisine color so cuisines are visually distinguishable even in fallback.
CUISINE_COLORS = {
    "North Indian": "c0392b", "South Indian": "e67e22", "Chinese": "8e44ad",
    "Italian": "27ae60", "Cafe": "795548", "Fast Food": "f39c12",
    "Biryani": "d35400", "Mughlai": "922b21", "Street Food": "16a085",
    "Continental": "2c3e50", "Bengali": "2980b9", "Gujarati": "f1c40f",
    "Desserts": "e84393", "Seafood": "0097e6", "Multi-cuisine": "636e72",
}


def _slug(text: str) -> str:
    return text.replace(" ", "+")


def cuisine_cover(cuisine: str, seed: int) -> str:
    """A labeled, colored cover image that always loads (placeholder service)."""
    color = CUISINE_COLORS.get(cuisine, "555555")
    label = _slug(cuisine)
    return f"https://placehold.co/800x500/{color}/ffffff/png?text={label}"


def photo(seed: int, w: int, h: int) -> str:
    """A real photo, stable for a given seed via picsum's seeded endpoint."""
    return f"https://picsum.photos/seed/savora{seed}/{w}/{h}"


def build_images(restaurant_id: int, cuisine: str) -> dict:
    """Produce a unique image set for a restaurant."""
    base = restaurant_id * 7  # spread seeds apart so galleries differ
    return {
        "cover": photo(base, 1200, 600),
        "thumbnail": photo(base, 400, 300),
        "gallery": [photo(base + i, 600, 400) for i in range(1, 5)],
        # Always-available labeled fallback the frontend can swap to on error
        "fallback": cuisine_cover(cuisine, base),
    }


def primary_image(images: dict | None, cuisine: str = "Multi-cuisine") -> str:
    """Pick the best single image (cover), with a guaranteed fallback."""
    if images and images.get("cover"):
        return images["cover"]
    return cuisine_cover(cuisine, 0)
