from app.roi import compute
from app.config import FEE, VISIT_PAY, LOSS_AVOIDED, VISIT_RATE


def test_roi_with_project_assumptions():
    animals = list(range(100))

    result = compute(
        animals,
        LOSS_AVOIDED,
        FEE,
        VISIT_RATE,
        VISIT_PAY,
    )

    assert result["animal_count"] == 100
    assert result["annual_fee_total"] == 6000
    assert result["estimated_visits"] == 25
    assert result["estimated_visit_cost"] == 1875
    assert result["estimated_annual_cost"] == 7875
    assert result["loss_avoided_per_case"] == 200
    assert result["simulated"] is True


def test_empty_animal_list():
    result = compute([], 200, 60, 0.25, 75)

    assert result["animal_count"] == 0
    assert result["annual_fee_total"] == 0
    assert result["estimated_visits"] == 0
    assert result["estimated_visit_cost"] == 0
    assert result["estimated_annual_cost"] == 0
    assert result["simulated"] is True


def test_roi_scales_with_animal_count():
    result = compute(list(range(10)), 200, 60, 0.25, 75)

    assert result["animal_count"] == 10
    assert result["annual_fee_total"] == 600
    assert result["estimated_visits"] == 2.5
    assert result["estimated_visit_cost"] == 187.5
    assert result["estimated_annual_cost"] == 787.5


def test_roi_output_shape():
    result = compute([1, 2], 200, 60, 0.25, 75)

    required = {
        "animal_count",
        "annual_fee_total",
        "estimated_visits",
        "estimated_visit_cost",
        "estimated_annual_cost",
        "loss_avoided_per_case",
        "simulated",
    }

    assert required.issubset(result)
