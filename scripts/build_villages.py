
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. Project paths and settings
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

SOURCE_FILE = ROOT / "data" / "raw" / "ka-village-livestock-pop-2019.csv"
OUTPUT_FILE = ROOT / "data" / "clean" / "villages_real.csv"
REVIEW_FILE = ROOT / "data" / "clean" / "mandya_records_needing_review.csv"

DISTRICT = "MANDYA"
MIN_LIVESTOCK = 20
TOP_N = 40
SOURCE_ID = "census2019_karnataka_village"


# --------------------------------------------------
# 2. Load the original census data
# --------------------------------------------------

if not SOURCE_FILE.exists():
    raise FileNotFoundError(f"Source file not found: {SOURCE_FILE}")

data = pd.read_csv(SOURCE_FILE, dtype=str).fillna("")

required_columns = [
    "district.name",
    "village.ID",
    "village.name",
    "subdistrict.name",
    "population.cattle",
    "population.buffalo",
]

missing_columns = [col for col in required_columns if col not in data.columns]

if missing_columns:
    raise ValueError(f"Missing required source columns: {missing_columns}")


# --------------------------------------------------
# 3. Filter Mandya records and validate populations
# --------------------------------------------------

mandya = data[
    data["district.name"].str.strip().str.upper() == DISTRICT
].copy()

if mandya.empty:
    raise ValueError("No Mandya records found in the source file.")

for column in ["population.cattle", "population.buffalo"]:
    mandya[column] = pd.to_numeric(mandya[column], errors="raise")

if (mandya[["population.cattle", "population.buffalo"]] < 0).any().any():
    raise ValueError("Negative livestock population found. Check the source data.")

mandya["combined_livestock"] = (
    mandya["population.cattle"] + mandya["population.buffalo"]
)


# --------------------------------------------------
# 4. Separate records needing manual review
# --------------------------------------------------

admin_zero = mandya["village.ID"].str.strip().str.lower() == "admin_0"

valid_ids = mandya.loc[~admin_zero, "village.ID"].str.strip()

if (valid_ids == "").any():
    raise ValueError("Blank village IDs found. Review these records before proceeding.")

repeated_ids = valid_ids[valid_ids.duplicated(keep=False)].unique()

repeated_id_rows = (
    ~admin_zero
    & mandya["village.ID"].str.strip().isin(repeated_ids)
)

needs_review = admin_zero | repeated_id_rows

review_records = mandya.loc[needs_review].drop(
    columns=["combined_livestock"]
).copy()

single_records = mandya.loc[~needs_review].copy()


# --------------------------------------------------
# 5. Apply the minimum livestock threshold
# --------------------------------------------------

eligible = single_records[
    single_records["combined_livestock"] >= MIN_LIVESTOCK
].copy()


# --------------------------------------------------
# 6. Select the top 40 eligible records
# --------------------------------------------------

selected = eligible.sort_values(
    by=["combined_livestock", "village.name", "village.ID"],
    ascending=[False, True, True],
    kind="mergesort",
).head(TOP_N).copy()

if selected.empty:
    raise ValueError("No eligible village records found.")

if len(selected) < TOP_N:
    print(f"Warning: Only {len(selected)} eligible records were available.")


# --------------------------------------------------
# 7. Build the cleaned output using the agreed schema
# --------------------------------------------------

cleaned = pd.DataFrame({
    "village_id": selected["village.ID"].str.strip(),
    "village_name": selected["village.name"].str.strip(),
    "taluk": selected["subdistrict.name"].str.strip(),
    "district": selected["district.name"].str.strip(),
    "state": selected["state.name"].str.strip(),
    "lgd_code": "",
    "cattle": selected["population.cattle"].astype("int64"),
    "buffalo": selected["population.buffalo"].astype("int64"),
    "lat": "",
    "lon": "",
    "coord_quality": "missing",
    "census_year": "2019",
    "source_id": SOURCE_ID,
    "data_origin": "real_official",
})

expected_columns = [
    "village_id",
    "village_name",
    "taluk",
    "district",
    "state",
    "lgd_code",
    "cattle",
    "buffalo",
    "lat",
    "lon",
    "coord_quality",
    "census_year",
    "source_id",
    "data_origin",
]

cleaned = cleaned[expected_columns]


# --------------------------------------------------
# 8. Save the output files
# --------------------------------------------------

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

cleaned.to_csv(OUTPUT_FILE, index=False)
review_records.to_csv(REVIEW_FILE, index=False)


# --------------------------------------------------
# 9. Print a build summary
# --------------------------------------------------

print("\n========== MANDYA VILLAGE DATA BUILD ==========")
print(f"Source records for Mandya:       {len(mandya)}")
print(f"Records with repeated IDs:       {int(repeated_id_rows.sum())}")
print(f"Distinct repeated IDs:           {len(repeated_ids)}")
print(f"admin_0 records:                 {int(admin_zero.sum())}")
print(f"Records sent for review:         {len(review_records)}")
print(f"Unambiguous single-ID records:   {len(single_records)}")
print(f"Below minimum threshold:         {len(single_records) - len(eligible)}")
print(f"Eligible single-ID records:      {len(eligible)}")
print(f"Selected records:                {len(cleaned)}")
print(f"Selected cattle total:           {cleaned['cattle'].sum():,}")
print(f"Selected buffalo total:          {cleaned['buffalo'].sum():,}")
print(
    "Selected combined total:        "
    f"{cleaned['cattle'].sum() + cleaned['buffalo'].sum():,}"
)
print(f"\nClean CSV: {OUTPUT_FILE}")
print(f"Review CSV: {REVIEW_FILE}")
print("\nIMPORTANT: This is the top 40 among eligible single-ID records.")
print("It is NOT confirmed as the complete Mandya district top 40.")
print("Repeated-ID records and admin_0 records remain in the review file.")
print("================================================\n")
