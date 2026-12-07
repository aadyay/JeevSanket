"""Integration checks for Hindi extraction with existing triage rules."""

from app.extract import extract_symptoms
from app.rules import triage


def test_hindi_diarrhoea_maps_to_existing_amber_triage():
    extracted = extract_symptoms(
        "bhas patala gobar kar rahi hai",
        "hi",
    )
    result = triage(
        extracted["symptoms"],
        extracted["modifiers"],
        extracted["confidence"],
    )

    assert extracted["symptoms"] == ["watery_diarrhoea"]
    assert result["level"] == "amber"
    assert result["urgent"] is True
    assert result["rule_version"] == "k1-v1"


def test_hindi_reduced_milk_maps_to_existing_amber_triage():
    extracted = extract_symptoms(
        "bhains doodh nahi de rahi hai",
        "hi",
    )
    result = triage(
        extracted["symptoms"],
        extracted["modifiers"],
        extracted["confidence"],
    )

    assert extracted["symptoms"] == ["milk_drop_or_blood"]
    assert result["level"] == "amber"
    assert result["urgent"] is True
    assert result["rule_version"] == "k1-v1"


def test_unrecognized_hindi_text_keeps_human_review_fallback():
    extracted = extract_symptoms(
        "pashu sambandhi jankari",
        "hi",
    )
    result = triage(
        extracted["symptoms"],
        extracted["modifiers"],
        extracted["confidence"],
    )

    assert extracted["symptoms"] == []
    assert extracted["confidence"] == 0.35
    assert result["level"] == "amber"
    assert result["urgent"] is True
    assert result["rule_version"] == "k1-v1"


def test_unrecognized_kannada_text_keeps_amber_human_review_fallback():
    extracted = extract_symptoms(
        "ಅಪರಿಚಿತ ಪಠ್ಯ",
        "kn",
    )
    result = triage(
        extracted["symptoms"],
        extracted["modifiers"],
        extracted["confidence"],
    )

    assert extracted["symptoms"] == []
    assert extracted["modifiers"] == []
    assert extracted["confidence"] <= 0.35
    assert result["level"] == "amber"
    assert result["urgent"] is True
    assert result["rule_version"] == "k1-v1"
