
import csv
from pathlib import Path

MAPPING_FILE = Path("data/processed/CSMPA_standards_mapping.csv")
INVENTORY_FILE = Path(
    "data/processed/cleaned/NIST_CSF_2_inventory.csv"
)

OUTPUT_FILE = Path(
    "data/processed/CSMPA_CSF_mapping_audit.csv"
)

# Load NIST CSF inventory
csf_lookup = {}

with INVENTORY_FILE.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    reader = csv.DictReader(f)

    for row in reader:
        code = row["id"].strip()
        csf_lookup[code] = {
            "title": row["title"],
            "type": row["type"]
        }

# Validate original paper mappings
audit_rows = []

with MAPPING_FILE.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    reader = csv.DictReader(f)

    for row in reader:
        codes = [
            code.strip()
            for code in row["NIST_CSF"].split(";")
            if code.strip()
        ]

        for code in codes:
            found = code in csf_lookup

            audit_rows.append({
                "process_code": row["process_code"],
                "process_name": row["process_name"],
                "csf_code": code,
                "found": found,
                "csf_title": (
                    csf_lookup[code]["title"] if found else ""
                ),
                "csf_type": (
                    csf_lookup[code]["type"] if found else ""
                )
            })

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT_FILE.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "process_code",
            "process_name",
            "csf_code",
            "found",
            "csf_title",
            "csf_type"
        ]
    )
    writer.writeheader()
    writer.writerows(audit_rows)

total = len(audit_rows)
matched = sum(row["found"] for row in audit_rows)
unmatched = total - matched

print("=" * 50)
print("NIST CSF MAPPING VALIDATION")
print("=" * 50)
print("Total mapping codes:", total)
print("Matched:", matched)
print("Unmatched:", unmatched)

if total:
    print("Match rate: {:.2f}%".format(matched / total * 100))

print("\nUnmatched codes:")

for row in audit_rows:
    if not row["found"]:
        print(
            row["process_code"],
            "->",
            row["csf_code"]
        )

print("\nOutput:", OUTPUT_FILE)
print("VALIDATION COMPLETED")

