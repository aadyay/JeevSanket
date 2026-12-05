from app.routing import order_queue


def make_case(case_id, level, urgent, lat, lon):
    return {
        "case_id": case_id,
        "level": level,
        "urgent": urgent,
        "village": {
            "name": f"Village {case_id}",
            "lat": lat,
            "lon": lon,
        },
    }


def test_empty_queue():
    result = order_queue([])

    assert result["items"] == []
    assert result["total_km"] == 0.0
    assert result["baseline_km"] == 0.0


def test_urgent_cases_are_prioritized():
    cases = [
        make_case("C1", "green", False, 15.20, 75.70),
        make_case("C2", "red", True, 15.24, 75.735),
        make_case("C3", "amber", True, 15.20, 75.77),
    ]

    result = order_queue(
        cases,
        start={"lat": 15.20, "lon": 75.70},
    )

    ordered_ids = [item["case_id"] for item in result["items"]]

    assert ordered_ids == ["C2", "C3", "C1"]


def test_distances_are_calculated():
    cases = [
        make_case("C1", "green", False, 15.20, 75.70),
        make_case("C2", "green", False, 15.20, 75.77),
    ]

    result = order_queue(
        cases,
        start={"lat": 15.20, "lon": 75.70},
    )

    assert result["items"][0]["leg_km"] == 0.0
    assert result["items"][1]["leg_km"] > 0.0
    assert result["total_km"] > 0.0


def test_baseline_uses_original_order():
    cases = [
        make_case("C1", "green", False, 15.20, 75.70),
        make_case("C2", "green", False, 15.20, 75.77),
        make_case("C3", "green", False, 15.24, 75.735),
    ]

    result = order_queue(
        cases,
        start={"lat": 15.20, "lon": 75.70},
    )

    assert result["baseline_km"] > 0.0
    assert result["total_km"] > 0.0


def test_original_order_breaks_distance_ties_deterministically():
    cases = [
        make_case("C1", "green", False, 15.20, 75.70),
        make_case("C2", "green", False, 15.20, 75.735),
        make_case("C3", "green", False, 15.20, 75.735),
    ]

    result = order_queue(
        cases,
        start={"lat": 15.20, "lon": 75.70},
    )

    ordered_ids = [item["case_id"] for item in result["items"]]

    assert ordered_ids == ["C1", "C2", "C3"]


def test_output_matches_contract():
    cases = [
        make_case("C1", "amber", True, 15.20, 75.70),
    ]

    result = order_queue(
        cases,
        start={"lat": 15.20, "lon": 75.70},
    )

    assert set(result.keys()) == {
        "items",
        "total_km",
        "baseline_km",
    }

    assert set(result["items"][0].keys()) == {
        "case_id",
        "order",
        "leg_km",
    }



def test_road_distance_uses_1_3_approximation():
    cases = [
        make_case("C1", "green", False, 15.20, 75.77),
    ]

    result = order_queue(
        cases,
        start={"lat": 15.20, "lon": 75.70},
    )

    # Approximately 7.51 km straight-line distance × 1.3.
    assert abs(result["items"][0]["leg_km"] - 9.76) < 0.02
