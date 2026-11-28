"""Temporary keyword extractor. Kavya replaces this starter with her approved module."""
KEYWORDS = {
    "cannot_stand": ["cannot stand", "can't stand", "unable to stand"],
    "trouble_breathing": ["trouble breathing", "difficulty breathing", "breathing problem"],
    "heavy_bleeding": ["heavy bleeding", "bleeding heavily"],
    "bloated_belly": ["bloated belly", "swollen belly", "stomach swollen"],
    "calving_stuck": ["calving stuck", "stuck calf", "difficult birth"],
    "staggering_or_poison": ["staggering", "poison", "poisoned"],
    "high_fever": ["high fever", "fever"],
    "not_eating": ["not eating", "stopped eating", "no appetite"],
    "milk_drop_or_blood": ["milk is low", "less milk", "milk drop", "blood in milk"],
    "hot_swollen_udder": ["swollen udder", "hot udder", "udder pain"],
    "watery_diarrhoea": ["diarrhoea", "diarrhea", "watery stool"],
    "mouth_foot_sores": ["mouth sores", "foot sores", "mouth and foot"],
    "discharge_after_calving": ["discharge after calving"],
    "mild_limp": ["mild limp", "limping"],
    "dull_but_eating": ["dull but eating", "looking dull"],
    "mild_cough": ["mild cough", "cough"],
}
MODIFIERS = ["recently_calved", "pregnant", "young_calf", "getting_worse"]

def extract_symptoms(text: str, language: str = "en") -> dict:
    """Return a transparent keyword match; never diagnose."""
    normalized = (text or "").lower()
    symptoms = [code for code, phrases in KEYWORDS.items() if any(p in normalized for p in phrases)]
    modifiers = [code for code in MODIFIERS if code.replace("_", " ") in normalized]
    confidence = 0.85 if symptoms else 0.35
    return {"symptoms": symptoms, "modifiers": modifiers, "confidence": confidence}
