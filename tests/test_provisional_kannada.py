"""Extraction-only checks for provisional Kannada phrase candidates.

These tests verify dictionary matching, not linguistic correctness.
All Kannada candidates still require native-speaker review.
"""

from app.extract import (
    KANNADA_KEYWORDS,
    KANNADA_MODIFIERS,
    SUPPORTED_LANGUAGES,
    _contains_phrase,
    _normalize,
    extract_symptoms,
)


EXPECTED_SYMPTOM_IDS = {
    "cannot_stand",
    "trouble_breathing",
    "heavy_bleeding",
    "bloated_belly",
    "calving_stuck",
    "staggering_or_poison",
    "high_fever",
    "not_eating",
    "milk_drop_or_blood",
    "hot_swollen_udder",
    "watery_diarrhoea",
    "mouth_foot_sores",
    "discharge_after_calving",
    "mild_limp",
    "dull_but_eating",
    "mild_cough",
}

EXPECTED_MODIFIER_IDS = {
    "recently_calved",
    "pregnant",
    "young_calf",
    "getting_worse",
}


def matching_ids(text, dictionary):
    normalized = _normalize(text)
    return [
        code
        for code, phrases in dictionary.items()
        if any(
            _contains_phrase(normalized, _normalize(phrase))
            for phrase in phrases
        )
    ]


def test_provisional_kannada_dictionary_covers_all_16_symptom_ids():
    assert set(KANNADA_KEYWORDS) == EXPECTED_SYMPTOM_IDS


def test_each_provisional_kannada_symptom_phrase_maps_to_its_id():
    for expected_id, phrases in KANNADA_KEYWORDS.items():
        assert phrases
        for phrase in phrases:
            assert matching_ids(phrase, KANNADA_KEYWORDS) == [expected_id]


def test_provisional_kannada_dictionary_covers_all_supported_modifiers():
    assert set(KANNADA_MODIFIERS) == EXPECTED_MODIFIER_IDS


def test_each_provisional_kannada_modifier_phrase_maps_to_its_id():
    for expected_id, phrases in KANNADA_MODIFIERS.items():
        assert phrases
        for phrase in phrases:
            assert matching_ids(phrase, KANNADA_MODIFIERS) == [expected_id]


def test_kannada_is_enabled_for_reviewed_heavy_bleeding_only():
    assert "kn" in SUPPORTED_LANGUAGES

    reviewed = extract_symptoms(KANNADA_KEYWORDS["heavy_bleeding"][0], "kn")
    assert reviewed["symptoms"] == ["heavy_bleeding"]

    unreviewed_phrase = KANNADA_KEYWORDS["cannot_stand"][0]
    unreviewed = extract_symptoms(unreviewed_phrase, "kn")
    assert "cannot_stand" not in unreviewed["symptoms"]


def test_unrecognised_kannada_input_does_not_extract_provisional_phrases():
    result = extract_symptoms("ಅಪರಿಚಿತ ಪಠ್ಯ", "kn")

    assert result["symptoms"] == []
    assert result["modifiers"] == []
    assert result["confidence"] <= 0.35
