# 🐄 JeevSanket
### Voice-First Livestock Health Support Platform

JeevSanket is a voice-first livestock health support platform designed to help dairy farmers report animal health concerns, receive preliminary guidance, connect with local paravets, and maintain digital animal health records.

In rural communities, delayed veterinary assistance can lead to reduced milk production, financial losses, and difficulties maintaining animal health records. JeevSanket aims to address these challenges by bringing together AI-assisted symptom identification, rule-based health triage, paravet coordination, and livestock health monitoring.

The platform follows a simple approach: **make livestock health support more accessible, timely, and organised for rural dairy farmers.**

---

## 🌾 Problem Statement

A sick animal can directly affect a rural household's livelihood. However, farmers often face challenges such as:

- Limited access to nearby veterinary professionals.
- Difficulty communicating animal symptoms, particularly through text-based applications.
- Delayed veterinary intervention and reduced milk production.
- Lack of early identification of similar illnesses across nearby villages.
- Incomplete animal health records, which can create difficulties during insurance-related processes.

JeevSanket aims to connect farmers, paravets, veterinary teams, and milk unions through a unified platform.

## 💡 Our Solution

JeevSanket provides three connected interfaces for different stakeholders:

- **Farmers:** Report symptoms, confirm detected information, view health guidance, and access animal records.
- **Paravets:** Receive reported cases, acknowledge them, and manage follow-up visits.
- **Milk Unions:** Monitor livestock health information and explore the proposed financial model through a dedicated dashboard.

The proposed system is designed to support reporting through missed calls and WhatsApp voice messages in local languages. These communication integrations are part of the future development roadmap.

---

## ✨ Key Features

### 1. Voice-First Farmer Interface
- Report animal health concerns using voice or text.
- Browser-based speech recognition and speech synthesis.
- English, Hindi, and Kannada language options.
- Review and confirm detected symptoms.
- Access preliminary health guidance and animal records.

### 2. AI-Assisted Symptom Identification
- Extracts symptoms from reported text and supported speech input.
- Identifies relevant symptom phrases.
- Presents detected symptoms for farmer confirmation.
- Uses predefined rules for urgency classification.

### 3. Rule-Based Health Triage

JeevSanket classifies reported cases into three urgency levels using a predefined rules engine.

| Level | Classification | Recommended Action |
|---|---|---|
| 🟢 Green | Watch | Monitor the animal and follow the provided guidance. |
| 🟠 Amber | Call a Paravet Today | Arrange a paravet consultation or visit. |
| 🔴 Red | Emergency | Seek urgent veterinary attention. |

AI-assisted processing helps understand the farmer's report, while fixed rules determine the urgency level.

The system does not independently diagnose diseases or prescribe medicines.

### 4. Paravet Coordination
- Dedicated paravet dashboard.
- Centralised reported-case queue.
- Case acknowledgement.
- Visit completion workflow.
- Farmer-side visit verification.

### 5. Digital Animal Health Records
- Maintain animal health histories.
- Store reported symptoms and case information.
- Generate downloadable PDF health records.
- Designed for future integration with Pashu Aadhaar ear-tag identification.

### 6. Milk Union Dashboard
- Monitor reported livestock health cases.
- Access livestock-related information.
- Explore the proposed financial sustainability model.
- ROI calculator for understanding potential economic impact.

### 7. Outbreak Monitoring and Follow-ups
- Prototype outbreak-cluster simulation.
- Follow-up workflow testing.
- Proposed village-level early-warning capabilities.
- Future vaccination and breeding reminders.

---

## 🔄 How It Works

The proposed workflow connects an individual farmer's report to veterinary follow-up.

1. **Report:** The farmer reports an animal's symptoms through voice or text.
2. **Extract:** The system identifies symptoms from the report.
3. **Confirm:** The farmer reviews and confirms the detected symptoms.
4. **Triage:** The rules engine classifies the case as Green, Amber, or Red.
5. **Coordinate:** The case becomes available in the paravet dashboard.
6. **Follow Up:** The paravet acknowledges the case and records the visit.
7. **Verify:** The farmer can confirm whether the visit took place.
8. **Record:** The animal's health information is maintained as a digital record.

---

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming and application logic |
| FastAPI | REST APIs and application workflows |
| HTML | Frontend structure |
| CSS | Interface styling |
| JavaScript | Frontend interactions |
| SQLite | Database and persistent records |
| Web Speech API | Browser-based speech recognition and synthesis |
| Symptom Extraction | Identifying reported symptoms |
| Rule-Based Engine | Green, Amber, and Red triage |
| bcrypt | Password hashing |
| Token-Based Authentication | User authentication and access control |
| Pytest | Automated testing |
| Git & GitHub | Version control and collaboration |
| Render | Application deployment |

---

## 📊 Data Sources

The project uses a combination of reference datasets, predefined symptom phrases, and synthetic demonstration records.

- **2019 official village-level data:** A 40-village subset used for geographical and livestock-related analysis. The current local prototype's real-data mode loads a provisional village population subset.
- **Kisan Call Centre (KCC) records:** Used to explore livestock-related queries and symptom patterns.
- **Synthetic records:** Demo farmers, animals, villages, and cases used to demonstrate application workflows.
- **Predefined symptom phrases:** Used to test symptom extraction and triage behaviour.

The current prototype does not connect to the official Pashu Aadhaar database.

---

## 🚀 Getting Started

### Prerequisites

- Python 3.12
- Git
- Windows, macOS, or Linux

### 1. Clone the Repository

```bash
git clone https://github.com/aadyay/JeevSanket.git
cd JeevSanket
```

### 2. Create a Virtual Environment

**Windows PowerShell:**

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS/Linux:**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file.

**Windows:**

```powershell
copy .env.example .env
```

**macOS/Linux:**

```bash
cp .env.example .env
```

Update `APP_SECRET` in the `.env` file with a long, random secret value.

### 5. Start the Application

```bash
uvicorn app.main:app --reload
```

The application will be available at:

| Service | URL |
|---|---|
| Backend | `http://127.0.0.1:8000` |
| API Documentation | `http://127.0.0.1:8000/docs` |
| Health Check | `http://127.0.0.1:8000/health` |

The database and demo records are created automatically on first start.

---

## 🔑 Demo Credentials

The following accounts can be used to explore the different role-based interfaces.

**Password for all accounts:** `demo123`

| Role | Username | Password |
|---|---|---|
| Farmer | `u-f01` | `demo123` |
| Paravet | `u-p01` | `demo123` |
| Milk Union | `u-union` | `demo123` |

Each account provides access to its respective dashboard and workflows.

> These are demonstration credentials. Do not enter real farmer, animal, or personal information.

---

## 🧪 Testing

With the application running, open another terminal and execute:

```bash
python -m pytest -q tests/smoke_test.py tests/role_tests.py tests/test_database.py
```

The automated tests cover:

- Farmer-to-paravet-to-family-to-union workflow.
- Authentication and role-based access.
- Rejection of missing authentication tokens.
- Prevention of unauthorised cross-role access.
- Database functionality.

---

## 🎯 Explore the Prototype

The following sequence demonstrates the primary application workflow.

1. Log in using the farmer account (`u-f01`).
2. Select an animal and report a symptom, for example:  
   `Cow not eating since yesterday, milk production is low.`
3. Review the symptoms identified by the system.
4. Confirm the symptoms and view the triage result.
5. Log out and log in as the paravet (`u-p01`).
6. Open the case queue and acknowledge the reported case.
7. Mark the visit as completed.
8. Log back in as the farmer and verify the visit.
9. Log in as the milk union (`u-union`).
10. Explore the dashboard and simulated payout workflow.
11. Test follow-ups, outbreak-cluster simulation, and downloadable animal health records where available.

---

## 📌 Implementation Status

JeevSanket is a working prototype demonstrating its core application workflows. Some proposed integrations and field-level capabilities are still under development.

| Component | Current Status |
|---|---|
| Farmer, paravet, and union interfaces | Implemented |
| FastAPI backend and SQLite persistence | Implemented |
| Authentication and role-based access | Implemented |
| Text-based symptom extraction | Starter keyword/rule implementation |
| Browser-based voice interaction | Implemented for supported phrases |
| Green, Amber, and Red triage | Prototype rules; not yet veterinary-validated |
| Paravet case queue and visit workflow | Implemented |
| Farmer-side visit verification | Implemented |
| Animal health record PDF | Implemented |
| Milk union dashboard and ROI calculator | Prototype |
| Outbreak detection | Simulated prototype |
| Paravet routing | Prototype estimates/simulations |
| Village-level real-data mode | Provisional 2019 data subset |
| WhatsApp voice and text integration | Planned |
| Toll-free missed-call and automated callback | Planned |
| Official Pashu Aadhaar integration | Planned |
| Live veterinary institution integration | Planned |
| Automated vaccination reminders | Placeholder; schedule requires verification |
| External clinic notifications and payouts | Simulated |

### Data Modes

The application supports two data modes.

**Demo Mode (Default)**

```env
DATA_MODE=demo
```

Uses synthetic villages, farmers, animals, and cases for testing and demonstrations.

**Real-Data Mode**

```env
DATA_MODE=real
```

Loads the provisional 40-row official 2019 village population subset.

Important notes:

- Demo accounts, animals, and cases remain synthetic in real-data mode.
- The current veterinary institution dataset contains zero records.
- Real mode does not silently fall back to demo villages.
- Village coordinates are currently missing.

For further details, refer to:

- `results/demand_check.md`
- `results/numbers_audit.md`

---

## 💰 Business Model and Scalability

JeevSanket follows a proposed **B2B2C business model**.

- Farmers use the service free of cost.
- District milk unions pay an estimated ₹60 per enrolled animal per year.
- Paravets receive a proposed payment of ₹75 per completed visit.

Milk unions benefit from healthier livestock, improved reporting, potentially reduced milk-production losses, and better coordination of veterinary services.

### Illustrative Financial Model

| Metric | Projection |
|---|---:|
| Enrolled animals | 20,000 |
| Annual subscription per animal | ₹60 |
| Estimated annual revenue | ₹12 lakh |
| Potential milk and health losses avoided | ₹40 lakh |
| Estimated potential value protected per subscription investment | 3.3× |

These figures are business-plan projections, not verified financial outcomes.

### Proposed Scaling Roadmap 💡

1. Begin with a 90-day pilot involving one district milk union, approximately 20,000 animals, and a veterinary partner.
2. Evaluate reporting accuracy, triage reliability, response times, farmer adoption, and actual financial impact.
3. Expand towards one lakh enrolled animals.
4. Introduce WhatsApp reporting, toll-free callback services, SMS alerts, and offline-friendly access.
5. Establish partnerships with veterinary institutions, livestock insurers, and dairy organisations.

---

### Development Guidelines

Before modifying the project, refer to:

- `CONTEXT.md`
- `CONTRACT.md`

These documents define shared project context and development contracts.

To maintain team ownership and avoid integration conflicts:

- Work on your own assigned files.
- Do not modify another member's owned files without coordination.
- Commit working changes to your own branch.
- Do not push directly to `main`.

---

## 🌱 Our Vision

JeevSanket aims to make livestock healthcare more accessible, timely, and organised for rural dairy communities.

By bringing together voice-first reporting, AI-assisted symptom understanding, safe rule-based triage, local veterinary coordination, and digital animal health histories, we want to build a system where a farmer's distance from a veterinary clinic does not mean a delay in seeking help.

**A healthier animal means a more secure livelihood for the family that depends on it.**

---

*Built with the vision of making livestock healthcare accessible to every dairy farmer.*
