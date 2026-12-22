
import csv
from pathlib import Path

BASE = Path("data/processed")

CANDIDATE_FILE = BASE / "CSMPA_missing_mapping_candidates.csv"
SUMMARY_FILE = BASE / "CSMPA_semantic_review_summary.csv"

OUTPUT = BASE / "CSMPA_expert_review_queue.csv"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


candidates = read_csv(CANDIDATE_FILE)
summaries = read_csv(SUMMARY_FILE)

summary_lookup = {
    row["process_code"]: row
    for row in summaries
}

results = []

for candidate in candidates:

    code = candidate["process_code"]
    summary = summary_lookup.get(code)

    if summary is None:
        continue

    preferred = [
        x.strip().upper()
        for x in summary["preferred_candidates"].split(";")
        if x.strip()
    ]

    subcategory = candidate["csf_subcategory"].strip().upper()

    decision = summary["decision"]

    if decision == "REJECT":
        candidate_status = "REJECT"

    elif subcategory in preferred:
        candidate_status = "NEEDS_REVIEW"

    else:
        candidate_status = "NOT_SELECTED"

    results.append({
        "process_code": code,
        "process_name": candidate["process_name"],
        "csf_subcategory": subcategory,
        "csf_statement": candidate["csf_statement"],
        "similarity_score": candidate["similarity_score"],
        "initial_decision": decision,
        "candidate_status": candidate_status,
        "expert_decision": "",
        "expert_notes": "",
        "reviewer": "",
        "review_date": ""
    })


fields = [
    "process_code",
    "process_name",
    "csf_subcategory",
    "csf_statement",
    "similarity_score",
    "initial_decision",
    "candidate_status",
    "expert_decision",
    "expert_notes",
    "reviewer",
    "review_date"
]

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)


print("=" * 60)
print("EXPERT REVIEW QUEUE")
print("=" * 60)

print("Total candidates:", len(results))

for status in [
    "NEEDS_REVIEW",
    "REJECT",
    "NOT_SELECTED"
]:
    count = sum(
        row["candidate_status"] == status
        for row in results
    )
    print(status, ":", count)

print("\nExpert decisions: NOT YET PERFORMED")
print("Output:", OUTPUT)
print("\nEXPORT COMPLETED")

