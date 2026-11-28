"""Temporary conservative triage rules. Kavya owns the final rules module."""
RED = {"cannot_stand", "trouble_breathing", "heavy_bleeding", "bloated_belly", "calving_stuck", "staggering_or_poison"}
AMBER = {"high_fever", "not_eating", "milk_drop_or_blood", "hot_swollen_udder", "watery_diarrhoea", "mouth_foot_sores", "discharge_after_calving"}
GREEN = {"mild_limp", "dull_but_eating", "mild_cough"}

def triage(symptoms, modifiers, confidence, days_unwell=1):
    symptoms, modifiers = set(symptoms or []), set(modifiers or [])
    if symptoms & RED:
        level, urgent = "red", True
        reasons = [f"Red-flag symptom reported: {s}" for s in sorted(symptoms & RED)]
    elif symptoms & AMBER or "getting_worse" in modifiers:
        level, urgent = "amber", True
        reasons = [f"Symptom needs timely paravet review: {s}" for s in sorted(symptoms & AMBER)] or ["The condition is reported as getting worse."]
    elif symptoms & GREEN:
        level, urgent, reasons = "green", False, ["Reported signs are on the watch-and-follow-up list."]
    else:
        level, urgent, reasons = "amber", True, ["Symptoms were unclear; ask a paravet to review."]
    if confidence < 0.6:
        urgent = True
        reasons.append("The reported symptoms were uncertain; confirm with the farmer.")
    return {"level": level, "urgent": urgent, "reasons": reasons, "rule_version": "starter-v0"}
