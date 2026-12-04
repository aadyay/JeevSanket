# JeevSanket — Master context

I am building a hackathon prototype called JeevSanket: a voice-first livestock health helper for dairy farmers in India.

Flow: a farmer speaks a problem. The system lists symptoms, the farmer confirms them, a FIXED rules checklist (never AI) sets green/amber/red, the paravet is alerted, the system follows up next day, and everything is saved against the animal's ear-tag ID (or a temporary TMP- ID if no tag). Families pay nothing; a milk union pays.

Stack: Python 3.12, FastAPI, plain sqlite3, plain HTML/CSS/JS served by FastAPI from /static. No React, no build step, no extra frontend server. Shared files: static/css/style.css and static/js/api.js. Interface look: simple and plain, a white background with blue and black text and icons only; green, amber and red are used only on the triage result and small status badges.

Hard rules: never diagnose or prescribe; never lower a triage level; label simulated parts (Pashu Aadhaar link, village data, missed call, payouts, 1962/clinic notifications) as 'simulated' in the UI; no real farmer data; secrets only in .env.

Contract: follow CONTRACT.md EXACTLY (field names, allowed values, endpoint paths, function names). If a contract change is needed, report it rather than changing it independently.

Output standard: complete files, exact run command, and a small test. Keep code simple and commented in plain English because the project must be explainable to judges.
