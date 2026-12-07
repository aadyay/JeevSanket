# K13 — Multilingual Extraction Implementation Status

## 1. Scope

This work addresses the multilingual symptom-extraction request for JeevSanket.

The objective is to recognize supported symptom phrases and map them to the existing symptom IDs without changing the backend response contract or triage rules.

This is a partial implementation. It does not establish general Hindi or Kannada language support.

## 2. Implemented changes

### 2.1 Romanized Hindi and Hinglish phrase mappings

Added a small, evidence-backed phrase dictionary in `app/extract.py`.

| Input phrase | Existing symptom ID |
|---|---|
| `patala gobar` | `watery_diarrhoea` |
| `doodh nahi de rahi` | `milk_drop_or_blood` |
| `low milking problem` | `milk_drop_or_blood` |

The mappings are based on reviewed KCC examples. They are not a comprehensive vocabulary or an independently validated language benchmark.

The extractor accepts `hi` and locale variants such as `hi-IN`. English phrase matching is retained for mixed Hindi-English input.

### 2.2 Confidence handling

- Recognized Hindi-locale symptom input receives confidence `0.70`.
- Recognized English symptom input retains confidence `0.85`.
- Modifier-only input retains confidence `0.70`.
- Unrecognized input receives confidence `0.35`.
- Unsupported language codes remain capped at confidence `0.35`.

These values are implementation heuristics, not calibrated probabilities or measured accuracy scores.

### 2.3 Negation handling

Updated `_contains_phrase()` so a negated occurrence does not prevent the matcher from checking later occurrences of the same phrase.

Added a regression test for:

`cow has no cough, but the calf is coughing`

The expected result is `mild_cough`.

Existing English negation tests and the Hindi reduced-milk phrase test also pass.

The negation implementation remains a simple three-word context check. It is not a complete natural-language negation system. Hindi negation is not generally implemented; the phrase `doodh nahi de rahi` is an explicit symptom phrase and must not be suppressed.

### 2.4 Triage integration

Added `tests/test_multilingual_triage.py` to verify that recognized Hindi phrases map to existing symptom IDs and pass through the existing triage engine.

- `watery_diarrhoea` maps to the existing amber category.
- `milk_drop_or_blood` maps to the existing amber category.
- Unrecognized Hindi text retains the existing low-confidence fallback.

The triage implementation and `k1-v1` rule version were not changed.

Note: the unrecognized-input test returns red because the existing triage rules escalate low-confidence cases. This does not mean a red-flag symptom was recognized.

## 3. Test results

Full test command:

`python -m pytest -q`

Latest result:

- 46 tests passed
- 4 deprecation warnings
- 0 test failures

The tests establish implementation and regression behaviour for the tested examples. They do not establish real-world language accuracy, clinical validity, or speech-recognition performance.

## 4. Language coverage and limitations

### English

Existing English phrase matching is retained. The negation matcher has one additional regression fix.

### Hindi

Current coverage is limited to the three Romanized Hindi/Hinglish phrase mappings listed above.

Not implemented or validated:

- General Hindi vocabulary coverage
- Devanagari Hindi symptom extraction
- General Hindi negation handling
- Hindi modifier phrase recognition
- Hindi duration extraction
- Independent native-speaker validation

The current `hi` language handling must not be interpreted as comprehensive Hindi support.

### Kannada

Kannada phrase recognition has not been enabled.

The inspected KCC evidence did not provide a verified Kannada livestock-health query benchmark. No Kannada-speaking reviewer is currently available to validate candidate symptom phrases.

Unreviewed Kannada translations should not be activated as production symptom mappings. Kannada remains unsupported and subject to the existing low-confidence fallback.

## 5. Duration, worsening symptoms, and speech validation

### Duration

Duration extraction has not been implemented.

The existing intake/confirmation flow and data model require coordination before duration can be reliably carried through to triage. The current confirmation route uses a hardcoded `days_unwell=1`.

This should be addressed with the backend owner rather than silently changing the response or persistence contract.

### Worsening symptoms

The existing English `getting_worse` modifier phrases remain unchanged.

Hindi and Kannada worsening-symptom phrases have not been added or validated.

### Speech and noisy-input validation

No actual noisy-speech validation results are available for this implementation.

The browser-based speech-check page is a test aid, not evidence of completed validation. No exported result dataset has been reviewed. Server-side speech functions remain unimplemented.

A native-speaker review and a documented speech test set are required before claiming Kannada speech support or validated noisy-speech performance.

## 6. Files changed

- `app/extract.py`
- `tests/test_extract.py`
- `tests/test_multilingual_triage.py`

No changes were made to:

- `app/rules.py`
- API request or response models
- Database schema
- Backend route ownership or confirmation flow

## 7. Pending work and coordination

1. Obtain native-speaker review for Hindi phrase coverage and any proposed Kannada phrases.
2. Build a representative Hindi and Kannada test set with expected symptom IDs.
3. Add duration extraction only after agreeing on the API and persistence contract with the backend owner.
4. Validate Hindi/Kannada worsening modifiers before adding mappings.
5. Run and document actual speech-recognition tests, including noisy conditions, where suitable speakers and devices are available.
6. Reassess confidence values using a labelled evaluation set rather than treating the current heuristics as accuracy estimates.
7. Keep farmer confirmation and human review for uncertain inputs.

## 8. Overall status

This is a limited, tested Romanized Hindi/Hinglish extraction update with an English negation regression fix.

It preserves existing symptom IDs, triage rules, and backend contracts.

It is not a complete Hindi/Kannada implementation and should not be presented as validated multilingual or speech support.
