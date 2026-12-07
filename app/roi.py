"""Deterministic simulated ROI calculations for JeevSanket.

All financial figures returned by this module are estimates based on the configured business assumptions and are explicitly labelled simulated.
"""


def compute(animals, loss_avoided, fee, visit_rate, visit_pay):
    """Compute estimated annual programme cost and visit numbers.

    The calculation uses only the supplied business assumptions. It does not
    claim actual savings or guaranteed financial outcomes.
    """
    animal_count = len(animals)
    estimated_visits = animal_count * visit_rate
    estimated_visit_cost = estimated_visits * visit_pay
    annual_fee_total = animal_count * fee
    estimated_annual_cost = annual_fee_total + estimated_visit_cost

    return {
        # Existing fields retained for compatibility.
        "animal_count": animal_count,
        "annual_fee_total": annual_fee_total,

        # Fields expected by the Union dashboard.
        "animals": animal_count,
        "annual_fee_per_animal": fee,
        "visit_pay": visit_pay,

        "estimated_visits": estimated_visits,
        "estimated_visit_cost": estimated_visit_cost,
        "estimated_annual_cost": estimated_annual_cost,
        "loss_avoided_per_case": loss_avoided,
        "simulated": True,
    }
