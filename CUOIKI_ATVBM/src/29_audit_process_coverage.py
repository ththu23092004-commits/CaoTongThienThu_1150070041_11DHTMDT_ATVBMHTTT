
import csv
from pathlib import Path

BASE = Path("data/processed")

PROCESS_FILE = BASE / "CSMPA_36_processes.csv"
ACTIVE_FILE = BASE / "CSMPA_mapping_active.csv"
LIFECYCLE_FILE = BASE / "CSMPA_lifecycle_aware_mapping.csv"

OUTPUT = BASE / "CSMPA_process_coverage_audit.csv"


def read_csv(path):
    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


processes = read_csv(PROCESS_FILE)
active = read_csv(ACTIVE_FILE)
lifecycle = read_csv(LIFECYCLE_FILE)

active_counts = {}
replacement_counts = {}
unresolved_counts = {}

for row in active:
    code = row["process_code"]
    active_counts[code] = active_counts.get(code, 0) + 1

for row in lifecycle:
    code = row["process_code"]
    origin = row["mapping_origin"]

    if origin == "REPLACEMENT_CANDIDATE":
        replacement_counts[code] = (
            replacement_counts.get(code, 0) + 1
        )

    elif origin == "UNRESOLVED_WITHDRAWN":
        unresolved_counts[code] = (
            unresolved_counts.get(code, 0) + 1
        )

results = []

for process in processes:
    code = process["code"]

    active_count = active_counts.get(code, 0)
    replacement_count = replacement_counts.get(code, 0)
    unresolved_count = unresolved_counts.get(code, 0)

    if active_count > 0:
        status = "HAS_ACTIVE_MAPPING"
    elif replacement_count > 0:
        status = "REPLACEMENT_ONLY"
    else:
        status = "NO_ACTIVE_MAPPING"

    results.append({
        "process_code": code,
        "process_name": process["name"],
        "process_group": process["group"],
        "active_records": active_count,
        "replacement_candidates": replacement_count,
        "unresolved_records": unresolved_count,
        "coverage_status": status,
        "review_status": "PENDING"
    })

fields = list(results[0].keys())

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

print("=" * 65)
print("CSMPA PROCESS COVERAGE AUDIT")
print("=" * 65)

print("Total processes:", len(results))
print(
    "Processes with active mapping:",
    sum(r["active_records"] > 0 for r in results)
)
print(
    "Processes without active mapping:",
    sum(r["active_records"] == 0 for r in results)
)

print("\nPROCESS DETAILS")

for row in results:
    print(
        row["process_code"],
        "| Active:", row["active_records"],
        "| Replacement:", row["replacement_candidates"],
        "| Unresolved:", row["unresolved_records"],
        "|", row["coverage_status"]
    )

print("\nOUTPUT:", OUTPUT)
print("AUDIT COMPLETED")

