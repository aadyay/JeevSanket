from app.extract import extract_symptoms


def test_basic_symptoms():
    result = extract_symptoms(
        "cow not eating since yesterday, milk is low",
        "en",
    )

    assert result["symptoms"] == [
        "not_eating",
        "milk_drop_or_blood",
    ]
    assert result["modifiers"] == []
    assert result["confidence"] == 0.85


def test_red_flag_symptom():
    result = extract_symptoms("cow cannot stand", "en")

    assert result["symptoms"] == ["cannot_stand"]
    assert result["confidence"] == 0.85


def test_multiple_symptoms():
    result = extract_symptoms(
        "cow has fever and is not eating",
        "en",
    )

    assert result["symptoms"] == [
        "high_fever",
        "not_eating",
    ]


def test_modifiers():
    result = extract_symptoms(
        "cow is pregnant and getting worse",
        "en",
    )

    assert result["symptoms"] == []
    assert result["modifiers"] == [
        "pregnant",
        "getting_worse",
    ]
    assert result["confidence"] == 0.70


def test_negated_symptoms_are_not_extracted():
    cases = [
        "cow has no fever",
        "cow is not coughing",
        "cow has no trouble breathing",
    ]

    for text in cases:
        result = extract_symptoms(text, "en")
        assert result["symptoms"] == []
        assert result["confidence"] == 0.35


def test_not_eating_is_still_a_symptom():
    result = extract_symptoms("cow is not eating", "en")

    assert result["symptoms"] == ["not_eating"]
    assert result["confidence"] == 0.85


def test_unknown_text_is_low_confidence():
    result = extract_symptoms(
        "cow seems unusual today",
        "en",
    )

    assert result["symptoms"] == []
    assert result["modifiers"] == []
    assert result["confidence"] == 0.35
