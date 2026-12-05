# R7 — Mandya Routing Evaluation

## Status

Synthetic routing evaluation completed. Real Mandya routing benchmark is
blocked pending verified village coordinates and veterinary institution data.

## Data availability

- Village records inspected: 40
- Village records with usable coordinates: 0
- Expected veterinary institution file (`data/clean/vet_institutions_real.csv`): missing; no verified institution records available.
- Village population records are provisional and are not used as real route
  locations.
- No missing coordinates or institution locations have been invented.

## Routing method

- Great-circle distance is calculated using the Haversine formula.
- Estimated road distance = straight-line distance × 1.3.
- The 1.3 multiplier is a heuristic approximation, not a road-network result.
- Cases marked `urgent=True` or with level `red` are prioritised first, followed by amber cases, then remaining cases.
- Nearest-next distance is used as a tie-breaker within urgency levels.
- Original input order breaks distance ties deterministically.

## Synthetic benchmark

The benchmark uses 12 synthetic cases and synthetic coordinates.
These are not actual Mandya village locations or field cases.

| Metric | Result |
|---|---:|
| Synthetic cases | 12 |
| Red-first priority verified | Yes |
| Original-order estimated distance | 41.03 km |
| Priority-route estimated distance | 40.38 km |
| Estimated distance difference | 0.65 km |

The distance difference is specific to this synthetic test dataset. It is
not evidence of real-world travel-time or distance savings in Mandya.

## Validation

- Routing tests: 7 passed
- Full project test suite: 38 passed
- Test run produced 4 deprecation warnings from dependencies and FastAPI.

## Limitations and next steps

A real Mandya routing benchmark cannot yet be reported because the available
40 provisional village records have no coordinates and the expected local
veterinary institution file (`data/clean/vet_institutions_real.csv`) is missing.

R7 requires verified village coordinates and veterinary institution
locations before real route distances or field performance can be evaluated.

No actual road-network routing service was used.
