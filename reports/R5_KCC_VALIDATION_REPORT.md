# R5 — Kisan Call Centre (KCC) Data and Extractor Validation

**Owner:** Kavya
**Project:** JeevSanket
**Branch:** `kavya/intelligence`
**Pilot district:** Mandya, Karnataka
**Status:** Evaluation and annotation review completed; integration pending.

## 1. Objective and scope

R5 evaluates whether the existing symptom extractor identifies symptom mentions in Kisan Call Centre (KCC) animal-health queries.

The extractor is evaluated as a conservative text-extraction component. It does not diagnose diseases, prescribe treatment, or determine urgency. Existing deterministic triage rules remain separate.

No changes were made to `app/extract.py` or the shared symptom contract during this evaluation.

## 2. Data sources and coverage

The primary source was `skylord/KCC-Sample-Dataset-100k`, a 100,000-record sample derived from KCC data. The Hugging Face dataset declares Apache 2.0. Its underlying KCC source is attributed to the Government Open Data Platform India and the Government Open Data License–India.

A filtered subset of 261 animal-health disease-management/reporting records was manually reviewed.

The 261 records cover 19 states:

| State | Records |
|---|---:|
| Andhra Pradesh | 1 |
| Assam | 55 |
| Bihar | 28 |
| Chhattisgarh | 1 |
| Gujarat | 1 |
| Haryana | 20 |
| Himachal Pradesh | 6 |
| Madhya Pradesh | 11 |
| Maharashtra | 4 |
| Manipur | 4 |
| Mizoram | 1 |
| Odisha | 12 |
| Punjab | 9 |
| Rajasthan | 3 |
| Telangana | 5 |
| Tripura | 1 |
| Uttar Pradesh | 93 |
| Uttarakhand | 5 |
| West Bengal | 1 |
| **Total** | **261** |

There were no Karnataka records in this 261-record disease subset. This subset is therefore not a Mandya-specific evaluation set and should not be represented as one.

## 3. Language review

The source dataset did not provide a reliable query-language field for this subset. Language categories were reviewed from the query text.

The 56 Romanized-Hindi candidate records were manually reviewed. Their final proposed labels were:
- Romanized Hindi: 44
- Mixed Hindi-English: 11
- English: 1

For the 50-record independent-annotation sample, the adjudicated language labels take precedence over the 56-record review when the record appears in both.

The effective canonical language distribution across all 261 records is:

| Language | Records |
|---|---:|
| English | 205 |
| Romanized Hindi | 46 |
| Mixed Hindi-English | 9 |
| Hindi (Devanagari) | 1 |
| **Total** | **261** |

Only the 205 English records were considered for English extractor evaluation. No Hindi or Kannada extraction performance is claimed.

## 4. Annotation methodology and independent review

A 50-record sample was independently annotated by a second reviewer. The original first-annotator and second-annotator files were preserved unchanged.

The comparison produced 29 field-level disagreements across 20 unique records.

### Inter-annotator agreement

| Field | Exact agreement | Cohen's kappa |
|---|---:|---:|
| Language review | 37/50 (74%) | 0.425 |
| Animal-health relevance | 43/50 (86%) | 0.773 |
| Symptom relevance | 42/50 (84%) | 0.713 |
| Symptom codes | 49/50 (98%) | 0.000 |

The symptom-code kappa is not informative because 49 of the 50 records had blank codes from both annotators. The one disagreement therefore dominates the statistic.

Language disagreement included Romanized Hindi category variation and formatting differences in the Devanagari label. The final language labels were normalized to a consistent set of categories.

### Adjudication policy

The team-approved policy distinguishes:
1. Animal-health relevance.
2. Symptom or illness relevance.
3. Assignment of a specific existing contract symptom code.

A disease or illness query may be symptom-related without matching an existing contract code. A code is assigned only when the wording supports it; severity and additional symptoms are not inferred. Ambiguity is retained as unclear only when the query is genuinely ambiguous.

The adjudicated file contains 50 records:
- 13 records with resolutions after team review.
- 37 records where original labels were retained.

Original labels from both annotators are preserved in the adjudicated file. Every disputed record has a resolution note.

The annotations were independently reviewed and then adjudicated with team review and assistant support. They are not clinical ground truth.

## 5. Extractor evaluation method

The validated evaluator:
- Applies adjudicated labels to records in the 50-record sample.
- Applies the 56-record language review to other records in that review.
- Retains first-pass labels for remaining records.
- Evaluates only English records with an explicit existing symptom code or a clear symptom-related negative.
- Excludes non-English records, unmapped symptom reports, and unclear/other labels.

The evaluation is therefore a limited, partially adjudicated dataset, not a fully independently validated benchmark.

## 6. Validated results

| Metric | Result |
|---|---:|
| Total reviewed records | 261 |
| English records after language review | 205 |
| Eligible evaluation records | 156 |
| Excluded non-English records | 56 |
| Excluded unmapped symptom reports | 20 |
| Excluded unclear/other records | 29 |
| True positives | 2 |
| False positives | 1 |
| False negatives | 6 |
| Precision | 0.6667 |
| Recall | 0.2500 |
| F1 | 0.3636 |
| Exact-match accuracy | 0.9551 |

Exact-match accuracy is not a suitable headline metric here because the eligible set contains many negative records and few positive symptom-code examples. Precision, recall, F1, the confusion counts, and the small number of positive examples should be reported together.

### Adjudicated subset and remaining records

The 50-record adjudicated sample contributed 23 eligible English evaluation records:
- 0 true positives
- 0 false positives
- 1 false negative
- No positive predictions, so precision is undefined.
- Recall: 0.0; F1: 0.

The remaining single-annotator subset contributed 133 eligible records:
- 2 true positives
- 1 false positive
- 5 false negatives
- Precision: 0.6667
- Recall: 0.2857
- F1: 0.4000

The adjudicated subset is too small and sparse to support a stable standalone performance estimate.

### Preliminary results retained separately

The preliminary first-pass evaluation remains preserved in `results/kcc_extraction_results.json`.

Its earlier result was:
- 155 eligible records
- 2 true positives, 1 false positive, 5 false negatives
- Precision: 0.6667
- Recall: 0.2857
- F1: 0.4000
- Exact-match accuracy: 0.9613

The validated evaluation is reported separately in `results/kcc_extraction_results_validated.json`. The preliminary result has not been overwritten.

## 7. Error analysis

The validated error analysis contains six false negatives and one false positive.

### False negatives

| Query wording pattern | Expected code | Observation |
|---|---|---|
| `INAPPITANCE` | `not_eating` | Misspelled appetite-related wording |
| `decrease appetite` | `not_eating` | Phrase variant not covered |
| `OFFED` | `not_eating` | Informal/off-feed wording |
| `low milk production` | `milk_drop_or_blood` | Production-drop wording not covered |
| Herbicide-applied grass ingestion | `staggering_or_poison` | Exposure wording not recognized |
| `loose motions` | `watery_diarrhoea` | Common phrase variant not covered |

### False positive

The query about a bull suffering from `EPHIMERAL FEVER` triggered `high_fever` because the extractor includes the generic word `fever`.

A disease name containing the word fever does not by itself establish that the animal has a high temperature. This phrase requires contextual review.

### Candidate improvements for team review

The phrase-review file proposes:
- `not_eating`: inappetance, inappetence, decreased appetite, decrease appetite, off feed, off-feed.
- `milk_drop_or_blood`: low milk production.
- `watery_diarrhoea`: loose motions.
- `high_fever`: review the use of standalone `fever` as a trigger.

These are recommendations only. No extractor or contract change was made as part of R5.

## 8. Kannada data investigation and limitation

Kannada support remains an explicit data gap for this evaluation.

The Karnataka 2023 KCC CSV contained 85,120 records. No Kannada-script query text was found. Kannada appeared in answers, but Kannada answers do not establish that the original farmer query was in Kannada.

Within the 525 Animal/Avian records in that file:
- No Kannada-script queries were found.
- Eight Animal records had Kannada answers; most were generic information or contact responses.

The inspected KCC-Pairs Animal/Avian subset contained 552 records:
- 551 English queries.
- 1 Hinglish query.
- Six Karnataka records, all with English queries.

A separate Indic-KCC benchmark includes Kannada translations, but translated examples must not be represented as originally Kannada-authored farmer queries. They are not mixed into this evaluation.

No verified original Kannada livestock-health query set was found in the sources inspected. A future native-speaker Kannada test set should be collected and labelled separately. Elicited or translated examples must be explicitly identified as such.

## 9. Limitations

1. Only 156 of 261 records were eligible for the English extraction evaluation.
2. The eligible set contains very few positive symptom-code instances.
3. Most records outside the 50-record sample retain first-pass, assistant-assisted labels.
4. The adjudicated sample is small and has only one eligible positive code instance.
5. The source subset has no Karnataka records, so it does not directly represent the Mandya pilot.
6. Kannada query coverage is not established by Kannada answer text.
7. The extractor supports English only; no Hindi or Kannada performance is claimed.
8. The annotations are not clinical ground truth.
9. Phrase improvements have not been implemented or evaluated.

## 10. Reproducibility and artifacts

Evaluation scripts:
- `tools/evaluate_kcc.py` — preliminary evaluation.
- `tools/evaluate_kcc_validated.py` — validated evaluation.
- `tools/create_kcc_language_review.py` — language-review artifact generation.
- `tools/annotate_kcc.py` — annotation workflow.

Results:
- `results/kcc_extraction_results.json` — preliminary metrics.
- `results/kcc_extraction_results_validated.json` — validated metrics.
- `results/kcc_extraction_error_analysis.csv` — preliminary error analysis.
- `results/kcc_extraction_error_analysis_validated.csv` — validated error analysis.
- `results/kcc_interannotator_disagreements.csv` — field-level disagreements.
- `results/kcc_adjudicated_sample.csv` — adjudicated sample.
- `results/kcc_language_review_56.csv` — 56-record language review.
- `results/kcc_extractor_phrase_review.csv` — proposed phrase changes.

Raw source data and the full working annotation dataset are retained locally and excluded from Git. They are not included in the repository commit.

## 11. Conclusion and integration handoff

R5 has completed the KCC subset review, independent annotation comparison, team-policy adjudication, language normalization, validated evaluation, and error analysis.

The current extractor has limited recall on the reviewed English subset. The results identify phrase-coverage gaps and a generic-fever false positive that should be reviewed before any extractor update.

The extractor and shared contract remain unchanged. Kannada coverage remains an explicit future data-collection and evaluation task.

**Integration note:** the validated metrics and limitations should be retained when R5 is integrated. Do not describe the result as a clinically validated or multilingual benchmark.
