
import csv
from pathlib import Path
from collections import defaultdict

SOURCE = Path(
    "data/processed/CSMPA_expanded_mapping_candidates.csv"
)

OUTPUT = Path(
    "data/processed/CSMPA_mapping_review.csv"
)

with SOURCE.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    rows = list(csv.DictReader(f))

process_data = defaultdict(list)

for row in rows:
    process_data[row["process_code"]].append(row)

review_rows = []

print("=" * 65)
print("CSMPA MAPPING CANDIDATE AUDIT")
print("=" * 65)

print("Total candidate records:", len(rows))
print("Processes with candidates:", len(process_data))

for code, candidates in sorted(process_data.items()):
    subcategories = {
        r["subcategory_code"] for r in candidates
    }

    controls = {
        r["sp80053_control"]
        for r in candidates
        if r["sp80053_control"]
    }

    print(
        code,
        "| Candidates:", len(candidates),
        "| Subcategories:", len(subcategories),
        "| Controls:", len(controls)
    )

    for row in candidates:
        review_rows.append({
            **row,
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
    "sp80053_control",
    "sp80053_title",
    "evidence_status",
    "semantic_relevance",
    "review_decision",
    "review_notes"
]

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(review_rows)

print("\nReview records:", len(review_rows))
print("Review decisions: PENDING")
print("Output:", OUTPUT)
print("AUDIT COMPLETED")

