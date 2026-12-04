"""Evaluate the existing outbreak detector using provisional Mandya context.

All case events in this benchmark are synthetic. The village population data
and disease evidence are used as contextual metadata only.
"""

import argparse
import csv
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import median

from app.outbreak import detect, RULE_VERSION, WINDOW_DAYS, MIN_CASES


DELAYS = (3, 7, 14)
OUTBREAK_EPISODES = 20
BACKGROUND_CLUSTERS = 10
SIMULATED_MONTHS = 1
BASE_TIME = datetime(2026, 1, 1, 9, 0, tzinfo=timezone.utc)


def load_inputs(village_path, disease_path):
    with village_path.open(newline="", encoding="utf-8") as f:
        villages = list(csv.DictReader(f))

    with disease_path.open(newline="", encoding="utf-8") as f:
        diseases = list(csv.DictReader(f))

    required_village_columns = {"village_id", "cattle", "buffalo"}
    required_disease_columns = {
        "disease", "source_id", "attack_rate", "mortality", "season_months"
    }

    if not villages or not required_village_columns.issubset(villages[0]):
        raise ValueError("Village CSV is empty or missing required columns.")

    if not diseases or not required_disease_columns.issubset(diseases[0]):
        raise ValueError("Disease CSV is empty or missing required columns.")

    village_ids = [row["village_id"] for row in villages]

    if len(village_ids) != len(set(village_ids)):
        raise ValueError("Village IDs must be unique.")

    if len(villages) < OUTBREAK_EPISODES + BACKGROUND_CLUSTERS:
        raise ValueError("At least 30 village rows are required for this benchmark.")

    population = sum(
        int(row["cattle"] or 0) + int(row["buffalo"] or 0)
        for row in villages
    )

    return villages, diseases, population


def make_event(case_id, village_id, created_at):
    return {
        "event_id": f"SIM-{case_id}",
        "case_id": case_id,
        "village_id": village_id,
        "type": "case",
        "detail": "Synthetic benchmark event; not a real animal-health report.",
        "created_at": created_at.isoformat(),
    }


def evaluate_outbreaks(villages, reporting_delay):
    episode_results = []

    for index in range(OUTBREAK_EPISODES):
        village_id = villages[index]["village_id"]

        # Fifteen episodes fit the 7-day window; five deliberately exceed it.
        gap_days = (index % 7) + 1 if index < 15 else 8

        onset = BASE_TIME + timedelta(days=index)
        first_report = onset + timedelta(days=reporting_delay)
        second_report = onset + timedelta(days=gap_days + reporting_delay)

        events = [
            make_event(f"O{index + 1}-1", village_id, first_report),
            make_event(f"O{index + 1}-2", village_id, second_report),
        ]

        alerts = detect(events, second_report)
        detected = bool(alerts)

        episode_results.append({
            "episode": index + 1,
            "village_id": village_id,
            "case_onset_gap_days": gap_days,
            "detected": detected,
            "detection_latency_days": (
                (second_report - onset).total_seconds() / 86400
                if detected else None
            ),
        })

    detected_latencies = [
        row["detection_latency_days"]
        for row in episode_results
        if row["detected"]
    ]

    return {
        "total_episodes": OUTBREAK_EPISODES,
        "detected_episodes": len(detected_latencies),
        "missed_episodes": OUTBREAK_EPISODES - len(detected_latencies),
        "detection_rate": round(len(detected_latencies) / OUTBREAK_EPISODES, 4),
        "median_detection_latency_days": (
            round(median(detected_latencies), 2)
            if detected_latencies else None
        ),
        "episode_details": episode_results,
    }


def evaluate_background(villages):
    """Create non-outbreak report pairs to stress-test false alerts."""
    unique_alert_ids = set()

    for index in range(BACKGROUND_CLUSTERS):
        village_id = villages[OUTBREAK_EPISODES + index]["village_id"]
        first_report = BASE_TIME + timedelta(days=index * 3)
        second_report = first_report + timedelta(days=(index % 5) + 1)

        events = [
            make_event(f"B{index + 1}-1", village_id, first_report),
            make_event(f"B{index + 1}-2", village_id, second_report),
        ]

        alerts = detect(events, second_report)

        for alert in alerts:
            unique_alert_ids.add(alert["alert_id"])

    return {
        "synthetic_non_outbreak_clusters": BACKGROUND_CLUSTERS,
        "alerts_from_constructed_non_outbreak_pairs": len(unique_alert_ids),
        "simulated_months": SIMULATED_MONTHS,
        "constructed_alerts_per_simulated_month": round(
            len(unique_alert_ids) / SIMULATED_MONTHS, 2
        ),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--villages",
        required=True,
        help="Path to the approved Mandya village population CSV",
    )
    parser.add_argument(
        "--disease-params",
        default="data/clean/disease_params.csv",
    )
    parser.add_argument(
        "--output",
        default="results/outbreak_results_real.json",
    )
    args = parser.parse_args()

    village_path = Path(args.villages)
    disease_path = Path(args.disease_params)
    output_path = Path(args.output)

    villages, diseases, population = load_inputs(village_path, disease_path)

    delay_results = {}

    for delay in DELAYS:
        delay_results[str(delay)] = evaluate_outbreaks(villages, delay)

    baseline_latency = delay_results["14"]["median_detection_latency_days"]

    for delay in DELAYS:
        current_latency = delay_results[str(delay)]["median_detection_latency_days"]

        delay_results[str(delay)][
            "median_days_earlier_vs_14_day_baseline"
        ] = (
            round(baseline_latency - current_latency, 2)
            if baseline_latency is not None and current_latency is not None
            else None
        )

    result = {
        "status": "synthetic_evaluation_with_real_context",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "rule": {
            "version": RULE_VERSION,
            "window_days": WINDOW_DAYS,
            "minimum_case_reports": MIN_CASES,
        },
        "input_context": {
            "village_file": str(village_path),
            "village_count": len(villages),
            "unique_village_ids": len({r["village_id"] for r in villages}),
            "population_subset": {
                "cattle": sum(int(r["cattle"] or 0) for r in villages),
                "buffalo": sum(int(r["buffalo"] or 0) for r in villages),
                "combined": population,
                "status": "provisional_top_40_subset_not_district_total",
                "census_year": "2019",
            },
            "disease_evidence_file": str(disease_path),
            "disease_records": len(diseases),
            "diseases": sorted({r["disease"] for r in diseases}),
            "source_ids": sorted({r["source_id"] for r in diseases}),
            "attack_rate_values_available": sum(bool(r["attack_rate"]) for r in diseases),
            "mortality_values_available": sum(bool(r["mortality"]) for r in diseases),
            "seasonality_values_available": sum(bool(r["season_months"]) for r in diseases),
            "use_of_disease_evidence": (
                "Context only. No disease rate, mortality value or seasonality "
                "was inferred from national counts or district alert messaging."
            ),
        },
        "simulation_assumptions": [
            "All case events are synthetic and are not observed Mandya cases.",
            "Each outbreak episode has two synthetic reports in one village.",
            "Fifteen episodes have report-onset gaps from 1 to 7 days.",
            "Five episodes have an 8-day gap to test the detector window boundary.",
            "Each case in an episode receives the same reporting delay.",
            "Twenty distinct provisional village IDs are used for outbreak scenarios.",
            "Ten additional village IDs are used for constructed non-outbreak report pairs.",
            "Background pairs are deliberately clustered stress cases, not an estimate of real background reporting.",
            "The provisional cattle and buffalo population is contextual metadata only; it does not determine synthetic case counts.",
        ],
        "metric_definitions": {
            "detection_rate": "Detected synthetic outbreak episodes divided by all 20 episodes.",
            "median_detection_latency_days": (
                "Median time from first synthetic case onset to detector alert "
                "among detected episodes."
            ),
            "median_days_earlier_vs_14_day_baseline": (
                "14-day scenario median latency minus the current scenario median latency."
            ),
            "constructed_alerts_per_simulated_month": (
                "Unique detector alerts from constructed non-outbreak report pairs "
                "divided by the one-month synthetic test period."
            ),
        },
        "results_by_reporting_delay_days": delay_results,
        "constructed_background_stress_test": evaluate_background(villages),
        "limitations": [
            "This is a synthetic software-rule evaluation, not a field validation.",
            "The 40-village population subset is provisional and is not a district-wide denominator.",
            "No usable village coordinates were supplied.",
            "No verified Mandya attack rates, mortality rates or disease seasonality were available in the inspected evidence.",
            "Synthetic detection and false-alert metrics must not be presented as observed disease outcomes or real-world predictive performance.",
        ],
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print("Created:", output_path)
    print("Village rows:", len(villages))
    print("Population context:", population)
    print("\nRESULTS")
    for delay, metrics in delay_results.items():
        print(
            f"{delay}-day delay | "
            f"detection: {metrics['detection_rate']:.0%} | "
            f"median latency: {metrics['median_detection_latency_days']} days | "
            f"earlier vs 14-day baseline: "
            f"{metrics['median_days_earlier_vs_14_day_baseline']} days"
        )

    print("\nConstructed background stress test:", result["constructed_background_stress_test"])
    print("\nStatus: synthetic evaluation; not real-world disease performance.")


if __name__ == "__main__":
    main()
