# JeevSanket

JeevSanket is a voice-first livestock health helper prototype for dairy farmers. A farmer reports symptoms, confirms what was heard, and receives a conservative green/amber/red guidance result from a fixed checklist. Paravets receive cases, visits can be verified by the family, and animal records can be downloaded as a PDF. It is a prototype, not a diagnostic or insurance-claim service.

**Important labels:** demo mode uses simulated villages and records. Optional real-data mode loads official 2019 village population records, while demo users, animals and cases remain synthetic. No verified veterinary institution records are currently available. 1962/clinic messages and payouts are simulated. The vaccine schedule is a placeholder until the DAHD schedule is verified. Never use real farmer data in this demo.

## Run it in 5 steps (Windows and Mac)

1. Install Python 3.12. Open a terminal in this folder.
2. Create and activate a virtual environment:
   - Windows PowerShell: `py -3.12 -m venv .venv` then `.venv\\Scripts\\Activate.ps1`
   - macOS/Linux: `python3.12 -m venv .venv` then `source .venv/bin/activate`
3. Install packages: `python -m pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` (Windows: `copy .env.example .env`; macOS/Linux: `cp .env.example .env`), change `APP_SECRET` to a long random value, then start: `uvicorn app.main:app --reload`.
5. Open `http://127.0.0.1:8000/docs`. Health check: `http://127.0.0.1:8000/health`.

The database and demo data are created automatically on first start. Demo password for every role is `demo123`. Demo usernames: `u-f01` (farmer), `u-p01` (paravet), `u-union` (union). Login with the username and password.

## Test commands

With the server running in one terminal, run in another:

`python -m pytest -q tests/smoke_test.py tests/role_tests.py tests/test_database.py`

The smoke test follows the farmer-to-paravet-to-family-to-union flow. Role tests check that missing tokens and cross-role access are rejected.

## Golden path

1. Log in as a farmer.
2. Report “cow not eating since yesterday, milk is low”.
3. Review the heard symptoms and confirm them.
4. View the guidance level and next step.
5. Log in as the paravet, open the queue and acknowledge the case.
6. Mark the visit done.
7. Log in as the farmer and confirm whether the visit happened.
8. Log in as the union and approve the simulated payout.
9. Use the demo fast-forward endpoint for follow-up testing.
10. Seed a simulated outbreak cluster.
11. Open the animal history and download its PDF record.

## What is real vs simulated

| Feature | Prototype status |
|---|---|
| FastAPI endpoints, SQLite persistence, login and role checks | Implemented locally; demo accounts only |
| Symptom extraction and triage | Starter keyword/rule implementation; must be reviewed by Kavya and a licensed vet |
| Village population | Demo mode: simulated; real mode: provisional official 2019 census subset; coordinates missing |
| Routing, outbreak model and ROI | Prototype estimates/simulations; not field-validated |
| 1962/clinic notifications and payouts | Simulated; no external service is contacted |
| Vaccine schedule | Placeholder until DAHD schedule is verified |
| Photo upload | Authenticated upload and retrieval implemented; demo/test evidence only |
| Claim-ready PDF | Health-record PDF with required disclaimer; it is not an insurance claim |

## Known limits

This software does not diagnose, prescribe, or replace a veterinarian. Starter triage rules are not vet-reviewed. No real farmer data or external messaging is used. Pashu Aadhaar access is not connected. Routing/outbreak/ROI are placeholders. The vaccine schedule is not verified. The PDF is a health record only; insurer policy wording and veterinary documentation still apply.

## Team and ownership

- Aadya: backend core, database, auth, case flow, notifications, tests, PDF, integration.
- Diya: frontend screens and shared browser toolkit.
- Kavya: triage rules, extraction, routing, outbreak, ROI, photo and reminder intelligence.

Follow `CONTEXT.md` and `CONTRACT.md` before changing endpoint names or data fields. Do not edit another member's owned files. Commit working steps to your own branch; do not push directly to `main`.


## Data mode

Set `DATA_MODE=demo` (default) for the synthetic prototype dataset.
Set `DATA_MODE=real` to load the 40-row official 2019 village population subset.
Real mode still uses synthetic demo accounts, animals and cases. The current
veterinary institution dataset has zero records, so no clinics are seeded in
real mode. Real mode does not silently fall back to demo villages.

See `results/demand_check.md` and `results/numbers_audit.md` for data limitations
and the status of numerical assumptions.
