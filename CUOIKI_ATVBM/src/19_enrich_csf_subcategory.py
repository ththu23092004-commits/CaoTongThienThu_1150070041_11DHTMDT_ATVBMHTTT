
import csv
import json
from pathlib import Path

BASE = Path("data")

CATALOG = BASE / (
    "raw/oscal-content/nist.gov/CSF/v2.0/json/"
    "NIST_CSF_v2.0_catalog.json"
)

SOURCE = BASE / (
    "processed/CSMPA_subcategory_review.csv"
)

OUTPUT = BASE / (
    "processed/CSMPA_subcategory_review_enriched.csv"
)


def find_subcategories(obj, result):
    if isinstance(obj, dict):
        if obj.get("class") == "subcategory" and obj.get("id"):
            code = obj["id"]

            statement = ""
            for part in obj.get("parts", []):
                if part.get("name") == "statement":
                    statement = part.get("prose", "")
                    break

            status = "active"
            incorporated_into = ""

            for prop in obj.get("props", []):
                if prop.get("name") == "status":
                    status = prop.get("value", "active")

            for link in obj.get("links", []):
                if link.get("rel") == "incorporated_into":
                    incorporated_into = link.get("href", "")

            result[code] = {
                "statement": statement,
                "lifecycle_status": status,
                "incorporated_into": incorporated_into
            }

        for value in obj.values():
            find_subcategories(value, result)

    elif isinstance(obj, list):
        for item in obj:
            find_subcategories(item, result)


with CATALOG.open("r", encoding="utf-8") as f:
    catalog = json.load(f)

csf_data = {}
find_subcategories(catalog, csf_data)

with SOURCE.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    rows = list(csv.DictReader(f))

results = []

missing_codes = []
withdrawn_codes = []

for row in rows:
    code = row["subcategory_code"]
    original = csf_data.get(code)

    if original is None:
        missing_codes.append(code)
        statement = ""
        status = "NOT_FOUND_IN_CATALOG"
        incorporated = ""
    else:
        statement = original["statement"]
        status = original["lifecycle_status"]
        incorporated = original["incorporated_into"]

    if status == "withdrawn":
        withdrawn_codes.append(code)

    results.append({
        **row,
        "subcategory_statement": statement,
        "lifecycle_status": status,
        "incorporated_into": incorporated
    })

fields = list(results[0].keys()) if results else []

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

print("=" * 55)
print("CSF SUBCATEGORY DATA ENRICHMENT")
print("=" * 55)
print("Review records:", len(results))
print("Catalog subcategories:", len(csf_data))
print("Missing codes:", len(set(missing_codes)))
print("Withdrawn records:", len(withdrawn_codes))
print("Output:", OUTPUT)

if withdrawn_codes:
    print("\nWITHDRAWN CODES:")
    for code in sorted(set(withdrawn_codes)):
        print("-", code, "->", csf_data[code]["incorporated_into"])

print("\nENRICHMENT COMPLETED")

