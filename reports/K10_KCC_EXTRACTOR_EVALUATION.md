# K10 — KCC Symptom Extractor Refinement and Evaluation

**Owner:** Kavya
**Project:** JeevSanket
**Branch:** `kavya/intelligence`
**Evaluation date:** 5 December 2026
**Status:** Phrase-level refinement and development-set evaluation completed; independent validation pending.

## 1. Objective and scope

K10 refines the existing English symptom extractor using error patterns identified during the R5 Kisan Call Centre (KCC) evaluation.

The objective was to improve recognition of explicitly reported symptom wording while retaining conservative extraction behaviour.

The extractor:
- Identifies supported symptom mentions from query text.
- Does not diagnose diseases or infer a disease from a symptom.
- Does not prescribe treatment or determine urgency.
- Does not infer symptoms that are not explicitly supported by the wording.

The work was limited to `app/extract.py` and its tests. No shared symptom-contract changes were made.

## 2. Dataset and evaluation method

K10 used the same reviewed KCC dataset and evaluation population as R5.

| Dataset detail | Records |
|---|---:|
| Total reviewed records | 261 |
| English records after language review | 205 |
| Eligible evaluation records | 156 |
| Excluded non-English records | 56 |
| Excluded unmapped symptom reports | 20 |
| Excluded unclear/other records | 29 |

The evaluator applies adjudicated labels to records in the 50-record sample and retains first-pass labels for the remaining records, subject to the language-review process.

Only English records with explicit symptom codes or clear symptom-related negatives were evaluated.

The evaluation is partially adjudicated. Remaining records retain first-pass, assistant-assisted annotations. The dataset is not a fully independently validated benchmark.

## 3. Extractor changes

The changes were based on specific error patterns observed in the R5 error analysis and reviewed annotations.

| Symptom code | Phrase-level refinement | Evidence and qualification |
|---|---|---|
| `not_eating` | Added `inappitance`, `inappetance`, `decrease appetite`, `decreased appetite`, `off feed`, `off-feed`, and the narrow phrase `offed and weakness` | Addresses reviewed wording patterns. The `offed and weakness` mapping is provisional because its supporting annotation was first-pass rather than independently adjudicated. |
| `milk_drop_or_blood` | Added `low milk production` | Matches an explicitly annotated low-milk-production query. |
| `watery_diarrhoea` | Added `loose motions` | Matches a reviewed query annotated with the diarrhoea code. |
| `staggering_or_poison` | Added specific herbicide-treated grass ingestion phrases | The adjudicated herbicide-exposure example supports a potential poisoning-exposure flag. This does not establish a diagnosis. |
| `high_fever` | Retained the specific phrase `high fever`; removed generic standalone `fever` | Prevents a disease name such as `ephemeral fever` from being incorrectly extracted as a high-fever symptom. This conservative choice means generic mentions of `fever` are not currently captured by this phrase rule. |

The herbicide-related phrase matching also has a negative test for a query explicitly denying ingestion. The test checks the actual phrase pattern and its negation rather than an unrelated wording variant.

No broad mapping was added for `herbicide`, `offed`, or generic disease names. This avoids treating every mention of a substance, illness, or ambiguous phrase as a confirmed symptom.

## 4. K10 evaluation results

The K10 evaluator produced the following results:

| Metric | Result |
|---|---:|
| Eligible evaluation records | 156 |
| True positives | 8 |
| False positives | 0 |
| False negatives | 0 |
| Precision | 1.0000 |
| Recall | 1.0000 |
| F1 | 1.0000 |
| Exact-match accuracy | 1.0000 |

### Positive-code coverage

The eight positive examples covered only five symptom codes:

| Symptom code | Gold examples |
|---|---:|
| `not_eating` | 4 |
| `mild_cough` | 1 |
| `milk_drop_or_blood` | 1 |
| `staggering_or_poison` | 1 |
| `watery_diarrhoea` | 1 |
| **Total** | **8** |

The other eligible records were negative examples. The small number of positive examples limits what can be concluded from the perfect aggregate metrics.

### Adjudicated and single-annotator subsets

| Subset | Eligible records | TP | FP | FN | F1 |
|---|---:|---:|---:|---:|---:|
| 50-record adjudicated sample | 23 | 1 | 0 | 0 | 1.0000 |
| Remaining single-annotator records | 133 | 7 | 0 | 0 | 1.0000 |

The adjudicated subset contains only one positive symptom-code example. Its perfect score is therefore not a robust standalone estimate of extractor performance.

## 5. Comparison with R5

The R5 validated baseline and K10 results are shown below.

| Metric | R5 baseline | K10 |
|---|---:|---:|
| Eligible records | 156 | 156 |
| True positives | 2 | 8 |
| False positives | 1 | 0 |
| False negatives | 6 | 0 |
| Precision | 0.6667 | 1.0000 |
| Recall | 0.2500 | 1.0000 |
| F1 | 0.3636 | 1.0000 |
| Exact-match accuracy | 0.9551 | 1.0000 |

These figures describe performance on the same reviewed evaluation population. K10 phrase changes were made after examining errors from that population. Therefore, this comparison is a development-set refinement result, not an independent test of generalisation.

The improvement should not be interpreted as evidence of 100% real-world accuracy.

## 6. Interpretation and limitations

The K10 result indicates that the targeted phrase additions resolve the eight positive examples represented in this evaluation set without introducing false positives in the 156 eligible records.

However:

1. **Development-set tuning:** The phrase changes were informed by errors in the same reviewed dataset used for evaluation. The K10 metrics are not an independent holdout result.
2. **Small positive sample:** Only eight positive code instances were evaluated, distributed across five symptom codes.
3. **Annotation limitations:** The full dataset is not independently annotated. Remaining records retain first-pass, assistant-assisted annotations.
4. **Language coverage:** Only English extraction was evaluated. No Hindi, Romanized Hindi, mixed-language, or Kannada performance is claimed.
5. **Phrase coverage:** The evaluation does not establish that all possible farmer wording, spelling variations, dialects, or misspellings are recognised.
6. **Provisional mapping:** The narrow `offed and weakness` phrase is based on a first-pass annotation and requires further linguistic review.
7. **Fever handling:** Removing generic `fever` avoids a known false-positive pattern but leaves generic fever mentions outside the current high-fever phrase rule.

These results do not establish clinical correctness, diagnostic accuracy, or real-world field performance.

## 7. Reproducibility and preserved artifacts

K10 uses a separate evaluator and separate output files so that the R5 baseline remains unchanged.

| Artifact | Purpose |
|---|---|
| `tools/evaluate_kcc_k10.py` | K10-specific evaluation script |
| `results/k10_kcc_extraction_results.json` | Saved K10 metrics and evaluation metadata |
| `results/k10_kcc_extraction_error_analysis.csv` | K10 error-analysis output |
| `app/extract.py` | Refined symptom extractor |
| `tests/test_extract.py` | Extractor tests, including targeted phrase and negation cases |

The evaluator requires the local KCC input datasets used by R5. These files are excluded from Git by the existing `.gitignore` rule `data/clean/kcc_*` and should not be committed merely to make the evaluation reproducible.

The original R5 evaluator, R5 outputs, and R5 report are retained separately and are not overwritten by K10.

## 8. Recommended next steps

1. Obtain independent review of the provisional `offed and weakness` mapping.
2. Review whether generic `fever` should map to an existing contract code, with explicit safeguards against disease-name false positives.
3. Build a separate holdout evaluation set that is not used to select or refine phrases.
4. Expand positive examples across symptom codes, spelling variations, animal types, and real farmer language.
5. Add verified Hindi and Kannada test data before making claims about those languages.
6. Re-run the full project test suite before integration and record the final test result.

## 9. Conclusion

K10 improves extraction on the reviewed R5 development set through targeted phrase-level changes. The saved evaluation reports eight true positives, no false positives, and no false negatives across 156 eligible records.

This is a promising development result, but it is not an independently validated performance benchmark. Further annotation review, broader language coverage, and a separate holdout evaluation are required before making stronger claims about extractor reliability.

## 10. Project test-suite verification

The full project test suite was run after the K10 extractor changes.

**Command:** `python -m pytest`

**Environment:** Python 3.13.5, pytest 8.3.4, macOS.

| Result | Count |
|---|---:|
| Tests collected | 38 |
| Passed | 38 |
| Failed | 0 |
| Warnings | 4 |
| Runtime | 2.67 seconds |

The four warnings are deprecations involving:
- Starlette/AnyIO `BlockingPortal` alias.
- ReportLab `ast.NameConstant`.
- FastAPI `on_event` startup handling.

These warnings did not cause test failures.

This test run verifies the current project's automated tests. It does not constitute independent validation of KCC annotations or real-world extractor performance.
