# K11 — Language Evidence and Validation Audit

## 1. Objective

K11 audits the language evidence available for JeevSanket's KCC livestock-health data. It focuses on:

- Reproducibility of the 50-record inter-annotator language agreement.
- The manually reviewed 56-record Romanized-Hindi candidate set.
- Kannada-script evidence in the Karnataka 2023 KCC dataset.
- Kannada-script evidence in the KCC-Pairs Animal/Avian subset.
- The limits of the language coverage that can currently be claimed.

This is a data and evidence audit. It does not add Hindi or Kannada extractor support and does not change the shared symptom contract.

## 2. Inter-annotator language agreement

The original 50-record annotation files and original annotation fields were preserved unchanged.

### 2.1 Raw-label calculation

Using the original language labels exactly as recorded:

| Metric | Result |
|---|---:|
| Records | 50 |
| Exact agreements | 37 |
| Exact disagreements | 13 |
| Exact agreement | 74.0% |
| Expected agreement | 59.6% |
| Cohen's kappa | 0.4253 |

This reproduces the original R5 report's rounded values.

### 2.2 Normalized-label calculation

The original labels contain category-name and formatting variants. For a second, explicitly documented calculation, labels were mapped to canonical categories:

| Original label | Normalized label |
|---|---|
| English | English |
| Hindi (Devanagari) | Hindi (Devanagari) |
| Hindi (Devanagari represented as HTML numeric entities) | Hindi (Devanagari) |
| Romanized Hindi | Romanized Hindi |
| Hindi (Romanized) | Romanized Hindi |
| Hindi (Romanized; mixed with English) | Mixed Hindi-English |

The mapping is applied only during the calculation. It does not overwrite either annotator's original labels.

| Metric | Result |
|---|---:|
| Records | 50 |
| Normalized agreements | 48 |
| Normalized disagreements | 2 |
| Normalized agreement | 96.0% |
| Expected agreement | 59.6% |
| Normalized Cohen's kappa | 0.9010 |

The two remaining normalized disagreements are both cases where annotator 1 selected Romanized Hindi and annotator 2 selected Mixed Hindi-English.

The difference between raw and normalized agreement demonstrates that literal category naming and formatting differences materially affected the raw exact-match statistic. The normalized result should be reported alongside, not instead of, the raw result.

The normalized calculation is an analytical recoding of the existing sample, not a new independent annotation exercise. The sample remains limited to 50 records.

## 3. Manually reviewed 56-record language set

The existing language-review file contains 56 manually reviewed candidate records.

| Proposed language label | Records |
|---|---:|
| Romanized Hindi | 44 |
| Mixed Hindi-English | 11 |
| English | 1 |
| **Total** | **56** |

Audit checks:

- Duplicate record IDs: 0
- Missing proposed labels: 0
- Missing review notes: 0

The original labels in this candidate file were all recorded as Romanized Hindi. The proposed labels are a manual review of those candidates.

This file is not the output of an automated language detector and does not establish independent native-speaker validation. It should be treated as a manually curated review artifact.

## 4. Language distribution in the R5 evaluation set

The R5 report's canonical language distribution across the 261 reviewed animal-health records is:

| Language | Records |
|---|---:|
| English | 205 |
| Romanized Hindi | 46 |
| Mixed Hindi-English | 9 |
| Hindi (Devanagari) | 1 |
| **Total** | **261** |

Only the 205 English records were considered for English extractor evaluation. No Hindi or Kannada extractor performance is claimed.

## 5. Kannada evidence audit

Kannada script was checked directly in query and answer fields. Kannada-script answers are not treated as evidence that the original farmer query was authored in Kannada.

### 5.1 Karnataka 2023 KCC CSV

Source: `data/raw/kcc/kcc_karnataka_2023.csv`

| Measure | Records |
|---|---:|
| Total records | 85,120 |
| Kannada-script queries | 0 |
| Kannada-script answers | 47,681 |

Kannada-script answers within the exact categories:

| Category | Kannada-script answers | Districts represented |
|---|---:|---:|
| Animal | 8 | 7 |
| Avian | 269 | 26 |

None of these Animal or Avian records with Kannada-script answers had Kannada-script query text.

The eight Animal records reproduce the earlier R5 figure. The broader combined Animal/Avian answer count is 277, comprising eight Animal and 269 Avian records. These categories must be reported separately.

### 5.2 KCC-Pairs Animal/Avian subset

Source: `data/raw/kcc/kcc_pairs_dev.jsonl`

The exact Animal/Avian subset contains 552 records:

| Category | Records |
|---|---:|
| Animal | 534 |
| Avian | 18 |
| **Total** | **552** |

Query-language metadata:

| Query language | Records |
|---|---:|
| English (`en`) | 551 |
| Hinglish (`hinglish`) | 1 |

Additional checks:

- Karnataka records: 6
- Kannada-script queries in the subset: 0
- Kannada-script answers in the subset: 0
- Kannada-script queries among the six Karnataka records: 0

All six Karnataka records in this subset have English query-language metadata.

The full KCC-Pairs development file contains Kannada-script answers outside this Animal/Avian subset. Those records do not establish Kannada livestock-health query coverage.

## 6. Kannada coverage conclusion

No verified original Kannada livestock-health query set was identified in the inspected sources.

The Karnataka 2023 CSV contains Kannada-script answers, including eight Animal and 269 Avian records, but no Kannada-script queries. The KCC-Pairs Animal/Avian subset contains no Kannada-script queries or answers, and its six Karnataka records have English query-language metadata.

Therefore:

- Kannada answer text must not be presented as Kannada farmer-query coverage.
- Kannada translation benchmarks must not be presented as original Kannada-authored farmer queries.
- No Kannada extractor performance claim is supported by this evidence.
- A future Kannada evaluation set should be collected and reviewed separately by competent Kannada speakers.
- Elicited, translated, and naturally occurring farmer queries should be identified separately in that future dataset.

## 7. Scope and limitations

1. The inter-annotator sample contains 50 records and is not a large-scale reliability study.
2. The normalized agreement result depends on the explicit category mapping documented in this report.
3. The 56-record language review is manually curated and is not an automated detector evaluation.
4. Script detection identifies Kannada Unicode characters; it does not establish the language or authorship of a complete message.
5. Kannada-script answers do not establish Kannada-script queries.
6. The inspected sources do not establish a representative Kannada livestock-health query benchmark.
7. The extractor remains English-only for the evaluated task. No Hindi or Kannada extraction performance is claimed.
8. This audit does not establish clinical ground truth or validate disease diagnosis.

## 8. Reproducibility

Run from the repository root:

```bash
python tools/audit_k11_language_evidence.py
```

## 9. Deliverables

- `tools/audit_k11_language_evidence.py` — reproducible audit script.
- `results/k11_language_evidence_audit.json` — aggregate audit output.
- `reports/K11_LANGUAGE_VALIDATION.md` — findings, methodology, and limitations.

No extractor or shared contract changes were made as part of K11.
