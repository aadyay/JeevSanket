"""Transparent, conservative symptom extraction for JeevSanket."""

import re
import unicodedata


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
        "has not eaten",
        "hasn't eaten",
        "hasnt eaten",
        "had not eaten",
        "hadn't eaten",
        "hadnt eaten",
        "did not eat",
        "didn't eat",
        "didnt eat",
        "not been eating",
        "has not been eating",
        "stopped eating",
        "no appetite",
        "refusing food",
        "refuses food",
        "refusing to eat",
        "refuses to eat",
        "not taking food",
        "stopped taking food",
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
        "milk production is low",
        "milk yield is low",
        "milk yield has dropped",
        "milk yield has decreased",
        "milk production has decreased",
        "decreased milk production",
        "reduced milk production",
        "cow's milk production is low",
        "buffalo's milk production is low",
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


# Provisional Devanagari Hindi phrases.
# These candidates require review by a fluent Hindi speaker.
DEVANAGARI_HI_KEYWORDS = {
    "cannot_stand": ["खड़ा नहीं हो पा रहा", "उठ नहीं पा रहा"],
    "trouble_breathing": ["सांस लेने में दिक्कत", "सांस नहीं ले पा रहा"],
    "heavy_bleeding": ["बहुत खून बह रहा", "ज्यादा खून निकल रहा"],
    "bloated_belly": ["पेट फूल गया", "पेट बहुत फूला है"],
    "calving_stuck": ["बच्चा फंस गया", "बच्चा देने में दिक्कत"],
    "staggering_or_poison": ["लड़खड़ा रहा है", "ज़हर खा लिया"],
    "high_fever": ["तेज बुखार", "बहुत बुखार"],
    "not_eating": ["खाना नहीं खा रहा", "चारा नहीं खा रहा"],
    "milk_drop_or_blood": ["दूध कम हो गया", "दूध में खून आ रहा"],
    "hot_swollen_udder": ["थन में सूजन", "थन गरम है", "थन सूजा हुआ है"],
    "watery_diarrhoea": ["पानी जैसा गोबर", "पतला दस्त"],
    "mouth_foot_sores": ["मुंह में छाले", "खुर में घाव"],
    "discharge_after_calving": [
        "बच्चा देने के बाद स्राव",
        "बच्चा देने के बाद पीप निकल रही",
    ],
    "mild_limp": ["लंगड़ा रहा है", "पैर से ठीक से नहीं चल पा रहा"],
    "dull_but_eating": ["सुस्त है लेकिन खा रहा है", "खाना खा रहा है पर सुस्त है"],
    "mild_cough": ["खांसी हो रही है", "खांस रहा है"],
}



# Provisional Kannada symptom phrases.
# These candidates require native-speaker review before live activation.
KANNADA_KEYWORDS = {
    "cannot_stand": ["ನಿಲ್ಲಲು ಆಗುತ್ತಿಲ್ಲ", "ಎದ್ದು ನಿಲ್ಲಲು ಆಗುತ್ತಿಲ್ಲ"],
    "trouble_breathing": ["ಉಸಿರಾಡಲು ತೊಂದರೆ", "ಉಸಿರಾಟಕ್ಕೆ ತೊಂದರೆ"],
    "heavy_bleeding": [
        "ತುಂಬಾ ರಕ್ತ ಬರುತ್ತಿದೆ",
        "ಹೆಚ್ಚು ರಕ್ತಸ್ರಾವವಾಗುತ್ತಿದೆ",
        "ತುಂಬಾ ರಕ್ತಸ್ರಾವವಾಗುತ್ತಿದೆ",
        "ವಿಪರೀತ ರಕ್ತಸ್ರಾವವಾಗುತ್ತಿದೆ",
        "ನನ್ನ ಹಸುವಿಗೆ ತುಂಬಾ ರಕ್ತಸ್ರಾವವಾಗುತ್ತಿದೆ",
        "ನನ್ನ ಹಸುವಿನಿಂದ ವಿಪರೀತ ರಕ್ತಸ್ರಾವವಾಗುತ್ತಿದೆ",
    ],
    "bloated_belly": ["ಹೊಟ್ಟೆ ಉಬ್ಬಿಕೊಂಡಿದೆ", "ಹೊಟ್ಟೆ ಉಬ್ಬಿದೆ"],
    "calving_stuck": ["ಕರು ಹಾಕಲು ಆಗುತ್ತಿಲ್ಲ", "ಕರು ಹಾಕುವಾಗ ತೊಂದರೆ"],
    "staggering_or_poison": ["ತಡವರಿಸಿ ನಡೆಯುತ್ತಿದೆ", "ವಿಷ ತಿಂದಿದೆ"],
    "high_fever": ["ಹೆಚ್ಚು ಜ್ವರ", "ತೀವ್ರ ಜ್ವರ"],
    "not_eating": ["ಮೇವು ತಿನ್ನುತ್ತಿಲ್ಲ", "ಆಹಾರ ತಿನ್ನುತ್ತಿಲ್ಲ"],
    "milk_drop_or_blood": ["ಹಾಲು ಕಡಿಮೆಯಾಗಿದೆ", "ಹಾಲಿನಲ್ಲಿ ರಕ್ತ ಬರುತ್ತಿದೆ"],
    "hot_swollen_udder": ["ಕೆಚ್ಚಲು ಊದಿಕೊಂಡಿದೆ", "ಕೆಚ್ಚಲು ಬಿಸಿಯಾಗಿದೆ"],
    "watery_diarrhoea": ["ನೀರಿನಂತೆ ಸಗಣಿ ಹಾಕುತ್ತಿದೆ", "ತೆಳುವಾದ ಸಗಣಿ ಹಾಕುತ್ತಿದೆ"],
    "mouth_foot_sores": ["ಬಾಯಲ್ಲಿ ಹುಣ್ಣು", "ಗೊರಸಿನಲ್ಲಿ ಹುಣ್ಣು"],
    "discharge_after_calving": ["ಕರು ಹಾಕಿದ ನಂತರ ಸ್ರಾವ ಬರುತ್ತಿದೆ"],
    "mild_limp": ["ಕುಂಟುತ್ತಿದೆ", "ಕಾಲು ಕುಂಟುತ್ತಿದೆ"],
    "dull_but_eating": ["ಮಂಕಾಗಿದೆ ಆದರೆ ತಿನ್ನುತ್ತಿದೆ"],
    "mild_cough": ["ಕೆಮ್ಮುತ್ತಿದೆ", "ಕೆಮ್ಮು ಬರುತ್ತಿದೆ"],
}


# Provisional Kannada modifier phrases.
# These candidates require native-speaker review before live activation.
KANNADA_MODIFIERS = {
    "recently_calved": ["ಇತ್ತೀಚೆಗೆ ಕರು ಹಾಕಿದೆ", "ಈಗಷ್ಟೇ ಕರು ಹಾಕಿದೆ"],
    "pregnant": ["ಗರ್ಭಿಣಿಯಾಗಿದೆ", "ಗರ್ಭವಿದೆ"],
    "young_calf": ["ಎಳೆಯ ಕರು", "ಚಿಕ್ಕ ಕರು"],
    "getting_worse": ["ಸ್ಥಿತಿ ಹದಗೆಡುತ್ತಿದೆ", "ಆರೋಗ್ಯ ಇನ್ನಷ್ಟು ಕೆಡುತ್ತಿದೆ"],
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


# Provisional Devanagari Hindi modifier phrases.
# These candidates require review by a fluent Hindi speaker.
DEVANAGARI_HI_MODIFIERS = {
    "recently_calved": ["अभी बच्चा दिया है", "हाल ही में बच्चा दिया"],
    "pregnant": ["गर्भवती है", "गाभिन है"],
    "young_calf": ["छोटा बछड़ा", "बछड़ा छोटा है"],
    "getting_worse": ["हालत बिगड़ रही है", "तबीयत बिगड़ रही है"],
}


SUPPORTED_LANGUAGES = {"en", "hi", "kn"}


def _normalize(text: str) -> str:
    """Normalize case and punctuation while preserving word boundaries."""
    text = unicodedata.normalize("NFC", (text or "").lower())
    # Preserve Devanagari vowel marks and other characters in its Unicode block.
    text = re.sub(r"[^\w\s'\u0900-\u097f\u0c80-\u0cff]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _contains_phrase(text: str, phrase: str) -> bool:
    """Match a phrase while ignoring explicitly negated symptoms."""
    pattern = rf"(?<!\w){re.escape(phrase)}(?!\w)"

    negations = {
        "no", "not", "never", "without", "doesn't", "doesnt",
        "isn't", "isnt",
        "नहीं", "नही", "मत",
        "nahi", "nahin", "mat",
    }
    contrast_markers = {
        "but", "however", "although", "whereas",
        "लेकिन", "मगर", "पर", "lekin", "magar",
    }
    coordination_markers = {"and", "or", "और", "या"}
    forward_scope_boundaries = contrast_markers | coordination_markers

    phrase_words = phrase.split()
    # Negation inside a symptom phrase is part of that phrase:
    # e.g. "not eating" or "doodh nahi de rahi".
    phrase_contains_negation = any(
        word in negations for word in phrase_words
    )

    for match in re.finditer(pattern, text):
        before = text[:match.start()].strip().split()
        after = text[match.end():].strip().split()

        # A contrastive clause starts a fresh negation scope.
        for index in range(len(before) - 1, -1, -1):
            if before[index] in contrast_markers:
                before = before[index + 1:]
                break

        # A later coordinated symptom or clause must not negate this
        # symptom backwards (e.g. "high fever and is not eating").
        for index, word in enumerate(after):
            if word in forward_scope_boundaries:
                after = after[:index]
                break

        if not phrase_contains_negation:
            if any(word in negations for word in before[-3:]):
                continue
            if any(word in negations for word in after[:3]):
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

    # Hindi input may contain English, Romanized Hindi, or Devanagari.
    # Hindi phrase candidates remain provisional pending speaker review.
    phrase_dictionary = KEYWORDS
    if language == "hi":
        all_codes = dict.fromkeys(
            list(KEYWORDS)
            + list(ROMANIZED_HI_KEYWORDS)
            + list(DEVANAGARI_HI_KEYWORDS)
        )
        phrase_dictionary = {
            code: (
                KEYWORDS.get(code, [])
                + ROMANIZED_HI_KEYWORDS.get(code, [])
                + DEVANAGARI_HI_KEYWORDS.get(code, [])
            )
            for code in all_codes
        }
    elif language == "kn":
        # Enable only the provisional Kannada heavy-bleeding phrases.
        phrase_dictionary = {
            "heavy_bleeding": KANNADA_KEYWORDS["heavy_bleeding"]
        }

    symptoms = [
        code
        for code, phrases in phrase_dictionary.items()
        if any(_contains_phrase(normalized, phrase) for phrase in phrases)
    ]

    modifier_dictionary = MODIFIER_PHRASES
    if language == "hi":
        modifier_dictionary = {
            code: (
                MODIFIER_PHRASES.get(code, [])
                + DEVANAGARI_HI_MODIFIERS.get(code, [])
            )
            for code in dict.fromkeys(
                list(MODIFIER_PHRASES) + list(DEVANAGARI_HI_MODIFIERS)
            )
        }

    modifiers = [
        code
        for code, phrases in modifier_dictionary.items()
        if any(_contains_phrase(normalized, phrase) for phrase in phrases)
    ]

    if symptoms:
        confidence = 0.70 if language in {"hi", "kn"} else 0.85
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