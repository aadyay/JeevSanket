"""Deterministic paravet route ordering using village coordinates."""

from math import radians, sin, cos, sqrt, atan2


EARTH_RADIUS_KM = 6371.0
ROAD_DISTANCE_FACTOR = 1.3


def _distance_km(lat1, lon1, lat2, lon2):
    """Return a rough distance estimate: straight-line distance × 1.3.

    This is a proxy, not a road-network routing calculation.
    """
    lat1, lon1, lat2, lon2 = map(
        radians, (float(lat1), float(lon1), float(lat2), float(lon2))
    )

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = (
        sin(dlat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    )

    straight_line_km = 2 * EARTH_RADIUS_KM * atan2(sqrt(a), sqrt(1 - a))
    return straight_line_km * ROAD_DISTANCE_FACTOR


def _coordinates(case):
    """Read latitude/longitude from a case's village data."""
    village = case.get("village") or {}

    lat = village.get("lat")
    lon = village.get("lon")

    if lat is None or lon is None:
        return None

    return float(lat), float(lon)


def _start_coordinates(start, cases):
    """Convert the optional start position into (lat, lon)."""
    if start is None:
        for case in cases:
            coordinates = _coordinates(case)
            if coordinates is not None:
                return coordinates
        return None

    if isinstance(start, dict):
        lat = start.get("lat")
        lon = start.get("lon")
        if lat is not None and lon is not None:
            return float(lat), float(lon)

    if isinstance(start, (tuple, list)) and len(start) == 2:
        return float(start[0]), float(start[1])

    raise ValueError("start must be {'lat': ..., 'lon': ...} or (lat, lon)")


def _urgency_rank(case):
    """Higher rank means the case should be considered earlier."""
    if case.get("urgent") or case.get("level") == "red":
        return 2
    if case.get("level") == "amber":
        return 1
    return 0


def _route_distance(cases, start=None):
    """Calculate the distance of a route in the supplied order."""
    if not cases:
        return 0.0

    current = _start_coordinates(start, cases)
    total = 0.0

    for case in cases:
        coordinates = _coordinates(case)

        if coordinates is None:
            continue

        if current is not None:
            total += _distance_km(
                current[0],
                current[1],
                coordinates[0],
                coordinates[1],
            )

        current = coordinates

    return round(total, 2)


def order_queue(cases, start=None):
    """
    Order paravet cases using urgency first and nearest-next routing.

    Returns the contract shape:
    {
        "items": [
            {"case_id": ..., "order": ..., "leg_km": ...}
        ],
        "total_km": ...,
        "baseline_km": ...
    }
    """
    cases = list(cases or [])

    if not cases:
        return {
            "items": [],
            "total_km": 0.0,
            "baseline_km": 0.0,
        }

    baseline_km = _route_distance(cases, start)

    remaining = list(enumerate(cases))
    ordered = []
    current = _start_coordinates(start, cases)

    while remaining:
        best_position = None
        best_key = None

        for position, (original_index, case) in enumerate(remaining):
            coordinates = _coordinates(case)

            if current is None or coordinates is None:
                distance = 0.0
            else:
                distance = _distance_km(
                    current[0],
                    current[1],
                    coordinates[0],
                    coordinates[1],
                )

            # Urgency is the primary priority.
            # Distance is the tie-breaker.
            key = (
                -_urgency_rank(case),
                distance,
                original_index,
            )

            if best_key is None or key < best_key:
                best_key = key
                best_position = position

        _, selected = remaining.pop(best_position)
        ordered.append(selected)

        coordinates = _coordinates(selected)
        if coordinates is not None:
            current = coordinates

    items = []
    current = _start_coordinates(start, cases)

    for order, case in enumerate(ordered, start=1):
        coordinates = _coordinates(case)

        if current is None or coordinates is None:
            leg_km = 0.0
        else:
            leg_km = _distance_km(
                current[0],
                current[1],
                coordinates[0],
                coordinates[1],
            )

        items.append(
            {
                "case_id": case.get("case_id"),
                "order": order,
                "leg_km": round(leg_km, 2),
            }
        )

        if coordinates is not None:
            current = coordinates

    total_km = round(sum(item["leg_km"] for item in items), 2)

    return {
        "items": items,
        "total_km": total_km,
        "baseline_km": baseline_km,
    }
