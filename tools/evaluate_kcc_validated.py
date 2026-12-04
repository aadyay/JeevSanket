import csv
import json
import sys
from pathlib import Path
from collections import Counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.extract import extract_symptoms

DATASET = Path("data/clean/kcc_disease_review_100k_annotated.csv")
LANGUAGE_REVIEW = Path("results/kcc_language_review_56.csv")
ADJUDICATED = Path("results/kcc_adjudicated_sample.csv")
OUTPUT = Path("results/kcc_extraction_results_validated.json")

# Load the original 261 records.
with DATASET.open(encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

# Load the reviewed language labels for the 56 Romanized-Hindi candidates.
with LANGUAGE_REVIEW.open(encoding="utf-8", newline="") as f:
    language_rows = list(csv.DictReader(f))

language_map = {
    r["record_id"]: r["proposed_language_review"]
    for r in language_rows
}

# Load the 50-record adjudicated sample.
with ADJUDICATED.open(encoding="utf-8", newline="") as f:
    adjudicated_rows = list(csv.DictReader(f))

adjudicated_map = {
    r["record_id"]: r
    for r in adjudicated_rows
}

eligible = []
excluded_language = 0
excluded_unmapped = 0
excluded_ambiguous = 0

for row in rows:
    record_id = row["record_id"]

    # Prefer the adjudicated language label for the 50-record sample.
    # Otherwise use the separate 56-record language review where available.
    if record_id in adjudicated_map:
        language = adjudicated_map[record_id]["adjudicated_language"]
    else:
        language = language_map.get(
            record_id,
            row["language_review"]
        )

    if language != "English":
        excluded_language += 1
        continue

    # Use adjudicated labels for the 50 reviewed records.
    if record_id in adjudicated_map:
        reviewed = adjudicated_map[record_id]
        symptom_status = reviewed["adjudicated_symptom"]
        codes_text = reviewed["adjudicated_codes"]
        annotation_source = "50_record_adjudicated_sample"
    else:
        symptom_status = row["symptom_related"]
        codes_text = row["symptom_codes"]
        annotation_source = "single_annotator_first_pass"

    gold_codes = {
        code.strip()
        for code in codes_text.split(",")
        if code.strip()
    }

    if gold_codes:
        eligible.append((row, gold_codes, annotation_source))
    elif symptom_status == "No":
        eligible.append((row, set(), annotation_source))
    elif symptom_status == "Yes":
        excluded_unmapped += 1
    else:
        excluded_ambiguous += 1


def calculate_metrics(records):
    tp = fp = fn = exact_matches = 0
    gold_counts = Counter()
    predicted_counts = Counter()
    correct_counts = Counter()

    for row, gold, _ in records:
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

        gold_counts.update(gold)
        predicted_counts.update(predicted)
        correct_counts.update(predicted & gold)

    precision = tp / (tp + fp) if tp + fp else None
    recall = tp / (tp + fn) if tp + fn else 0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision is not None and precision + recall
        else (0 if fn else None)
    )

    return {
        "records": len(records),
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "precision": round(precision, 4) if precision is not None else None,
        "recall": round(recall, 4),
        "f1_score": round(f1, 4),
        "exact_match_accuracy": round(
            exact_matches / len(records), 4
        ) if records else None,
        "gold_code_counts": dict(gold_counts),
        "predicted_code_counts": dict(predicted_counts),
        "correct_code_counts": dict(correct_counts),
    }


adjudicated_eligible = [
    item for item in eligible
    if item[2] == "50_record_adjudicated_sample"
]

single_annotator_eligible = [
    item for item in eligible
    if item[2] == "single_annotator_first_pass"
]

results = {
    "dataset": str(DATASET),
    "total_records": len(rows),
    "english_records_after_language_review": (
        len(rows) - excluded_language
    ),
    "language_review_records_applied": len(language_map),
    "adjudicated_sample_records": len(adjudicated_map),
    "evaluation_records": len(eligible),
    "excluded_non_english": excluded_language,
    "excluded_unmapped_symptom_reports": excluded_unmapped,
    "excluded_unclear_or_other": excluded_ambiguous,
    "overall_metrics": calculate_metrics(eligible),
    "adjudicated_sample_metrics": calculate_metrics(
        adjudicated_eligible
    ),
    "single_annotator_metrics": calculate_metrics(
        single_annotator_eligible
    ),
    "annotation_note": (
        "Language labels were updated using the 56-record text review. "
        "For records in the 50-record sample, adjudicated labels were "
        "used. Remaining records retain first-pass, assistant-assisted "
        "annotations. Therefore, the full-dataset result is not a "
        "fully independently validated benchmark. Only English records "
        "with explicit symptom codes or clear symptom-related negatives "
        "were evaluated. Unmapped symptom reports and unclear labels "
        "were excluded."
    ),
    "extractor_changed": False,
}


# Generate error analysis using the same final evaluation records.
error_rows = []

for row, gold, annotation_source in eligible:
    prediction = extract_symptoms(
        row["query_text_redacted"],
        language="en"
    )
    predicted = set(prediction["symptoms"])

    for code in sorted(gold - predicted):
        error_rows.append({
            "record_id": row["record_id"],
            "source_state": row["source_state"],
            "query_text_redacted": row["query_text_redacted"],
            "annotation_source": annotation_source,
            "error_type": "false_negative",
            "symptom_code": code,
            "gold_codes": ", ".join(sorted(gold)),
            "predicted_codes": ", ".join(sorted(predicted)),
        })

    for code in sorted(predicted - gold):
        error_rows.append({
            "record_id": row["record_id"],
            "source_state": row["source_state"],
            "query_text_redacted": row["query_text_redacted"],
            "annotation_source": annotation_source,
            "error_type": "false_positive",
            "symptom_code": code,
            "gold_codes": ", ".join(sorted(gold)),
            "predicted_codes": ", ".join(sorted(predicted)),
        })

ERROR_OUTPUT = Path("results/kcc_extraction_error_analysis_validated.csv")
ERROR_OUTPUT.parent.mkdir(parents=True, exist_ok=True)

error_fields = [
    "record_id", "source_state", "query_text_redacted",
    "annotation_source", "error_type", "symptom_code",
    "gold_codes", "predicted_codes"
]

with ERROR_OUTPUT.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=error_fields)
    writer.writeheader()
    writer.writerows(error_rows)

print("\\nValidated error analysis saved:", ERROR_OUTPUT)
print("False negatives:", sum(
    r["error_type"] == "false_negative" for r in error_rows
))
print("False positives:", sum(
    r["error_type"] == "false_positive" for r in error_rows
))

OUTPUT.parent.mkdir(parents=True, exist_ok=True)
with OUTPUT.open("w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)

print("\nVALIDATED KCC EXTRACTOR EVALUATION")
print("---------------------------------")
print("Total records:", results["total_records"])
print("English after language review:",
      results["english_records_after_language_review"])
print("Evaluation records:", results["evaluation_records"])
print("Excluded non-English:", excluded_language)
print("Excluded unmapped symptom reports:", excluded_unmapped)
print("Excluded unclear/other:", excluded_ambiguous)

print("\nOVERALL METRICS")
print(json.dumps(results["overall_metrics"], indent=2))

print("\nADJUDICATED 50-RECORD SAMPLE")
print(json.dumps(results["adjudicated_sample_metrics"], indent=2))

print("\nSINGLE-ANNOTATOR RECORDS")
print(json.dumps(results["single_annotator_metrics"], indent=2))

print("\nSaved:", OUTPUT)
print("Original baseline results preserved.")
print("Extractor unchanged.")
