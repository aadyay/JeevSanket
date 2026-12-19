import unicodedata

from app.extract import extract_symptoms
from app.rules import triage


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
        "cow has high fever and is not eating",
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


def test_inappitance_is_recognized_as_not_eating():
    result = extract_symptoms(
        "cow showing signs of inappitance",
        "en",
    )
    assert result["symptoms"] == ["not_eating"]


def test_decrease_appetite_is_recognized_as_not_eating():
    result = extract_symptoms(
        "bull showing decrease appetite",
        "en",
    )
    assert result["symptoms"] == ["not_eating"]


def test_low_milk_production_is_recognized():
    result = extract_symptoms(
        "low milk production in goat",
        "en",
    )
    assert result["symptoms"] == ["milk_drop_or_blood"]


def test_loose_motions_are_recognized_as_diarrhoea():
    result = extract_symptoms(
        "how to control loose motions in cow",
        "en",
    )
    assert result["symptoms"] == ["watery_diarrhoea"]


def test_ephemeral_fever_is_not_misclassified_as_high_fever():
    result = extract_symptoms(
        "bull is suffering from ephemeral fever",
        "en",
    )
    assert "high_fever" not in result["symptoms"]


def test_offed_with_weakness_is_recognized_as_not_eating():
    result = extract_symptoms(
        "young ducklings are suffering from offed and weakness",
        "en",
    )
    assert "not_eating" in result["symptoms"]


def test_herbicide_applied_grass_ingestion_is_recognized_as_poisoning():
    result = extract_symptoms(
        "Farmer asked about ox eat Herbicide applied grass",
        "en",
    )
    assert "staggering_or_poison" in result["symptoms"]


def test_ate_herbicide_treated_grass_is_recognized_as_poisoning():
    result = extract_symptoms(
        "ox ate herbicide-treated grass",
        "en",
    )
    assert "staggering_or_poison" in result["symptoms"]


def test_denied_herbicide_ingestion_is_not_recognized_as_poisoning():
    result = extract_symptoms(
        "ox did not eat herbicide applied grass",
        "en",
    )
    assert "staggering_or_poison" not in result["symptoms"]


def test_romanized_hindi_watery_diarrhoea_from_kcc_example():
    result = extract_symptoms(
        "bhas patala gobar kar rahi hai",
        "hi",
    )
    assert result["symptoms"] == ["watery_diarrhoea"]
    assert result["confidence"] == 0.70


def test_romanized_hindi_reduced_milk_from_kcc_example():
    result = extract_symptoms(
        "bhains doodh nahi de rahi hai",
        "hi",
    )
    assert result["symptoms"] == ["milk_drop_or_blood"]
    assert result["confidence"] == 0.70


def test_hindi_locale_code_and_mixed_english_phrase():
    result = extract_symptoms(
        "COW ME LOW MILKING PROBLEM",
        "hi-IN",
    )
    assert result["symptoms"] == ["milk_drop_or_blood"]
    assert result["confidence"] == 0.70


def test_english_negation_still_works_for_hindi_locale():
    result = extract_symptoms(
        "cow has no cough",
        "hi",
    )
    assert result["symptoms"] == []
    assert result["confidence"] == 0.35


def test_negated_first_mention_does_not_hide_later_positive_mention():
    result = extract_symptoms(
        "cow has no cough, but the calf is coughing",
        "en",
    )

    assert result["symptoms"] == ["mild_cough"]
    assert result["confidence"] == 0.85


def test_negation_does_not_cross_but_clause():
    result = extract_symptoms(
        "cow has no fever but cough",
        "en",
    )

    assert result["symptoms"] == ["mild_cough"]
    assert result["confidence"] == 0.85


def test_high_fever_alternative_wording():
    result = extract_symptoms(
        "cow has no cough but fever is high",
        "en",
    )

    assert result["symptoms"] == ["high_fever"]
    assert result["confidence"] == 0.85


def test_devanagari_hindi_high_fever():
    result = extract_symptoms("गाय को तेज बुखार है", "hi")

    assert result["symptoms"] == ["high_fever"]
    assert result["confidence"] == 0.70


def test_devanagari_hindi_not_eating():
    result = extract_symptoms("गाय खाना नहीं खा रहा", "hi")

    assert result["symptoms"] == ["not_eating"]
    assert result["confidence"] == 0.70


def test_devanagari_hindi_watery_diarrhoea():
    result = extract_symptoms("भैंस को पानी जैसा गोबर हो रहा है", "hi")

    assert result["symptoms"] == ["watery_diarrhoea"]
    assert result["confidence"] == 0.70

def test_devanagari_negated_fever_is_not_extracted():
    result = extract_symptoms("गाय को तेज बुखार नहीं है", "hi")
    assert "high_fever" not in result["symptoms"]


def test_romanized_hindi_milk_negation_phrase_remains_a_symptom():
    result = extract_symptoms("bhains doodh nahi de rahi hai", "hi")
    assert "milk_drop_or_blood" in result["symptoms"]


def test_devanagari_contrast_allows_later_positive_symptom():
    result = extract_symptoms("बुखार नहीं है लेकिन खांसी हो रही है", "hi")
    assert result["symptoms"] == ["mild_cough"]

def test_devanagari_recently_calved_modifier():
    result = extract_symptoms("गाय ने अभी बच्चा दिया है", "hi")
    assert "recently_calved" in result["modifiers"]


def test_devanagari_pregnant_modifier():
    result = extract_symptoms("गाय गर्भवती है", "hi")
    assert "pregnant" in result["modifiers"]


def test_devanagari_young_calf_modifier():
    result = extract_symptoms("यह छोटा बछड़ा है", "hi")
    assert "young_calf" in result["modifiers"]


def test_devanagari_getting_worse_modifier():
    result = extract_symptoms("गाय की हालत बिगड़ रही है", "hi")
    assert "getting_worse" in result["modifiers"]


def test_natural_variations_of_not_eating():
    cases = [
        "my cow has not eaten since yesterday",
        "my cow hasn't eaten since yesterday",
        "cow had not eaten today",
        "cow did not eat yesterday",
        "cow didn't eat today",
        "cow has not been eating",
        "cow is refusing to eat",
        "cow is not taking food",
    ]

    for text in cases:
        result = extract_symptoms(text, "en")
        assert result["symptoms"] == ["not_eating"], text
        assert result["confidence"] == 0.85, text


def test_inappitance_is_recognized_as_not_eating():
    result = extract_symptoms("cow showing signs of inappitance", "en")
    assert result["symptoms"] == ["not_eating"]


def test_decrease_appetite_is_recognized_as_not_eating():
    result = extract_symptoms("bull showing decrease appetite", "en")
    assert result["symptoms"] == ["not_eating"]


def test_low_milk_production_is_recognized():
    result = extract_symptoms("low milk production in goat", "en")
    assert result["symptoms"] == ["milk_drop_or_blood"]


def test_loose_motions_are_recognized_as_diarrhoea():
    result = extract_symptoms("how to control loose motions in cow", "en")
    assert result["symptoms"] == ["watery_diarrhoea"]


def test_ephemeral_fever_is_not_misclassified_as_high_fever():
    result = extract_symptoms("bull is suffering from ephemeral fever", "en")
    assert "high_fever" not in result["symptoms"]


def test_offed_with_weakness_is_recognized_as_not_eating():
    result = extract_symptoms(
        "young ducklings are suffering from offed and weakness", "en"
    )
    assert "not_eating" in result["symptoms"]


def test_herbicide_applied_grass_ingestion_is_recognized_as_poisoning():
    result = extract_symptoms(
        "Farmer asked about ox eat Herbicide applied grass", "en"
    )
    assert "staggering_or_poison" in result["symptoms"]


def test_ate_herbicide_treated_grass_is_recognized_as_poisoning():
    result = extract_symptoms("ox ate herbicide-treated grass", "en")
    assert "staggering_or_poison" in result["symptoms"]


def test_denied_herbicide_ingestion_is_not_recognized_as_poisoning():
    result = extract_symptoms("ox did not eat herbicide applied grass", "en")
    assert "staggering_or_poison" not in result["symptoms"]

def test_coordinated_negation_with_or_applies_to_both_symptoms():
    result = extract_symptoms("The cow has no fever or cough.", "en")
    assert result["symptoms"] == []


def test_coordinated_negation_with_and_applies_to_both_symptoms():
    result = extract_symptoms("The cow has no fever and no cough.", "en")
    assert result["symptoms"] == []


def test_negation_stops_at_but_after_coordinated_negation():
    result = extract_symptoms(
        "The cow has no fever, but it has a cough.",
        "en",
    )
    assert result["symptoms"] == ["mild_cough"]


def test_negation_after_but_does_not_hide_earlier_positive_symptom():
    result = extract_symptoms("The cow has high fever but no cough.", "en")
    assert result["symptoms"] == ["high_fever"]


def test_nfc_normalization_handles_decomposed_hindi_text():
    composed = "गाय को तेज बुखार नहीं है"
    decomposed = unicodedata.normalize("NFD", composed)

    composed_result = extract_symptoms(composed, "hi")
    decomposed_result = extract_symptoms(decomposed, "hi")

    assert decomposed_result["symptoms"] == composed_result["symptoms"]
    assert decomposed_result["confidence"] == composed_result["confidence"]


def test_kannada_heavy_bleeding_is_extracted_as_red_flag():
    result = extract_symptoms("ಹಸುವಿಗೆ ತುಂಬಾ ರಕ್ತ ಬರುತ್ತಿದೆ", "kn-IN")

    assert result["symptoms"] == ["heavy_bleeding"]
    assert result["confidence"] == 0.70

    decision = triage(
        result["symptoms"],
        result["modifiers"],
        result["confidence"],
        0,
    )
    assert decision["level"] == "red"
    assert decision["urgent"] is True


def test_kannada_natural_heavy_bleeding_phrases():
    cases = [
        "ನನ್ನ ಹಸುವಿಗೆ ತುಂಬಾ ರಕ್ತಸ್ರಾವವಾಗುತ್ತಿದೆ",
        "ನನ್ನ ಹಸುವಿನಿಂದ ವಿಪರೀತ ರಕ್ತಸ್ರಾವವಾಗುತ್ತಿದೆ",
        "ಹಸುವಿಗೆ ಹೆಚ್ಚು ರಕ್ತಸ್ರಾವವಾಗುತ್ತಿದೆ",
    ]

    for text in cases:
        result = extract_symptoms(text, "kn")

        assert result["symptoms"] == ["heavy_bleeding"], text
        assert result["confidence"] == 0.70

        decision = triage(
            result["symptoms"],
            result["modifiers"],
            result["confidence"],
            0,
        )

        assert decision["level"] == "red"
        assert decision["urgent"] is True
