
import csv
from pathlib import Path
from collections import Counter

SOURCE = Path(
    "data/processed/CSMPA_subcategory_review_enriched.csv"
)

OUTPUT_DIR = Path("data/processed")

ACTIVE_FILE = OUTPUT_DIR / "CSMPA_mapping_active.csv"
WITHDRAWN_FILE = OUTPUT_DIR / "CSMPA_mapping_withdrawn.csv"
SUMMARY_FILE = OUTPUT_DIR / "CSMPA_lifecycle_summary.csv"

with SOURCE.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    rows = list(csv.DictReader(f))

active = []
withdrawn = []

for row in rows:
    status = row["lifecycle_status"].strip().lower()

    if status == "withdrawn":
        withdrawn.append(row)
    else:
        active.append(row)


def export_csv(path, data):
    if not data:
        return

    with path.open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(data[0].keys())
        )
        writer.writeheader()
        writer.writerows(data)


export_csv(ACTIVE_FILE, active)
export_csv(WITHDRAWN_FILE, withdrawn)

# Count unique codes and processes
active_codes = set(
    row["subcategory_code"] for row in active
)

withdrawn_codes = set(
    row["subcategory_code"] for row in withdrawn
)

replacement_missing = [
    row for row in withdrawn
    if not row["incorporated_into"].strip()
]

summary = [
    {
        "status": "active",
        "records": len(active),
        "unique_subcategories": len(active_codes)
    },
    {
        "status": "withdrawn",
        "records": len(withdrawn),
        "unique_subcategories": len(withdrawn_codes)
    }
]

export_csv(SUMMARY_FILE, summary)

print("=" * 55)
print("CSF LIFECYCLE ANALYSIS")
print("=" * 55)

print("Total records:", len(rows))
print("Active records:", len(active))
print("Withdrawn records:", len(withdrawn))

print("\nUnique active subcategories:", len(active_codes))
print("Unique withdrawn subcategories:", len(withdrawn_codes))

print(
    "Withdrawn without replacement:",
    len(replacement_missing)
)

print("\nWithdrawn references without replacement:")

for row in replacement_missing:
    print(
        row["process_code"],
        "->",
        row["subcategory_code"]
    )

print("\nOutputs:")
print(ACTIVE_FILE)
print(WITHDRAWN_FILE)
print(SUMMARY_FILE)

print("\nLIFECYCLE ANALYSIS COMPLETED")

