import csv
import json
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "results/k11_language_evidence_audit.json"

NORMALIZATION = {
    "English": "English",
    "Hindi (Devanagari)": "Hindi (Devanagari)",
    "Hindi (Devanagari represented as HTML numeric entities)": "Hindi (Devanagari)",
    "Romanized Hindi": "Romanized Hindi",
    "Hindi (Romanized)": "Romanized Hindi",
    "Hindi (Romanized; mixed with English)": "Mixed Hindi-English",
}


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def has_kannada(value):
    return any("\u0C80" <= ch <= "\u0CFF" for ch in str(value or ""))


def agreement_stats(pairs):
    n = len(pairs)
    if not n:
        raise ValueError("Cannot calculate agreement on an empty sample.")

    observed = sum(a == b for a, b in pairs) / n
    first = Counter(a for a, _ in pairs)
    second = Counter(b for _, b in pairs)

    categories = set(first) | set(second)
    expected = sum(
        first[c] * second[c] for c in categories
    ) / (n * n)

    kappa = None if expected == 1 else (observed - expected) / (1 - expected)

    return {
        "records": n,
        "agreements": sum(a == b for a, b in pairs),
        "disagreements": sum(a != b for a, b in pairs),
        "agreement_rate": round(observed, 4),
        "expected_agreement": round(expected, 4),
        "cohens_kappa": round(kappa, 4) if kappa is not None else None,
        "annotator_1_counts": dict(first),
        "annotator_2_counts": dict(second),
        "pair_counts": {
            f"{a} | {b}": count
            for (a, b), count in sorted(Counter(pairs).items())
        },
    }


def audit_inter_annotator():
    path = ROOT / "results/kcc_adjudicated_sample.csv"
    rows = read_csv(path)

    raw_pairs = [
        (r["your_language_original"], r["diya_language_original"])
        for r in rows
    ]

    normalized_pairs = []
    for a, b in raw_pairs:
        if a not in NORMALIZATION:
            raise ValueError(f"Unrecognized annotator-1 label: {a!r}")
        if b not in NORMALIZATION:
            raise ValueError(f"Unrecognized annotator-2 label: {b!r}")
        normalized_pairs.append((NORMALIZATION[a], NORMALIZATION[b]))

    return {
        "source": "results/kcc_adjudicated_sample.csv",
        "normalization_mapping": NORMALIZATION,
        "raw_label_agreement": agreement_stats(raw_pairs),
        "normalized_label_agreement": agreement_stats(normalized_pairs),
        "note": (
            "Original annotation fields are read-only. Normalization is "
            "applied only during this calculation."
        ),
    }


def audit_56_language_review():
    path = ROOT / "results/kcc_language_review_56.csv"
    rows = read_csv(path)

    proposed = Counter(r["proposed_language_review"] for r in rows)
    original = Counter(r["original_language_review"] for r in rows)

    return {
        "source": "results/kcc_language_review_56.csv",
        "records": len(rows),
        "original_label_counts": dict(original),
        "proposed_label_counts": dict(proposed),
        "duplicate_record_ids": len(rows) - len({
            r["record_id"] for r in rows
        }),
        "missing_proposed_labels": sum(
            not r["proposed_language_review"].strip() for r in rows
        ),
        "missing_review_notes": sum(
            not r["language_review_note"].strip() for r in rows
        ),
        "method_note": (
            "These are manually reviewed proposed labels, not the output "
            "of an automated language detector or an independent "
            "native-speaker validation study."
        ),
    }


def audit_karnataka_csv():
    path = ROOT / "data/raw/kcc/kcc_karnataka_2023.csv"
    rows = read_csv(path)

    query_kannada = [r for r in rows if has_kannada(r["QueryText"])]
    answer_kannada = [r for r in rows if has_kannada(r["KccAns"])]

    answer_categories = Counter(
        r["Category"] for r in answer_kannada
    )

    animal_avian = {}
    for category in ("Animal", "Avian"):
        selected = [
            r for r in rows
            if r["Category"].strip() == category
            and has_kannada(r["KccAns"])
        ]
        animal_avian[category] = {
            "Kannada_script_answers": len(selected),
            "Kannada_script_queries_within_these_records": sum(
                has_kannada(r["QueryText"]) for r in selected
            ),
            "districts_represented": len({
                r["DistrictName"] for r in selected
            }),
            "years": sorted({r["year"] for r in selected}),
        }

    return {
        "source": "data/raw/kcc/kcc_karnataka_2023.csv",
        "records": len(rows),
        "Kannada_script_queries": len(query_kannada),
        "Kannada_script_answers": len(answer_kannada),
        "Kannada_script_in_either_field": sum(
            has_kannada(r["QueryText"]) or has_kannada(r["KccAns"])
            for r in rows
        ),
        "Kannada_answer_category_counts": dict(answer_categories),
        "animal_avian_answer_breakdown": animal_avian,
        "interpretation": (
            "Kannada-script answers do not establish that the original "
            "farmer queries were authored in Kannada."
        ),
    }


def audit_pairs_dev():
    path = ROOT / "data/raw/kcc/kcc_pairs_dev.jsonl"
    rows = []

    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))

    subset = [
        r for r in rows
        if str(r.get("category", "")).strip() in {"Animal", "Avian"}
    ]

    return {
        "source": "data/raw/kcc/kcc_pairs_dev.jsonl",
        "total_source_records": len(rows),
        "animal_avian_records": len(subset),
        "category_counts": dict(Counter(r["category"] for r in subset)),
        "query_language_counts": dict(Counter(
            r.get("query_lang", "") for r in subset
        )),
        "answer_language_counts": dict(Counter(
            r.get("answer_lang", "") for r in subset
        )),
        "state_counts": dict(Counter(
            r.get("state", "") for r in subset
        )),
        "Kannada_script_queries": sum(
            has_kannada(r.get("query")) for r in subset
        ),
        "Kannada_script_answers": sum(
            has_kannada(r.get("answer")) for r in subset
        ),
        "Karnataka_records": sum(
            r.get("state") == "KARNATAKA" for r in subset
        ),
        "Karnataka_records_with_Kannada_script_queries": sum(
            r.get("state") == "KARNATAKA"
            and has_kannada(r.get("query"))
            for r in subset
        ),
    }


def main():
    result = {
        "audit": "K11 language evidence audit",
        "inter_annotator": audit_inter_annotator(),
        "language_review_56": audit_56_language_review(),
        "karnataka_2023_csv": audit_karnataka_csv(),
        "kcc_pairs_animal_avian": audit_pairs_dev(),
        "limitations": [
            "Language normalization is a documented analytical mapping, "
            "not a modification of original annotations.",
            "The 50-record inter-annotator sample is small.",
            "The 56-record language review is manually curated.",
            "No verified original Kannada livestock-health query set was "
            "identified in the inspected sources.",
            "This audit does not establish Hindi or Kannada extractor "
            "performance.",
        ],
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    print("K11 language evidence audit")
    print("=" * 45)

    raw = result["inter_annotator"]["raw_label_agreement"]
    normalized = result["inter_annotator"]["normalized_label_agreement"]

    print("\nInter-annotator agreement")
    print("Raw agreement:", raw["agreements"], "/", raw["records"])
    print("Raw Cohen's kappa:", raw["cohens_kappa"])
    print(
        "Normalized agreement:",
        normalized["agreements"], "/", normalized["records"]
    )
    print("Normalized Cohen's kappa:", normalized["cohens_kappa"])

    review = result["language_review_56"]
    print("\n56-record language review")
    print("Records:", review["records"])
    print("Proposed labels:", review["proposed_label_counts"])
    print("Duplicate IDs:", review["duplicate_record_ids"])
    print("Missing proposed labels:", review["missing_proposed_labels"])
    print("Missing notes:", review["missing_review_notes"])

    karnataka = result["karnataka_2023_csv"]
    print("\nKarnataka 2023 CSV")
    print("Records:", karnataka["records"])
    print("Kannada queries:", karnataka["Kannada_script_queries"])
    print("Kannada answers:", karnataka["Kannada_script_answers"])
    print(
        "Animal/Avian answer breakdown:",
        karnataka["animal_avian_answer_breakdown"],
    )

    pairs = result["kcc_pairs_animal_avian"]
    print("\nKCC-Pairs Animal/Avian subset")
    print("Records:", pairs["animal_avian_records"])
    print("Categories:", pairs["category_counts"])
    print("Query languages:", pairs["query_language_counts"])
    print("Kannada queries:", pairs["Kannada_script_queries"])
    print("Kannada answers:", pairs["Kannada_script_answers"])
    print("Karnataka records:", pairs["Karnataka_records"])

    print("\nSaved aggregate results to:", OUTPUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
