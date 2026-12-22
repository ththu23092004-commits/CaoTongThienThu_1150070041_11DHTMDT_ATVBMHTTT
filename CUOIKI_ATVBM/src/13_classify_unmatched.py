
import csv
from pathlib import Path

SOURCE = Path(
    "data/processed/NIST_SP80053_validation.csv"
)

OUTPUT_DIR = Path("data/processed")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CONTROL_FILE = OUTPUT_DIR / "validated_control_mappings.csv"
FAMILY_FILE = OUTPUT_DIR / "family_level_references.csv"

with SOURCE.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    rows = list(csv.DictReader(f))

valid_controls = []
family_references = []

for row in rows:
    code = row["sp80053_normalized"].strip().lower()

    if row["matched"].lower() == "true":
        valid_controls.append(row)

    elif code in {"cp", "ir", "pt"}:
        row["classification"] = "CONTROL_FAMILY_REFERENCE"
        family_references.append(row)

    else:
        row["classification"] = "UNRESOLVED_REFERENCE"
        family_references.append(row)


def export_csv(path, records):
    if not records:
        return

    with path.open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=records[0].keys()
        )
        writer.writeheader()
        writer.writerows(records)


export_csv(CONTROL_FILE, valid_controls)
export_csv(FAMILY_FILE, family_references)

print("=" * 55)
print("REFERENCE CLASSIFICATION")
print("=" * 55)

print("Total source records:", len(rows))
print("Valid control mappings:", len(valid_controls))
print("Family-level references:", len(family_references))

print("\nFamily references:")
for row in family_references:
    print(
        row["csf_subcategory"],
        "->",
        row["sp80053_original"]
    )

print("\nControl output:", CONTROL_FILE)
print("Family output:", FAMILY_FILE)
print("CLASSIFICATION COMPLETED")

