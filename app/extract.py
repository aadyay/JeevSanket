"""Transparent, conservative symptom extraction for JeevSanket."""

import re


# Each phrase maps directly to a contract symptom code.
# Extraction identifies what the farmer reported; it does not diagnose.
KEYWORDS = {
    "cannot_stand": [
        "cannot stand",
        "can't stand",
        "unable to stand",
        "cannot get up",
        "can't get up",
    ],
    "trouble_breathing": [
        "trouble breathing",
        "difficulty breathing",
        "breathing problem",
        "breathing difficulty",
    ],
    "heavy_bleeding": [
        "heavy bleeding",
        "bleeding heavily",
        "bleeding a lot",
    ],
    "bloated_belly": [
        "bloated belly",
        "swollen belly",
        "stomach swollen",
        "belly swollen",
    ],
    "calving_stuck": [
        "calving stuck",
        "stuck calf",
        "difficult birth",
        "birth is stuck",
    ],
    "staggering_or_poison": [
        "staggering",
        "staggering around",
        "poison",
        "poisoned",
        "ate poison",
        "eat herbicide applied grass",
        "ate herbicide applied grass",
        "ate herbicide treated grass",
    ],
    "high_fever": [
        "high fever",
        "fever is high",
    ],
    "not_eating": [
        "not eating",
        "stopped eating",
        "no appetite",
        "refusing food",
        "refuses food",
        "inappitance",
        "inappetance",
        "decrease appetite",
        "decreased appetite",
        "off feed",
        "off-feed",
        "offed and weakness",
    ],
    "milk_drop_or_blood": [
        "milk is low",
        "less milk",
        "milk drop",
        "milk has dropped",
        "blood in milk",
        "milk is reduced",
        "low milk production",
    ],
    "hot_swollen_udder": [
        "swollen udder",
        "hot udder",
        "udder pain",
        "udder is swollen",
        "udder is hot",
    ],
    "watery_diarrhoea": [
        "diarrhoea",
        "diarrhea",
        "watery stool",
        "watery stools",
        "loose watery stool",
        "loose motions",
    ],
    "mouth_foot_sores": [
        "mouth sores",
        "foot sores",
        "mouth and foot sores",
        "sores in mouth",
        "sores on feet",
    ],
    "discharge_after_calving": [
        "discharge after calving",
        "discharge after giving birth",
        "discharge after birth",
    ],
    "mild_limp": [
        "mild limp",
        "limping",
        "slight limp",
    ],
    "dull_but_eating": [
        "dull but eating",
        "looking dull",
        "looks dull",
        "seems dull",
    ],
    "mild_cough": [
        "mild cough",
        "cough",
        "coughing",
    ],
}


# Evidence-backed Romanized Hindi / Hinglish phrases.
# These mappings come from reviewed KCC examples; they are not
# a comprehensive Hindi vocabulary or a clinical validation set.
ROMANIZED_HI_KEYWORDS = {
    "watery_diarrhoea": [
        "patala gobar",
    ],
    "milk_drop_or_blood": [
        "doodh nahi de rahi",
        "low milking problem",
    ],
}


MODIFIER_PHRASES = {
    "recently_calved": [
        "recently calved",
        "just calved",
        "recently gave birth",
        "just gave birth",
        "gave birth recently",
    ],
    "pregnant": [
        "pregnant",
        "is pregnant",
    ],
    "young_calf": [
        "young calf",
        "calf is young",
        "baby calf",
    ],
    "getting_worse": [
        "getting worse",
        "condition is worsening",
        "getting more serious",
        "worse than yesterday",
        "worsening",
    ],
}


SUPPORTED_LANGUAGES = {"en", "hi"}


def _normalize(text: str) -> str:
    """Normalize case and punctuation while preserving word boundaries."""
    text = (text or "").lower()
    text = re.sub(r"[^\w\s']", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _contains_phrase(text: str, phrase: str) -> bool:
    """Match a phrase while ignoring explicitly negated symptoms."""
    pattern = rf"(?<!\w){re.escape(phrase)}(?!\w)"

    for match in re.finditer(pattern, text):
        before = text[:match.start()].strip().split()

        # A contrastive clause starts a new negation scope.
        contrast_markers = {"but", "however", "although", "whereas"}
        for index in range(len(before) - 1, -1, -1):
            if before[index] in contrast_markers:
                before = before[index + 1:]
                break

        previous_words = before[-3:]

        negations = {
            "no",
            "not",
            "never",
            "without",
            "doesn't",
            "doesnt",
            "isn't",
            "isnt",
        }

        # Some symptom phrases contain a negation themselves,
        # such as "not eating". In that case, the negation is
        # part of the symptom phrase and must not cancel the match.
        phrase_words = phrase.split()
        phrase_starts_with_negation = phrase_words[0] in negations

        if not phrase_starts_with_negation and any(
            word in negations for word in previous_words
        ):
            continue

        return True

    return False


def extract_symptoms(text: str, language: str = "en") -> dict:
    """
    Extract only explicitly reported symptoms and modifiers.

    This function does not diagnose, prescribe treatment, or assign urgency.
    Urgency is determined later by app.rules.triage().
    """
    normalized = _normalize(text)
    language = (language or "en").lower().replace("_", "-").split("-")[0]

    # Hindi input may contain English words, so retain English matching
    # and add only the currently reviewed Romanized Hindi phrases.
    phrase_dictionary = KEYWORDS
    if language == "hi":
        phrase_dictionary = {
            code: KEYWORDS.get(code, []) + ROMANIZED_HI_KEYWORDS.get(code, [])
            for code in dict.fromkeys(
                list(KEYWORDS) + list(ROMANIZED_HI_KEYWORDS)
            )
        }

    symptoms = [
        code
        for code, phrases in phrase_dictionary.items()
        if any(_contains_phrase(normalized, phrase) for phrase in phrases)
    ]

    modifiers = [
        code
        for code, phrases in MODIFIER_PHRASES.items()
        if any(_contains_phrase(normalized, phrase) for phrase in phrases)
    ]

    if symptoms:
        confidence = 0.70 if language == "hi" else 0.85
    elif modifiers:
        confidence = 0.70
    else:
        confidence = 0.35

    # Hindi confidence is deliberately conservative. These phrase
    # mappings have limited evidence and are not a calibrated accuracy score.
    # Unsupported languages remain capped at the low-confidence level.
    if language not in SUPPORTED_LANGUAGES:
        confidence = min(confidence, 0.35)

    return {
        "symptoms": symptoms,
        "modifiers": modifiers,
        "confidence": confidence,
    }