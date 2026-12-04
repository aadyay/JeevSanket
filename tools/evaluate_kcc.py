import csv
import json
from pathlib import Path
from collections import Counter
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.extract import extract_symptoms

DATASET = Path("data/clean/kcc_disease_review_100k_annotated.csv")
OUTPUT = Path("results/kcc_extraction_results.json")

with DATASET.open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

eligible = []
excluded_language = 0
excluded_ambiguous = 0
excluded_unmapped = 0

for row in rows:
    if row["language_review"] != "English":
        excluded_language += 1
        continue

    symptom_status = row["symptom_related"]
    gold_codes = {
        code.strip()
        for code in row["symptom_codes"].split(",")
        if code.strip()
    }

    if gold_codes:
        eligible.append((row, gold_codes))
    elif symptom_status == "No":
        eligible.append((row, set()))
    elif symptom_status == "Yes":
        excluded_unmapped += 1
    else:
        excluded_ambiguous += 1

tp = fp = fn = 0
exact_matches = 0
per_code = Counter()
predicted_counts = Counter()
gold_counts = Counter()

for row, gold in eligible:
    prediction = extract_symptoms(
        row["query_text_redacted"],
        language="en"
    )
    predicted = set(prediction["symptoms"])

    if predicted == gold:
        exact_matches += 1

    tp += len(predicted & gold)
    fp += len(predicted - gold)
    fn += len(gold - predicted)

    for code in predicted:
        predicted_counts[code] += 1
    for code in gold:
        gold_counts[code] += 1

    for code in predicted & gold:
        per_code[code] += 1

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0
f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0
)
accuracy = exact_matches / len(eligible) if eligible else 0

results = {
    "dataset": str(DATASET),
    "total_records": len(rows),
    "english_records": len(rows) - excluded_language,
    "evaluation_records": len(eligible),
    "excluded_non_english": excluded_language,
    "excluded_unmapped_symptom_reports": excluded_unmapped,
    "excluded_unclear_or_other": excluded_ambiguous,
    "true_positives": tp,
    "false_positives": fp,
    "false_negatives": fn,
    "precision": round(precision, 4),
    "recall": round(recall, 4),
    "f1_score": round(f1, 4),
    "exact_match_accuracy": round(accuracy, 4),
    "gold_code_counts": dict(gold_counts),
    "predicted_code_counts": dict(predicted_counts),
    "correct_code_counts": dict(per_code),
    "annotation_note": (
        "Assistant-assisted provisional labels; not independently "
        "validated. Evaluation includes only English records with "
        "explicit symptom codes or clear symptom-related negatives."
    ),
}

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with OUTPUT.open("w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("\nKCC EXTRACTOR EVALUATION")
print("-----------------------")
for key, value in results.items():
    print(f"{key}: {value}")

print("\nSaved:", OUTPUT)
