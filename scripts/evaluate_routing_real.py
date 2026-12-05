import csv
import json
from datetime import datetime, timezone
from pathlib import Path

from app.routing import order_queue, ROAD_DISTANCE_FACTOR

VILLAGE_FILE = Path("data/provisional/mandya_villages_top40_PROVISIONAL.csv")
INSTITUTION_FILE = Path("data/clean/vet_institutions_real.csv")
OUTPUT_FILE = Path("results/routing_results_real.json")


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def main():
    villages = read_csv(VILLAGE_FILE)
    institutions = read_csv(INSTITUTION_FILE) if INSTITUTION_FILE.exists() else []

    coordinate_rows = sum(
        bool(row.get("lat", "").strip() and row.get("lon", "").strip())
        for row in villages
    )

    # These are deliberately artificial coordinates, not Mandya locations.
    synthetic_cases = [
        ("S01", "red", True, 0.010, 0.010),
        ("S02", "amber", False, 0.020, 0.015),
        ("S03", "green", False, 0.005, 0.030),
        ("S04", "red", True, 0.030, 0.025),
        ("S05", "amber", False, 0.015, 0.040),
        ("S06", "green", False, 0.040, 0.010),
        ("S07", "amber", False, 0.035, 0.045),
        ("S08", "green", False, 0.025, 0.035),
        ("S09", "red", True, 0.045, 0.030),
        ("S10", "green", False, 0.050, 0.050),
        ("S11", "amber", False, 0.055, 0.015),
        ("S12", "green", False, 0.060, 0.040),
    ]

    cases = [
        {
            "case_id": case_id,
            "level": level,
            "urgent": urgent,
            "village": {
                "name": f"Synthetic location {case_id}",
                "lat": lat,
                "lon": lon,
            },
        }
        for case_id, level, urgent, lat, lon in synthetic_cases
    ]

    start = {"lat": 0.0, "lon": 0.0}
    result = order_queue(cases, start=start)

    ordered_levels = [
        next(case["level"] for case in cases if case["case_id"] == item["case_id"])
        for item in result["items"]
    ]

    red_first_verified = (
        ordered_levels == sorted(
            ordered_levels,
            key=lambda level: {"red": 0, "amber": 1, "green": 2}[level],
        )
    )

    baseline = result["baseline_km"]
    optimized = result["total_km"]
    savings = round(baseline - optimized, 2)

    output = {
        "status": "synthetic_routing_benchmark_real_data_blocked",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "distance_method": {
            "method": "haversine_straight_line_times_road_factor",
            "road_distance_factor": ROAD_DISTANCE_FACTOR,
            "warning": "Estimated road distance only; not actual road-network routing.",
        },
        "real_data_readiness": {
            "village_file": str(VILLAGE_FILE),
            "village_rows": len(villages),
            "village_rows_with_coordinates": coordinate_rows,
            "veterinary_institution_file": str(INSTITUTION_FILE),
            "veterinary_institution_rows": len(institutions),
            "real_mandya_routing_status": "blocked_missing_coordinates_and_institution_locations",
        },
        "synthetic_benchmark": {
            "case_count": len(cases),
            "synthetic_coordinates_only": True,
            "start_coordinate_is_synthetic": True,
            "red_cases": sum(case["level"] == "red" for case in cases),
            "amber_cases": sum(case["level"] == "amber" for case in cases),
            "green_cases": sum(case["level"] == "green" for case in cases),
            "red_first_priority_verified": red_first_verified,
            "original_order_estimated_km": baseline,
            "priority_route_estimated_km": optimized,
            "estimated_distance_difference_km": savings,
            "estimated_distance_savings_percent": (
                round((savings / baseline) * 100, 2) if baseline else 0.0
            ),
            "route_order": [
                {
                    "case_id": item["case_id"],
                    "order": item["order"],
                    "estimated_leg_km": item["leg_km"],
                }
                for item in result["items"]
            ],
        },
        "limitations": [
            "No real Mandya village coordinates were available in the supplied village file.",
            "The veterinary-institution file contained no institution records.",
            "Synthetic coordinates do not represent actual Mandya geography.",
            "The 1.3 factor is an approximation, not road-network distance.",
            "Synthetic benchmark metrics are not real-world travel or service-performance results.",
        ],
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(output, indent=2), encoding="utf-8")

    print(f"Created: {OUTPUT_FILE}")
    print(f"Village rows with coordinates: {coordinate_rows}/{len(villages)}")
    print(f"Veterinary institution rows: {len(institutions)}")
    print(f"Synthetic cases: {len(cases)}")
    print(f"Red-first priority verified: {red_first_verified}")
    print(f"Original-order estimated distance: {baseline} km")
    print(f"Priority-route estimated distance: {optimized} km")
    print(f"Estimated distance difference: {savings} km")
    print("Real Mandya routing benchmark: BLOCKED")


if __name__ == "__main__":
    main()
