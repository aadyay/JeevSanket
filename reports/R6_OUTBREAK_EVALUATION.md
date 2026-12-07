# R6 — Outbreak Evaluation

## 1. Status

This is a synthetic software-rule evaluation using provisional real-world
population context and sourced disease evidence. It is not a field validation
or an estimate of real disease incidence in Mandya.

## 2. Input data and evidence

### Village population context
- Source: Diya's cleaned Mandya village census output.
- Census year: 2019.
- Records used: 40 villages with 40 unique IDs.
- Cattle: 39,108.
- Buffalo: 8,406.
- Combined cattle and buffalo: 47,514.
- Status: provisional top-40 subset, not a district-wide denominator.
- Coordinates: unavailable in the inspected records.

### Disease evidence register
File: `data/clean/disease_params.csv`

The inspected evidence includes:
- NADRES district alert messaging for FMD and LSD in Mandya (August 2026).
- BAHS 2025 national FMD and LSD figures for January–June 2024.

These sources have different geographic scopes and evidence types.
National counts are not treated as Mandya counts. District alert messaging
is not treated as confirmed incidence.

No verified Mandya attack rates, mortality rates or seasonality values
were available in the inspected evidence. These fields remain blank.

## 3. Existing detector

The evaluation uses the existing `app.outbreak.detect` implementation
without changing its rules.

- Rule version: `k5-v1`
- Detection window: 7 days
- Minimum reports: 2 case reports in the same village

## 4. Evaluation method

All case events are synthetic.

For each reporting-delay scenario (3, 7 and 14 days):
- 20 synthetic outbreak episodes are generated.
- Each episode contains two reports in one village.
- 15 episodes have report-onset gaps of 1–7 days.
- 5 episodes have an 8-day gap to test the detector window boundary.
- Both reports in an episode receive the same reporting delay.

Ten additional synthetic report pairs are constructed as non-outbreak
stress cases. They deliberately satisfy the detector's clustering rule.
They are not representative background data and cannot estimate a
real-world false-alarm rate.

The provisional population figures and disease evidence are context only.
They do not determine synthetic case counts or detector thresholds.

## 5. Results

| Reporting delay | Detected episodes | Detection rate | Median detection latency | Earlier than 14-day baseline |
|---|---:|---:|---:|---:|
| 3 days | 15/20 | 75% | 7 days | 11 days |
| 7 days | 15/20 | 75% | 11 days | 7 days |
| 14 days | 15/20 | 75% | 18 days | 0 days |

Detection rate remains 75% across scenarios because applying the same
delay to both reports does not change the gap between reports. The five
8-day-gap episodes remain outside the detector's 7-day window.

### Constructed background stress test

- Constructed non-outbreak report pairs: 10.
- Alerts generated from those pairs: 10.
- Synthetic test period: 1 month.
- Constructed alerts per simulated month: 10.

This is a software stress-test result only, not a measured false-alert rate.

## 6. Reproducibility

The evaluation script is:

`scripts/evaluate_outbreak_real.py`

Example command:

```bash
PYTHONPATH=. python scripts/evaluate_outbreak_real.py \
  --villages data/provisional/mandya_villages_top40_PROVISIONAL.csv \
  --output /tmp/outbreak_results_k12_recheck.json
```

The disease evidence file defaults to `data/clean/disease_params.csv`.
The output defaults to `results/outbreak_results_real.json`.

The village CSV must be supplied explicitly. The reproduced evaluation
used the repository-relative provisional file
`data/provisional/mandya_villages_top40_PROVISIONAL.csv`. The output was
written to `/tmp/outbreak_results_k12_recheck.json` to avoid overwriting
the existing result artifact.

## 7. Limitations and dependencies

1. The 40-village population subset is provisional and not district-wide.
2. Repeated village IDs and `admin_0` records in the source census still
   require the team's decision; they have not been silently aggregated
   or treated as separate verified villages here.
3. No verified Mandya disease attack rates, mortality rates or seasonal
   patterns were available in the inspected evidence.
4. No usable village coordinates were supplied in the inspected village
   records.
5. Veterinary institution data was empty in the inspected output.
6. All outbreak and background events are synthetic.
7. The population figures are contextual metadata only; this evaluation
   does not calculate population-adjusted incidence or validate outbreak
   performance on observed cases.

## 8. Test status

Existing outbreak tests:

`PYTHONPATH=. pytest -q tests/test_outbreak.py`

Result: 7 passed.

## 9. Interpretation

This evaluation checks the existing detector's behaviour under controlled
reporting-delay and window-boundary scenarios. It does not establish
real-world sensitivity, predictive accuracy, disease risk, or false-alarm
rates for Mandya.

Real-data validation requires approved village records, verified
epidemiological parameters and observed case/reporting data.
