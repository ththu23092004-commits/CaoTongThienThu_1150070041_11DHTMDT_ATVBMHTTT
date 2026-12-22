
import csv
import json
from pathlib import Path

CATALOG = Path(
    "data/raw/oscal-content/nist.gov/CSF/v2.0/json/"
    "NIST_CSF_v2.0_catalog.json"
)

SOURCE = Path(
    "data/processed/CSMPA_mapping_withdrawn.csv"
)

OUTPUT = Path(
    "data/processed/CSMPA_withdrawn_replacement_audit.csv"
)


def collect_subcategories(obj, result):
    if isinstance(obj, dict):
        if obj.get("class") == "subcategory":
            code = obj.get("id")

            if code:
                status = "active"

                for prop in obj.get("props", []):
                    if prop.get("name") == "status":
                        status = prop.get("value", "active")

                result[code] = status

        for value in obj.values():
            collect_subcategories(value, result)

    elif isinstance(obj, list):
        for item in obj:
            collect_subcategories(item, result)


with CATALOG.open("r", encoding="utf-8") as f:
    catalog = json.load(f)

catalog_status = {}
collect_subcategories(catalog, catalog_status)

with SOURCE.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    withdrawn = list(csv.DictReader(f))

results = []

for row in withdrawn:
    old_code = row["subcategory_code"]
    replacement = row["incorporated_into"].strip()

    if not replacement:
        replacement_status = "NO_REPLACEMENT_RECORDED"
    elif replacement not in catalog_status:
        replacement_status = "TARGET_NOT_FOUND"
    elif catalog_status[replacement] == "withdrawn":
        replacement_status = "TARGET_ALSO_WITHDRAWN"
    else:
        replacement_status = "TARGET_ACTIVE"

    results.append({
        "process_code": row["process_code"],
        "old_subcategory": old_code,
        "replacement_code": replacement,
        "replacement_status": replacement_status
    })

fields = [
    "process_code",
    "old_subcategory",
    "replacement_code",
    "replacement_status"
]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

from collections import Counter

counts = Counter(
    row["replacement_status"] for row in results
)

print("=" * 55)
print("WITHDRAWN REPLACEMENT VALIDATION")
print("=" * 55)

print("Total withdrawn records:", len(results))

for status, count in counts.items():
    print(status, ":", count)

print("\nDetailed results:")

for row in results:
    print(
        row["process_code"],
        "|",
        row["old_subcategory"],
        "->",
        row["replacement_code"] or "NONE",
        "|",
        row["replacement_status"]
    )

print("\nOutput:", OUTPUT)
print("VALIDATION COMPLETED")

