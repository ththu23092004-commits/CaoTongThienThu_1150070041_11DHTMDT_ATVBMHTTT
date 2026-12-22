
import csv
from pathlib import Path
from collections import defaultdict

BASE = Path("data/processed")

FILES = {
    "mapping": BASE / "CSMPA_standards_mapping.csv",
    "csf": BASE / "cleaned/NIST_CSF_2_inventory.csv",
    "controls": BASE / "validated_control_mappings.csv"
}

OUTPUT = BASE / "CSMPA_expanded_mapping_candidates.csv"


def read_csv(path):
    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


for name, path in FILES.items():
    if not path.exists():
        raise FileNotFoundError(
            f"Missing {name} file: {path}"
        )

mappings = read_csv(FILES["mapping"])
csf_records = read_csv(FILES["csf"])
controls = read_csv(FILES["controls"])

# Build Category -> Subcategory hierarchy
categories = {
    row["id"]: row
    for row in csf_records
    if row["type"] == "category"
}

subcategories_by_category = defaultdict(list)

for row in csf_records:
    if row["type"] == "subcategory":
        subcategories_by_category[row["parent"]].append(row)

# Build Subcategory -> SP 800-53 controls
controls_by_subcategory = defaultdict(list)

for row in controls:
    if row["matched"].lower() == "true":
        controls_by_subcategory[
            row["csf_subcategory"]
        ].append(row)

results = []
unmatched_categories = []

for process in mappings:
    process_code = process["process_code"]
    process_name = process["process_name"]

    category_codes = [
        code.strip()
        for code in process["NIST_CSF"].split(";")
        if code.strip()
    ]

    for category_code in category_codes:

        category = categories.get(category_code)

        if category is None:
            unmatched_categories.append({
                "process_code": process_code,
                "category_code": category_code
            })
            continue

        children = subcategories_by_category.get(
            category_code, []
        )

        for subcategory in children:
            subcategory_code = subcategory["id"]

            related_controls = controls_by_subcategory.get(
                subcategory_code, []
            )

            if not related_controls:
                results.append({
                    "process_code": process_code,
                    "process_name": process_name,
                    "category_code": category_code,
                    "category_title": category["title"],
                    "subcategory_code": subcategory_code,
                    "subcategory_title": subcategory["title"],
                    "sp80053_control": "",
                    "sp80053_title": "",
                    "evidence_status": "CATEGORY_EXPANSION_ONLY"
                })

            for control in related_controls:
                results.append({
                    "process_code": process_code,
                    "process_name": process_name,
                    "category_code": category_code,
                    "category_title": category["title"],
                    "subcategory_code": subcategory_code,
                    "subcategory_title": subcategory["title"],
                    "sp80053_control": control[
                        "sp80053_normalized"
                    ],
                    "sp80053_title": control[
                        "inventory_title"
                    ],
                    "evidence_status": "NIST_INFORMATIVE_REFERENCE"
                })

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

fields = [
    "process_code",
    "process_name",
    "category_code",
    "category_title",
    "subcategory_code",
    "subcategory_title",
    "sp80053_control",
    "sp80053_title",
    "evidence_status"
]

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

unique_processes = {
    row["process_code"] for row in results
}

unique_subcategories = {
    row["subcategory_code"] for row in results
}

unique_controls = {
    row["sp80053_control"]
    for row in results
    if row["sp80053_control"]
}

print("=" * 55)
print("CSMPA EXPANDED MAPPING")
print("=" * 55)

print("Original processes:", len(mappings))
print("Processes with expanded candidates:", len(unique_processes))
print("Expanded candidate records:", len(results))
print("Unique CSF subcategories:", len(unique_subcategories))
print("Unique SP800-53 controls:", len(unique_controls))
print("Unmatched categories:", len(unmatched_categories))

print("\nUnmatched categories:")

for item in unmatched_categories:
    print(item["process_code"], "->", item["category_code"])

print("\nOutput:", OUTPUT)
print("EXPANSION COMPLETED")

