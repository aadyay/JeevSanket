import csv
import json
import shutil
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data/clean/kcc_review_candidates_2023.csv"
BACKUP_PATH = CSV_PATH.with_suffix(".csv.bak")

SYMPTOMS = [
    "cannot_stand", "trouble_breathing", "heavy_bleeding",
    "bloated_belly", "calving_stuck", "staggering_or_poison",
    "high_fever", "not_eating", "milk_drop_or_blood",
    "hot_swollen_udder", "watery_diarrhoea", "mouth_foot_sores",
    "discharge_after_calving", "mild_limp", "dull_but_eating",
    "mild_cough",
]

MODIFIERS = [
    "recently_calved", "pregnant", "young_calf", "getting_worse",
]

HTML = r"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KCC Annotation Tool</title>
<style>
body {font-family:Arial,sans-serif;max-width:850px;margin:35px auto;padding:0 18px;background:#f7f7f7;color:#222}
main {background:white;padding:25px;border-radius:14px;box-shadow:0 2px 12px #ddd}
h2 {margin-top:0}
.muted {color:#666;font-size:14px}
.query {background:#f1f3f5;padding:16px;border-radius:9px;white-space:pre-wrap;line-height:1.5;margin:12px 0}
.section {border-top:1px solid #ddd;padding-top:16px;margin-top:18px}
label {display:block;margin:10px 0}
select,textarea {padding:10px;width:100%;box-sizing:border-box;border:1px solid #bbb;border-radius:7px;font-size:15px}
textarea {min-height:100px}
.checks {display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:4px}
.checks label {font-size:14px}
button {padding:12px 18px;border:0;border-radius:8px;cursor:pointer;font-size:15px;margin:8px 8px 0 0}
.save {background:#176b45;color:white}
.skip {background:#e8e8e8}
#status {margin-top:15px;color:#555}
</style>
</head>
<body>
<main>
<h2>KCC Query Annotation</h2>
<div id="progress" class="muted">Loading records...</div>
<div id="record"></div>
<div id="status"></div>
</main>
<script>
const symptoms = [
"cannot_stand","trouble_breathing","heavy_bleeding","bloated_belly",
"calving_stuck","staggering_or_poison","high_fever","not_eating",
"milk_drop_or_blood","hot_swollen_udder","watery_diarrhoea",
"mouth_foot_sores","discharge_after_calving","mild_limp",
"dull_but_eating","mild_cough"
];
const modifiers = ["recently_calved","pregnant","young_calf","getting_worse"];
let records = [];
let skipped = new Set();
let current = null;

const el = id => document.getElementById(id);

function addOptions(id, values, placeholder) {
    return `<select id="${id}">
      <option value="">${placeholder}</option>
      ${values.map(v => `<option>${v}</option>`).join("")}
    </select>`;
}

function checks(id, values) {
    return `<div class="checks">${values.map(v =>
      `<label><input type="checkbox" name="${id}" value="${v}"> ${v}</label>`
    ).join("")}</div>`;
}

function showNext() {
    current = records.find(r =>
        !r.privacy_review && !skipped.has(r.record_id)
    );

    const completed = records.filter(r => r.privacy_review === "yes").length;
    el("progress").textContent =
        `${completed} of ${records.length} fully reviewed | ${records.length-completed} remaining`;

    if (!current) {
        el("record").innerHTML =
          `<h3>All available records reviewed or skipped!</h3>
           <p>Fully reviewed: ${completed}</p>
           <p>Skipped for privacy review: ${skipped.size}</p>
           <p>You can close this tab and stop the server with Ctrl+C in your terminal.</p>`;
        return;
    }

    el("record").innerHTML = `
      <p class="muted">Record: ${current.record_id} | District: ${current.source_district}</p>
      <p class="muted">Query type: ${current.source_query_type}</p>

      <h3>Farmer query</h3>
      <p class="muted">Check for names, phone numbers, addresses or other identifying details.
      Redact them in the text below before marking privacy review complete.</p>
      <textarea id="query"></textarea>

      <div class="section">
        <b>1. Privacy review</b>
        ${addOptions("privacy",["yes"],"Choose after checking/redacting personal information")}
      </div>

      <div class="section">
        <b>2. Is this related to animal health?</b>
        ${addOptions("health",["yes","no","uncertain"],"Choose one")}
      </div>

      <div class="section">
        <b>3. Does it describe symptoms?</b>
        ${addOptions("symptom",["yes","no","uncertain"],"Choose one")}
      </div>

      <div class="section">
        <b>4. Language</b>
        ${addOptions("language",["English","Kannada","Other","Uncertain"],"Choose one")}
      </div>

      <div class="section">
        <b>5. Actual symptoms mentioned</b>
        <p class="muted">Select only symptoms explicitly described. Do not diagnose.</p>
        ${checks("gold_symptoms",symptoms)}
      </div>

      <div class="section">
        <b>6. Modifiers mentioned</b>
        ${checks("gold_modifiers",modifiers)}
      </div>

      <div class="section">
        <b>7. Review notes (optional)</b>
        <textarea id="notes" placeholder="Explain uncertainty or special cases..."></textarea>
      </div>

      <button class="save" onclick="saveRecord()">Save & Next</button>
      <button class="skip" onclick="skipRecord()">Skip for now</button>
    `;

    el("query").value = current.query_text_redacted || "";
    el("status").textContent = "";
}

function selected(name) {
    return [...document.querySelectorAll(`input[name="${name}"]:checked`)]
        .map(x => x.value).join(";");
}

async function saveRecord() {
    const privacy = el("privacy").value;
    const health = el("health").value;
    const symptom = el("symptom").value;
    const language = el("language").value;

    if (!privacy || !health || !symptom || !language) {
        el("status").textContent = "Please complete privacy, health, symptom and language fields.";
        return;
    }

    const data = {
        record_id: current.record_id,
        query_text_redacted: el("query").value,
        privacy_review: privacy,
        animal_health_relevant: health,
        symptom_related: symptom,
        language: language,
        gold_symptoms: selected("gold_symptoms"),
        gold_modifiers: selected("gold_modifiers"),
        review_notes: el("notes").value
    };

    try {
        const response = await fetch("/api/save", {
            method:"POST",
            headers:{"Content-Type":"application/json"},
            body:JSON.stringify(data)
        });
        const result = await response.json();
        if (!response.ok) throw new Error(result.error || "Save failed");
        current.privacy_review = "yes";
        showNext();
    } catch (error) {
        el("status").textContent = "Could not save: " + error.message;
    }
}

function skipRecord() {
    skipped.add(current.record_id);
    showNext();
}

async function start() {
    try {
        const response = await fetch("/api/records");
        records = await response.json();
        showNext();
    } catch (error) {
        el("progress").textContent = "Could not load CSV: " + error.message;
    }
}
start();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def send_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        elif self.path == "/api/records":
            with open(CSV_PATH, encoding="utf-8", newline="") as f:
                self.send_json(list(csv.DictReader(f)))
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/api/save":
            self.send_error(404)
            return

        try:
            length = int(self.headers.get("Content-Length", 0))
            data = json.loads(self.rfile.read(length))
            with open(CSV_PATH, encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                fields = reader.fieldnames
                rows = list(reader)

            match = next(
                (r for r in rows if r["record_id"] == data["record_id"]), None
            )
            if match is None:
                return self.send_json({"error": "Record not found"}, 404)

            allowed = [
                "query_text_redacted", "privacy_review",
                "animal_health_relevant", "symptom_related", "language",
                "gold_symptoms", "gold_modifiers", "review_notes"
            ]
            for field in allowed:
                if field in data:
                    match[field] = data[field]

            if match["privacy_review"] != "yes":
                return self.send_json({"error": "Privacy review is required"}, 400)

            if not BACKUP_PATH.exists():
                shutil.copy2(CSV_PATH, BACKUP_PATH)

            temp = CSV_PATH.with_suffix(".tmp")
            with open(temp, "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fields)
                writer.writeheader()
                writer.writerows(rows)
            temp.replace(CSV_PATH)

            self.send_json({"saved": True})

        except Exception as error:
            self.send_json({"error": str(error)}, 500)

    def log_message(self, format, *args):
        # Do not print request contents or farmer queries in the terminal.
        pass


if __name__ == "__main__":
    if not CSV_PATH.exists():
        raise SystemExit(f"CSV not found: {CSV_PATH}")

    print("KCC annotation tool is running locally.")
    print("Open this address in your browser: http://127.0.0.1:8765")
    print("Press Ctrl+C in this terminal to stop.")

    ThreadingHTTPServer(("127.0.0.1", 8765), Handler).serve_forever()
