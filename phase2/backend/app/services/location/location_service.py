"""Location-aware ranking: Haversine distance and a piecewise location score."""
import math


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in kilometers between two lat/lon points."""
    R = 6371.0  # Earth radius km
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


# Anchor points from the spec: (distance_km, score)
_ANCHORS = [(0, 1.0), (2, 0.95), (5, 0.80), (10, 0.60), (20, 0.30), (50, 0.0)]


def calculate_location_score(distance_km: float) -> float:
    """Map a distance to a 0..1 score via linear interpolation between anchors."""
    if distance_km <= 0:
        return 1.0
    if distance_km >= 50:
        return 0.0
    for (d0, s0), (d1, s1) in zip(_ANCHORS, _ANCHORS[1:]):
        if d0 <= distance_km <= d1:
            return s0 + (s1 - s0) * (distance_km - d0) / (d1 - d0)
    return 0.0
