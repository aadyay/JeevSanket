from app.outbreak import detect, simulate


def event(event_id, case_id, village_id, created_at, event_type="case"):
    return {
        "event_id": event_id,
        "case_id": case_id,
        "village_id": village_id,
        "type": event_type,
        "detail": "Test event",
        "created_at": created_at,
    }


def test_same_village_cluster():
    events = [
        event("E1", "C1", "V01", "2026-01-01T09:00:00+00:00"),
        event("E2", "C2", "V01", "2026-01-02T09:00:00+00:00"),
    ]

    alerts = detect(events, "2026-01-03T09:00:00+00:00")

    assert len(alerts) == 1
    assert alerts[0]["village_ids"] == ["V01"]
    assert alerts[0]["case_ids"] == ["C1", "C2"]


def test_different_villages_do_not_cluster():
    events = [
        event("E1", "C1", "V01", "2026-01-01T09:00:00+00:00"),
        event("E2", "C2", "V02", "2026-01-02T09:00:00+00:00"),
    ]

    alerts = detect(events, "2026-01-03T09:00:00+00:00")

    assert alerts == []


def test_old_cases_are_ignored():
    events = [
        event("E1", "C1", "V01", "2025-12-20T09:00:00+00:00"),
        event("E2", "C2", "V01", "2025-12-21T09:00:00+00:00"),
    ]

    alerts = detect(events, "2026-01-01T09:00:00+00:00")

    assert alerts == []


def test_non_case_events_are_ignored():
    events = [
        event("E1", "C1", "V01", "2026-01-01T09:00:00+00:00", "photo"),
        event("E2", "C2", "V01", "2026-01-02T09:00:00+00:00", "note"),
    ]

    alerts = detect(events, "2026-01-03T09:00:00+00:00")

    assert alerts == []


def test_simulation_detects_cluster():
    result = simulate(42, 1)

    assert result["simulated"] is True
    assert result["detected"] is True
    assert result["reporting_delay_days"] == 1
    assert result["alerts"][0]["simulated"] is True


def test_simulation_supports_multiple_delays():
    results = [simulate(42, delay) for delay in (0, 1, 2, 3)]

    assert all(result["simulated"] is True for result in results)
    assert all(result["detected"] is True for result in results)
    assert [r["reporting_delay_days"] for r in results] == [0, 1, 2, 3]


def test_alert_matches_contract_shape():
    events = [
        event("E1", "C1", "V01", "2026-01-01T09:00:00+00:00"),
        event("E2", "C2", "V01", "2026-01-02T09:00:00+00:00"),
    ]

    alert = detect(events, "2026-01-03T09:00:00+00:00")[0]

    required = {
        "alert_id",
        "cluster",
        "village_ids",
        "case_ids",
        "first_case_at",
        "fired_at",
        "simulated",
    }

    assert required.issubset(alert)
