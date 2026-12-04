# JeevSanket shared contract — version 1

## Data objects
All keys use snake_case. IDs are text. Dates are ISO text in UTC.

- village: `village_id`, `name`, `lat`, `lon`
- user: `user_id`, `role` (`farmer`, `paravet`, `union`), `name`, `phone`, `village_id`
- animal: `animal_id` (tag such as TAG001 or TMP-xxxx), `id_type` (`tag`, `temporary`), `nickname`, `species` (`cow`, `buffalo`), `owner_user_id`, `village_id`
- case: `case_id`, `animal_id`, `village_id`, `symptoms` (codes), `modifiers` (codes), `confidence` (0–1), `confirmed`, `level` (`green`, `amber`, `red`), `urgent`, `reasons`, `message`, `status`, `created_at`
- event: `event_id`, `animal_id`, `case_id` (may be empty), `type`, `detail`, `photo_path` (may be empty), `created_at`
- notification: `notification_id`, `to_user_id`, `case_id`, `message`, `channel` (`in_app`, `whatsapp_sim`, `sms_sim`), `status` (`sent`, `delivered`, `acknowledged`), `created_at`, `acknowledged_at`
- payout: `payout_id`, `case_id`, `paravet_id`, `amount` (75), `status`, `created_at`
- alert: `alert_id`, `cluster`, `village_ids`, `case_ids`, `first_case_at`, `fired_at`
- reminder: `reminder_id`, `animal_id`, `kind` (`followup`, `vaccine`, `claim_deadline`), `due_at`, `status` (`due`, `sent`, `done`)

## Allowed values
- Case status: `draft`, `open`, `acknowledged`, `visited`, `needs_vet`, `needs_transport`, `closed`
- Event type: `case`, `followup`, `visit_done`, `family_confirmed`, `photo`, `vaccine_due`, `vaccine_done`, `note`, `serious`
- Payout status: `pending_family_confirmation`, `pending_union_approval`, `approved`, `paid_simulated`, `flagged`
- Red symptoms: `cannot_stand`, `trouble_breathing`, `heavy_bleeding`, `bloated_belly`, `calving_stuck`, `staggering_or_poison`
- Amber symptoms: `high_fever`, `not_eating`, `milk_drop_or_blood`, `hot_swollen_udder`, `watery_diarrhoea`, `mouth_foot_sores`, `discharge_after_calving`
- Green symptoms: `mild_limp`, `dull_but_eating`, `mild_cough`
- Modifiers: `recently_calved`, `pregnant`, `young_calf`, `getting_worse`

## Shared Python functions (Kavya owns implementations)
- `extract.extract_symptoms(text, language)` → symptoms, modifiers, confidence
- `rules.triage(symptoms, modifiers, confidence, days_unwell)` → level, urgent, reasons, rule_version
- `routing.order_queue(cases, start)` → items (case_id, order, leg_km), total_km, baseline_km
- `outbreak.detect(events, now)` → alerts; `outbreak.simulate(seed, reporting_delay_days)` → benchmark results
- `roi.compute(animals, loss_avoided, fee, visit_rate, visit_pay)` → money numbers

Aadya owns `config.py`: fee=60, visit_pay=75, loss_avoided=200, visit_rate=0.25. `db.now()` is the only project clock.

## Endpoints
Everything except `/login` and `/health` requires a bearer token.

### Aadya backend
- `POST /login`, `GET /me`, `GET /villages`, `POST /intake`, `POST /cases/{id}/confirm`, `GET /cases/{id}`
- `POST /animals`, `GET /animals/{id}`, `POST /animals/{id}/link-tag`
- `POST /cases/{id}/family-confirm`, `GET /paravet/queue`
- `POST /cases/{id}/acknowledge`, `POST /cases/{id}/visit-done`, `POST /cases/{id}/needs-vet`, `POST /cases/{id}/needs-transport`
- `GET /notifications`, `POST /notifications/{id}/ack`, `GET /health`
- A7: `GET /animals/{id}/history`, `GET /animals/{id}/claim-pdf`

### Kavya-owned endpoints (mocked by A1 until her modules are merged)
- `GET /union/cases`, `GET /union/alerts`, `GET /union/payouts`, `POST /union/payouts/{id}/approve`
- `GET /union/roi`, `GET /union/benchmarks`, `POST /demo/seed-outbreak`, `POST /cases/{id}/photo`
- `GET /me/reminders`, `POST /demo/fastforward`, `POST /demo/reset`

## Key response shapes
- `POST /intake`: `case_id`, `symptoms`, `heard_text`, `modifiers`, `confidence`, `confirmed` (false). No triage before confirmation.
- `POST /cases/{id}/confirm`: input final symptoms/modifiers; output `case_id`, `level`, `urgent`, `reasons`, `message`, `next` (`paravet`, `1962`, `watch`), `ask_again` (true if confidence < 0.6).
- `GET /paravet/queue`: `items` (each includes `order`, `case_id`, `animal_id`, `level`, `urgent`, `heard_text`, `village` with `name`, `lat`, `lon`, and `leg_km`), `total_km`, `baseline_km`.
- Errors use a `detail` string with status 400, 401, 403, 404 or 409.
- Every user-facing reply message ends with: `This is guidance, not a diagnosis.`
