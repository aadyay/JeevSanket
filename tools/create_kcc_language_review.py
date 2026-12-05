import csv
from pathlib import Path
from collections import Counter

source = Path("data/clean/kcc_disease_review_100k_annotated.csv")
output = Path("results/kcc_language_review_56.csv")

labels = {
    "6582723": "Romanized Hindi",
    "6256807": "Romanized Hindi",
    "13348115": "Romanized Hindi",
    "3859364": "Mixed Hindi-English",
    "3870726": "Romanized Hindi",
    "14713941": "Romanized Hindi",
    "14706228": "Romanized Hindi",
    "13332910": "Mixed Hindi-English",
    "5995524": "Romanized Hindi",
    "21924064": "Mixed Hindi-English",
    "22004094": "Romanized Hindi",
    "21997813": "Romanized Hindi",
    "21965633": "Romanized Hindi",
    "22041294": "Romanized Hindi",
    "21883371": "Romanized Hindi",
    "21858533": "Romanized Hindi",
    "21863565": "Romanized Hindi",
    "22017145": "Romanized Hindi",
    "22018610": "Romanized Hindi",
    "22026190": "Romanized Hindi",
    "21988488": "Romanized Hindi",
    "30188701": "Romanized Hindi",
    "11829555": "Romanized Hindi",
    "8495967": "Romanized Hindi",
    "30202064": "Romanized Hindi",
    "11849930": "Romanized Hindi",
    "11860634": "Romanized Hindi",
    "11798601": "Romanized Hindi",
    "13452760": "Romanized Hindi",
    "13928761": "Mixed Hindi-English",
    "13996154": "English",
    "11804528": "Romanized Hindi",
    "11779250": "Mixed Hindi-English",
    "13972092": "Romanized Hindi",
    "13955112": "Romanized Hindi",
    "13943929": "Romanized Hindi",
    "11397244": "Mixed Hindi-English",
    "11399587": "Romanized Hindi",
    "11352332": "Romanized Hindi",
    "11351153": "Mixed Hindi-English",
    "11398389": "Mixed Hindi-English",
    "22077887": "Romanized Hindi",
    "21870314": "Romanized Hindi",
    "11360009": "Romanized Hindi",
    "11357599": "Romanized Hindi",
    "21886278": "Romanized Hindi",
    "21887296": "Romanized Hindi",
    "21961247": "Romanized Hindi",
    "21926977": "Romanized Hindi",
    "12538616": "Romanized Hindi",
    "30167829": "English",
    "30205402": "Mixed Hindi-English",
    "11864739": "Romanized Hindi",
    "11796856": "Romanized Hindi",
    "17363257": "Mixed Hindi-English",
    "19561769": "Romanized Hindi",
}

notes = {
    "Romanized Hindi": "Hindi expressed in Latin script; ordinary borrowed words are not treated as substantial code-switching.",
    "Mixed Hindi-English": "Contains both Hindi transliteration and meaningful English wording.",
    "English": "Query wording is in English.",
}

with source.open("r", encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

selected = [
    row for row in rows
    if "roman" in (row.get("language_review") or "").lower()
]

selected_ids = [row["record_id"] for row in selected]

if len(selected) != 56:
    raise ValueError(f"Expected 56 Romanized Hindi rows, found {len(selected)}")

if len(set(selected_ids)) != len(selected_ids):
    raise ValueError("Duplicate record IDs found in source selection")

missing = set(labels) - set(selected_ids)
unexpected = set(selected_ids) - set(labels)

if missing or unexpected:
    raise ValueError(
        f"ID mismatch. Missing: {sorted(missing)}; "
        f"Unexpected: {sorted(unexpected)}"
    )

fieldnames = list(rows[0].keys()) + [
    "original_language_review",
    "proposed_language_review",
    "language_review_note",
]

output.parent.mkdir(parents=True, exist_ok=True)

with output.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()

    for row in selected:
        proposed = labels[row["record_id"]]
        result = dict(row)
        result["original_language_review"] = row.get("language_review", "")
        result["proposed_language_review"] = proposed
        result["language_review_note"] = notes[proposed]
        writer.writerow(result)

print("Language review file created:", output)
print("Total reviewed:", len(selected))
print("Proposed labels:", dict(Counter(labels.values())))
print("Original dataset unchanged.")
