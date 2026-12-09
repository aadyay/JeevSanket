# K13 — Multilingual Extraction Implementation Status

## 1. Scope

This work extends JeevSanket's existing symptom extraction with limited Hindi phrase recognition and prepares provisional Kannada phrase candidates.

The implementation prioritises safe triage behaviour, preservation of existing symptom IDs, and the existing API response contract.

This is a partial implementation. It does not establish comprehensive Hindi or Kannada support, clinical validity, or validated speech recognition.

## 2. Implemented changes

### 2.1 Romanized Hindi and Hinglish phrase mappings

The extractor retains a small, evidence-backed Romanized Hindi/Hinglish dictionary.

| Input phrase | Existing symptom ID |
|---|---|
| `patala gobar` | `watery_diarrhoea` |
| `doodh nahi de rahi` | `milk_drop_or_blood` |
| `low milking problem` | `milk_drop_or_blood` |

These mappings are based on reviewed KCC examples. They are not a comprehensive vocabulary or an independently validated language benchmark.

### 2.2 Devanagari Hindi phrase mappings

Added provisional Devanagari Hindi phrase candidates covering all 16 symptom IDs already supported by the extractor:

- `cannot_stand`
- `trouble_breathing`
- `heavy_bleeding`
- `bloated_belly`
- `calving_stuck`
- `staggering_or_poison`
- `high_fever`
- `not_eating`
- `milk_drop_or_blood`
- `hot_swollen_udder`
- `watery_diarrhoea`
- `mouth_foot_sores`
- `discharge_after_calving`
- `mild_limp`
- `dull_but_eating`
- `mild_cough`

For `hi` input, the extractor combines English, Romanized Hindi, and Devanagari phrase matching.

The new Devanagari candidates have mechanical regression-test coverage but still require review by a fluent Hindi speaker. They must not be treated as independently validated translations or comprehensive Hindi vocabulary.

### 2.3 Hindi modifier phrases

Added provisional Devanagari phrases for four existing modifiers:

- `recently_calved`
- `pregnant`
- `young_calf`
- `getting_worse`

These are combined with existing English modifier handling for Hindi input. They are mechanically tested but still require fluent-speaker review.

No duration extraction was added.

### 2.4 Negation handling

The phrase matcher includes simple negation-context handling in English and Hindi. Text is canonicalized using Unicode NFC normalization before matching.

Negation scope distinguishes contrastive boundaries (`but`, `however`, and supported Hindi equivalents) from coordination (`and`, `or`, `और`, `या`). Backward negation context is retained across coordinated symptom mentions, while forward scope boundaries prevent a later coordinated clause's negation from suppressing an earlier positive symptom.

Regression coverage includes:

- `cow has no cough, but the calf is coughing`
- `The cow has no fever or cough.`
- `The cow has no fever and no cough.`
- `The cow has no fever, but it has a cough.`
- `The cow has high fever but no cough.`
- Canonically equivalent composed and decomposed Hindi Unicode input.

Internal symptom phrases such as `doodh nahi de rahi` and `not eating` remain recognizable rather than being incorrectly suppressed.

This is a limited context-based implementation, not comprehensive natural-language negation understanding.

### 2.5 Confidence handling and triage safety

Extraction confidence and clinical urgency are now treated separately.

Previously, the triage engine promoted a case by one level whenever extraction confidence was below `0.6`. This could incorrectly turn an ordinary AMBER case into RED based only on extraction uncertainty.

That confidence-based escalation has been removed.

Current behaviour:

- Low extraction confidence alone does not promote an ordinary AMBER case to RED.
- Low extraction confidence alone does not promote a GREEN case to AMBER.
- Unrecognised input retains the existing AMBER human-review fallback.
- Explicitly recognised RED-flag symptoms continue to follow the existing RED escalation rules.
- Existing clinical modifier, duration, and worsening rules remain in place.

The `confidence` argument remains in the triage function for compatibility. The triage response structure and `k1-v1` rule version remain unchanged.

Confidence values remain implementation heuristics, not calibrated probabilities or measured accuracy scores. Current extraction values include:

- Recognized Hindi-locale symptom input: `0.70`
- Recognized English symptom input: `0.85`
- Modifier-only input: `0.70`
- Unrecognized input: `0.35`
- Unsupported language codes: capped at `0.35`

The confidence-policy change intentionally corrects the unsafe escalation behaviour. Existing symptom classification and explicit clinical escalation rules are covered by regression tests.

### 2.6 Provisional Kannada dictionaries — inactive

Added two separate provisional dictionaries in `app/extract.py`:

- `KANNADA_KEYWORDS`: candidate phrases for all 16 existing symptom IDs.
- `KANNADA_MODIFIERS`: candidate phrases for all four existing modifiers.

These dictionaries are isolated from the live extraction pathway.

Specifically:

- Kannada dictionaries are not connected to `extract_symptoms()`.
- `SUPPORTED_LANGUAGES` remains `{"en", "hi"}`.
- No Kannada-specific extraction branch is active.
- No Kannada confidence policy has been activated.
- No Kannada phrase can currently trigger live triage through these dictionaries.

The provisional phrase-matching tests verify dictionary coverage and intended ID matching. They do not verify linguistic correctness or clinical meaning.

Unrecognised Kannada input remains subject to the unsupported-language fallback and reaches AMBER human review.

Kannada must remain disabled in live triage until native-speaker review, validation data, and an agreed confidence policy are available.

## 3. Test results

### Provisional Kannada dictionary tests

Command:

`python -m pytest tests/test_provisional_kannada.py -q`

Latest result:

- 6 passed

These tests cover all 16 symptom IDs, all four modifier IDs, phrase-to-ID dictionary matching, Kannada remaining disabled, and no accidental extraction from unrecognised Kannada input.

### Multilingual triage integration tests

Command:

`python -m pytest tests/test_multilingual_triage.py -q`

Latest result:

- 4 passed

Coverage includes Hindi symptom-to-triage integration and the AMBER human-review fallback for unrecognised Hindi and Kannada input.

### Full project test suite

Command:

`python -m pytest -q`

Latest result:

- 70 passed
- 4 warnings
- 0 failures

The warnings are dependency/framework deprecation warnings.

### Triage evaluation

Command:

`python tests/run_triage_eval.py`

Latest result:

- 30 passed
- 0 failed

Coverage includes explicit RED symptoms, AMBER and GREEN cases, modifiers, worsening, low-confidence cases, unrecognised input, and RED precedence.

These tests establish implementation and regression behaviour for the tested examples. They do not establish real-world language accuracy, clinical validity, or speech-recognition performance.

## 4. Language coverage and limitations

### English

Existing English symptom mappings remain in place. The negation matcher uses NFC-normalized text, directional negation scope, and regression coverage for coordinated symptoms and contrastive clauses.

The low-confidence escalation policy was corrected so extraction uncertainty alone does not increase clinical urgency. Explicit RED symptoms and existing clinical escalation rules remain covered by regression tests.

### Hindi

Current implementation includes:

- Limited evidence-backed Romanized Hindi/Hinglish mappings.
- Provisional Devanagari phrase candidates for all 16 existing symptom IDs.
- Four provisional Devanagari modifier mappings.
- NFC Unicode normalization and directional English/Hindi negation-context handling.
- Existing Hindi triage integration.

Still pending:

- Fluent-speaker review of the new Devanagari phrases and modifiers.
- Comprehensive Hindi vocabulary and negation coverage.
- Hindi duration extraction.
- A representative, independently annotated Hindi livestock-health benchmark.
- Measured real-world Hindi extraction accuracy.

The current `hi` handling must not be interpreted as comprehensive or independently validated Hindi support.

### Kannada

Provisional symptom and modifier dictionaries have been prepared for extraction-only evaluation.

Kannada remains disabled:

- `kn` is not in `SUPPORTED_LANGUAGES`.
- The provisional dictionaries are not connected to live extraction.
- No Kannada triage activation has occurred.

The inspected KCC evidence did not provide a verified Kannada livestock-health query benchmark. No Kannada-speaking reviewer is currently available to validate the candidate phrases.

Native-speaker review is pending. The mappings must remain provisional until their wording, symptom meaning, modifiers, and negation behaviour have been reviewed.

## 5. Duration, worsening symptoms, and speech validation

### Duration

Duration extraction has not been implemented.

The existing intake/confirmation flow and data model require coordination before duration can reliably be carried through to triage. The current confirmation route uses a hardcoded `days_unwell=1`.

This should be addressed with the backend owner rather than by silently changing the response or persistence contract.

### Worsening symptoms

The existing English `getting_worse` modifier remains supported.

A provisional Devanagari Hindi `getting_worse` modifier has been added and mechanically tested. It still requires fluent-speaker review.

A provisional Kannada `getting_worse` candidate is present in the inactive Kannada modifier dictionary. It has not been enabled or validated.

### Speech and noisy-input validation

No actual microphone or noisy-speech validation results are available for this implementation.

The browser-based speech-check page is a test aid, not evidence of completed validation. No exported result dataset has been reviewed. Server-side speech functions remain unimplemented.

A native-speaker review and a documented speech test set are required before claiming validated Hindi/Kannada speech support or noisy-speech performance.

## 6. Files changed and implementation boundaries

Current implementation and test changes include:

- `app/extract.py`
- `app/rules.py`
- `tests/test_extract.py`
- `tests/test_provisional_kannada.py`
- `tests/test_multilingual_triage.py`
- `tests/triage_cases.json`
- `reports/K13_MULTILINGUAL_IMPLEMENTATION_STATUS.md`

No changes were made to:

- API request or response models
- Database schema
- Backend route ownership or confirmation flow

The triage function signature and response structure remain unchanged. The `k1-v1` rule version remains unchanged.

The Kannada dictionaries are present in the extractor file but remain isolated and inactive.

## 7. Pending work and coordination

1. Obtain fluent Hindi-speaker review of the provisional Devanagari symptom phrases and modifiers.
2. Obtain a Kannada-speaking reviewer before activating or treating Kannada candidates as validated mappings.
3. Build representative Hindi and Kannada livestock-health test sets with independently reviewed expected symptom IDs.
4. Keep Kannada disabled in live triage until phrase mappings and the confidence policy receive appropriate review.
5. Add duration extraction only after agreeing on the API and persistence contract with the backend owner.
6. Validate worsening modifiers before treating new language mappings as reliable.
7. Run and document actual microphone and noisy-speech tests when suitable speakers and devices are available.
8. Reassess confidence values using a labelled evaluation set rather than treating current heuristics as accuracy estimates.
9. Preserve farmer confirmation and human review for uncertain or unrecognised inputs.

## 8. Overall status

The implementation extends the existing English extractor with limited Romanized Hindi/Hinglish mappings, provisional Devanagari Hindi symptom and modifier candidates, NFC Unicode normalization, and directional English/Hindi negation-context handling.

The confidence-based triage escalation has been removed so extraction uncertainty alone does not increase clinical urgency. Explicit RED symptom escalation and existing clinical modifier rules remain covered by regression tests.

Provisional Kannada dictionaries cover all 16 symptom IDs and four modifier IDs, with extraction-only dictionary tests. Kannada remains unsupported and inactive in live extraction and triage.

Latest verification:

- Full project suite: 70 passed, 4 warnings, 0 failures.
- Triage evaluation: 30/30 passed.
- Provisional Kannada dictionary tests: 6 passed.
- Multilingual triage integration tests: 4 passed.

Hindi Devanagari candidates still require fluent-speaker review. Kannada candidates require native-speaker review, and no verified Kannada livestock-health benchmark or real microphone/noisy-speech validation is available.

The API response contract, triage response structure, and `k1-v1` rule version have been preserved.

This is a limited multilingual extraction update, not complete or independently validated multilingual support. No claim of validated Kannada support, clinical accuracy, or speech/noisy-audio performance should be made.
