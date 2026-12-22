
import csv
from pathlib import Path
from collections import defaultdict

SOURCE = Path(
    "data/processed/CSMPA_expanded_mapping_candidates.csv"
)

OUTPUT = Path(
    "data/processed/CSMPA_subcategory_review.csv"
)

with SOURCE.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    rows = list(csv.DictReader(f))

groups = defaultdict(list)

for row in rows:
    key = (
        row["process_code"],
        row["category_code"],
        row["subcategory_code"]
    )
    groups[key].append(row)

results = []

for key, items in sorted(groups.items()):
    process_code, category_code, subcategory_code = key

    controls = sorted({
        row["sp80053_control"]
        for row in items
        if row["sp80053_control"].strip()
    })

    first = items[0]

    results.append({
        "process_code": process_code,
        "process_name": first["process_name"],
        "category_code": category_code,
        "category_title": first["category_title"],
        "subcategory_code": subcategory_code,
        "subcategory_title": first["subcategory_title"],
        "sp80053_controls": "; ".join(controls),
        "control_count": len(controls),
        "semantic_relevance": "",
        "review_decision": "PENDING",
        "review_notes": ""
    })

fields = [
    "process_code",
    "process_name",
    "category_code",
    "category_title",
    "subcategory_code",
    "subcategory_title",
    "sp80053_controls",
    "control_count",
    "semantic_relevance",
    "review_decision",
    "review_notes"
]

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

print("=" * 55)
print("SUBCATEGORY REVIEW SUMMARY")
print("=" * 55)
print("Original candidate records:", len(rows))
print("Unique process-category-subcategory relations:", len(results))
print("Processes:", len(set(r["process_code"] for r in results)))
print("Unique CSF subcategories:", len(set(
    r["subcategory_code"] for r in results
)))
print("Review status: PENDING")
print("Output:", OUTPUT)
print("SUMMARY COMPLETED")

