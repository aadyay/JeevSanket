"""Deterministic outbreak detection and simulation for JeevSanket.

This module detects clusters of reported case events. It does not diagnose
diseases or infer causes. All simulation output is explicitly simulated.
"""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta, timezone


WINDOW_DAYS = 7
MIN_CASES = 2
RULE_VERSION = "k5-v1"


def _parse_time(value):
    """Parse an ISO timestamp, treating naive timestamps as UTC."""
    if isinstance(value, datetime):
        dt = value
    else:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    return dt


def _case_lookup(events):
    """Build a case_id -> village_id lookup from event data when available."""
    lookup = {}

    for event in events:
        case_id = event.get("case_id")
        village_id = event.get("village_id")

        if case_id and village_id:
            lookup[case_id] = village_id

    return lookup


def detect(events, now):
    """Detect recent village-level clusters of reported case events.

    A cluster requires at least MIN_CASES reported case events in the same
    village within WINDOW_DAYS of `now`.
    """
    now_dt = _parse_time(now)
    cutoff = now_dt - timedelta(days=WINDOW_DAYS)

    case_events = [
        event
        for event in events
        if event.get("type") == "case"
        and event.get("case_id")
        and event.get("created_at")
    ]

    # Prefer an explicit village_id on the event. If it is absent, use the
    # case lookup supplied by callers that include case records in the event list.
    case_lookup = _case_lookup(events)

    grouped = defaultdict(list)

    for event in case_events:
        created_at = _parse_time(event["created_at"])

        if created_at < cutoff or created_at > now_dt:
            continue

        village_id = event.get("village_id") or case_lookup.get(event["case_id"])

        if village_id:
            grouped[village_id].append(event)

    alerts = []

    for village_id, village_events in sorted(grouped.items()):
        if len(village_events) < MIN_CASES:
            continue

        village_events.sort(key=lambda event: _parse_time(event["created_at"]))

        first_case_at = _parse_time(village_events[0]["created_at"])
        case_ids = [event["case_id"] for event in village_events]

        alerts.append(
            {
                "alert_id": f"AL-{village_id}-{first_case_at.strftime('%Y%m%d%H%M%S')}",
                "cluster": f"Reported case cluster in {village_id}",
                "village_ids": [village_id],
                "case_ids": case_ids,
                "first_case_at": first_case_at.isoformat(),
                "fired_at": now_dt.isoformat(),
                "simulated": False,
                "rule_version": RULE_VERSION,
            }
        )

    return alerts


def simulate(seed, reporting_delay_days):
    """Run a deterministic simulated outbreak benchmark.

    The benchmark creates synthetic case reports in one village and delays
    the second report by `reporting_delay_days`. It reports whether the
    detector fired within the simulated observation period.
    """
    if reporting_delay_days < 0:
        raise ValueError("reporting_delay_days must be non-negative")

    base = datetime(2026, 1, 1, 9, 0, tzinfo=timezone.utc)

    first_event = {
        "event_id": f"SIM-{seed}-01",
        "animal_id": "SIM-ANIMAL-01",
        "case_id": f"SIM-{seed}-CASE-01",
        "village_id": "V01",
        "type": "case",
        "detail": "Simulated outbreak benchmark case",
        "created_at": base.isoformat(),
    }

    second_time = base + timedelta(days=reporting_delay_days)

    second_event = {
        "event_id": f"SIM-{seed}-02",
        "animal_id": "SIM-ANIMAL-02",
        "case_id": f"SIM-{seed}-CASE-02",
        "village_id": "V01",
        "type": "case",
        "detail": "Simulated outbreak benchmark case",
        "created_at": second_time.isoformat(),
    }

    events = [first_event, second_event]

    observation_time = second_time
    alerts = detect(events, observation_time)

    # Mark generated alerts as simulated benchmark output.
    for alert in alerts:
        alert["simulated"] = True

    return {
        "simulated": True,
        "seed": seed,
        "reporting_delay_days": reporting_delay_days,
        "detected": bool(alerts),
        "alerts": alerts,
        "rule_version": RULE_VERSION,
    }
