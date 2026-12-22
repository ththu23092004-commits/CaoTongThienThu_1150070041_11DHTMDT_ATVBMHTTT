
import csv
from pathlib import Path
from collections import Counter

BASE = Path("data/processed")

AUDIT_FILE = BASE / "CSMPA_crosswalk_normalized_audit.csv"
VALIDATION_FILE = BASE / "CSMPA_unmatched_control_validation.csv"

OUTPUT = BASE / "CSMPA_final_mapping_audit.csv"
SUMMARY_OUTPUT = BASE / "CSMPA_final_mapping_summary.csv"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def make_key(process, csf, control):
    return (
        process.strip().upper(),
        csf.strip().upper(),
        control.strip().upper()
    )


audit = read_csv(AUDIT_FILE)
validation = read_csv(VALIDATION_FILE)

# Inventory evidence lookup
inventory_lookup = {}

for row in validation:
    key = make_key(
        row["process_code"],
        row["csf_subcategory"],
        row["normalized_control"]
    )

    inventory_lookup[key] = row


results = []
counts = Counter()

for row in audit:

    key = make_key(
        row["process_code"],
        row["csf_subcategory"],
        row["normalized_control"]
    )

    normalized_match = (
        str(row["normalized_match"]).strip().lower()
        == "true"
    )

    if normalized_match:

        status = "FOUND_IN_NIST_CROSSWALK"
        evidence = None

    else:

        evidence = inventory_lookup.get(key)

        if (
            evidence is not None
            and evidence["inventory_status"] == "EXISTS_IN_INVENTORY"
        ):
            status = "VALID_CONTROL_NOT_IN_CROSSWALK"
        else:
            status = "CONTROL_NOT_FOUND_IN_INVENTORY"

    counts[status] += 1

    results.append({
        "process_code": row["process_code"],
        "csf_subcategory": row["csf_subcategory"],
        "original_control": row["original_control"],
        "normalized_control": row["normalized_control"],
        "audit_status": status,
        "inventory_title": evidence["inventory_title"] if evidence else "",
        "inventory_type": evidence["inventory_type"] if evidence else "",
        "parent_control": evidence["parent_control"] if evidence else ""
    })


fields = [
    "process_code",
    "csf_subcategory",
    "original_control",
    "normalized_control",
    "audit_status",
    "inventory_title",
    "inventory_type",
    "parent_control"
]

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)


summary = []

for status in [
    "FOUND_IN_NIST_CROSSWALK",
    "VALID_CONTROL_NOT_IN_CROSSWALK",
    "CONTROL_NOT_FOUND_IN_INVENTORY"
]:
    count = counts[status]

    summary.append({
        "audit_status": status,
        "reference_count": count,
        "percentage": round(count / len(results) * 100, 2)
    })


with SUMMARY_OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["audit_status", "reference_count", "percentage"]
    )
    writer.writeheader()
    writer.writerows(summary)


print("=" * 60)
print("FINAL CSMPA MAPPING AUDIT - CORRECTED")
print("=" * 60)

print("Total references:", len(results))

for row in summary:
    print(
        row["audit_status"],
        ":",
        row["reference_count"],
        "|",
        row["percentage"],
        "%"
    )

print("\nOutput:", OUTPUT)
print("Summary:", SUMMARY_OUTPUT)

print("\nFINAL AUDIT COMPLETED")
