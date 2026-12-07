# R10 — JeevSanket Numbers and Claims Audit

## 1. Livestock population
- Mandya district cattle + buffalo population: 479,429 (2019 census).
- Provisional 40-village subset: 47,514.
- Source: Karnataka 2019 village livestock census dataset.
- Status: official historical population data; subset is not confirmed representative.
- Coordinates and LGD codes are missing in the cleaned village dataset.

## 2. Demand assumption
- 25% annual demand/visit assumption is a planning assumption.
- No verified veterinary institution treatment counts are available.
- It must not be described as measured or validated demand.

## 3. ROI and financial figures
- FEE = Rs 60, VISIT_PAY = Rs 75, LOSS_AVOIDED = Rs 200.
- VISIT_RATE = 0.25.
- These are configurable prototype assumptions, not verified market prices,
  actual union payments, or measured avoided losses.
- ROI outputs are estimates based on these assumptions and must retain their disclaimer.

## 4. Synthetic demo records
- Demo farmers, animals, cases, paravets, clinics, notifications and payouts
  are synthetic prototype records.
- Demo cases are not field observations or clinical validation evidence.
- Real-data mode uses official village population records but synthetic
  demo users, animals and cases.

## 5. Routing
- Route distances and savings must not be described as verified real road
  distances or measured field savings unless supported by actual routing data.
- Missing village coordinates prevent verified real-village routing.

## 6. Outbreak modelling
- Simulated outbreak clusters are test scenarios, not actual disease
  incidence, surveillance results, or outbreak predictions validated in Mandya.

## 7. KCC language/extraction evaluation
- Evaluation results apply only to the specific available sample and test set.
- The KCC sample is not a representative Mandya farmer survey.
- The reported extraction recall and language coverage must not be generalized
  to all Kannada/Hindi farmer speech.

## 8. Institutional data
- data/clean/vet_institutions_real.csv currently contains zero data rows.
- No verified clinic locations or institution-level treatment counts are available.
- Real mode must not populate simulated clinics as real institutions.

## 9. Claim wording
Use:
- "prototype", "simulated", "illustrative", "estimated", "provisional",
  "official 2019 population baseline" where appropriate.

Avoid unsupported claims of:
- field validation,
- verified 25% demand,
- actual farmer adoption,
- real institutional treatment coverage,
- live 1962 integration,
- real clinic routing,
- actual payouts,
- clinically validated triage accuracy.
