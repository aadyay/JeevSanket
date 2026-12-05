"""Conservative, non-diagnostic triage rules for JeevSanket."""

RED = {
    "cannot_stand",
    "trouble_breathing",
    "heavy_bleeding",
    "bloated_belly",
    "calving_stuck",
    "staggering_or_poison",
}

AMBER = {
    "high_fever",
    "not_eating",
    "milk_drop_or_blood",
    "hot_swollen_udder",
    "watery_diarrhoea",
    "mouth_foot_sores",
    "discharge_after_calving",
}

GREEN = {
    "mild_limp",
    "dull_but_eating",
    "mild_cough",
}

LEVEL_ORDER = {
    "green": 0,
    "amber": 1,
    "red": 2,
}


def _up_one_level(level):
    """Move one level upward without ever exceeding red."""
    if level == "green":
        return "amber"
    if level == "amber":
        return "red"
    return "red"


def triage(symptoms, modifiers, confidence, days_unwell=1):
    """
    Apply conservative, non-diagnostic triage rules.

    Returns:
        level, urgent, reasons, rule_version
    """
    symptoms = set(symptoms or [])
    modifiers = set(modifiers or [])

    red_symptoms = sorted(symptoms & RED)
    amber_symptoms = sorted(symptoms & AMBER)
    green_symptoms = sorted(symptoms & GREEN)

    reasons = []

    # Base level
    if red_symptoms:
        level = "red"
        urgent = True
        reasons.extend(
            f"Red-flag symptom reported: {symptom}"
            for symptom in red_symptoms
        )

    elif len(amber_symptoms) >= 2:
        level = "amber"
        urgent = True
        reasons.append("Two or more amber symptoms were reported.")

    elif amber_symptoms:
        level = "amber"
        urgent = True
        reasons.extend(
            f"Symptom needs timely paravet review: {symptom}"
            for symptom in amber_symptoms
        )

    elif green_symptoms:
        level = "green"
        urgent = False
        reasons.append("Reported signs are on the watch-and-follow-up list.")

    else:
        # No recognised symptom must be escalated to amber.
        level = "amber"
        urgent = True
        reasons.append("nothing recognised, ask a human")

    # Amber symptom + modifier -> move up one level.
    if amber_symptoms and modifiers:
        old_level = level
        level = _up_one_level(level)
        if level != old_level:
            reasons.append("An amber symptom was reported with a modifier.")

    # Green sign lasting at least one day -> move up one level.
    if green_symptoms and days_unwell >= 1:
        old_level = level
        level = _up_one_level(level)
        if level != old_level:
            reasons.append("A green sign has lasted for at least one day.")

    # Getting worse -> move up one level.
    if "getting_worse" in modifiers:
        old_level = level
        level = _up_one_level(level)
        if level != old_level:
            reasons.append("The condition is reported as getting worse.")

    # Low confidence -> move up one level.
    if confidence < 0.6 and (red_symptoms or amber_symptoms or green_symptoms):
        old_level = level
        level = _up_one_level(level)
        if level != old_level:
            reasons.append("The reported symptoms were uncertain; confirm with the farmer.")

    # Amber and red cases are urgent.
    if level in {"amber", "red"}:
        urgent = True

    return {
        "level": level,
        "urgent": urgent,
        "reasons": reasons,
        "rule_version": "k1-v1",
    }


