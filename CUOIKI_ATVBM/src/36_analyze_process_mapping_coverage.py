
import csv
from pathlib import Path
from collections import defaultdict

BASE = Path("data/processed")

PROCESS_FILE = BASE / "CSMPA_36_processes.csv"
ACTIVE_FILE = BASE / "CSMPA_mapping_active.csv"
AUDIT_FILE = BASE / "CSMPA_final_mapping_audit.csv"

OUTPUT_PROCESS = BASE / "CSMPA_process_coverage_final.csv"
OUTPUT_GROUP = BASE / "CSMPA_group_coverage_final.csv"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


processes = read_csv(PROCESS_FILE)
active = read_csv(ACTIVE_FILE)
audit = read_csv(AUDIT_FILE)

# Initialize all 36 processes
stats = {}

for process in processes:
    code = process["code"]

    stats[code] = {
        "process_code": code,
        "process_name": process["name"],
        "process_group": process["group"],
        "active_mapping_records": 0,
        "unique_subcategories": set(),
        "total_control_references": 0,
        "crosswalk_found": 0,
        "valid_not_in_crosswalk": 0,
        "not_in_inventory": 0
    }


# Count active CSF mapping records
for row in active:
    code = row["process_code"]

    if code not in stats:
        continue

    stats[code]["active_mapping_records"] += 1
    stats[code]["unique_subcategories"].add(
        row["subcategory_code"].strip().upper()
    )


# Count control reference audit results
for row in audit:
    code = row["process_code"]

    if code not in stats:
        continue

    item = stats[code]

    item["total_control_references"] += 1

    status = row["audit_status"]

    if status == "FOUND_IN_NIST_CROSSWALK":
        item["crosswalk_found"] += 1

    elif status == "VALID_CONTROL_NOT_IN_CROSSWALK":
        item["valid_not_in_crosswalk"] += 1

    elif status == "CONTROL_NOT_FOUND_IN_INVENTORY":
        item["not_in_inventory"] += 1


# Process-level output
process_results = []

for code, item in stats.items():

    total = item["total_control_references"]

    crosswalk_rate = (
        item["crosswalk_found"] / total * 100
        if total else 0
    )

    inventory_valid = (
        (
            item["crosswalk_found"]
            + item["valid_not_in_crosswalk"]
        ) / total * 100
        if total else 0
    )

    process_results.append({
        "process_code": code,
        "process_name": item["process_name"],
        "process_group": item["process_group"],
        "active_mapping_records": item["active_mapping_records"],
        "unique_subcategories": len(item["unique_subcategories"]),
        "total_control_references": total,
        "crosswalk_found": item["crosswalk_found"],
        "valid_not_in_crosswalk": item["valid_not_in_crosswalk"],
        "not_in_inventory": item["not_in_inventory"],
        "crosswalk_match_rate": round(crosswalk_rate, 2),
        "inventory_validity_rate": round(inventory_valid, 2)
    })


process_fields = list(process_results[0].keys())

with OUTPUT_PROCESS.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=process_fields)
    writer.writeheader()
    writer.writerows(process_results)


# Group-level aggregation
groups = defaultdict(lambda: {
    "process_count": 0,
    "mapped_processes": 0,
    "active_mapping_records": 0,
    "total_control_references": 0,
    "crosswalk_found": 0,
    "valid_not_in_crosswalk": 0,
    "not_in_inventory": 0
})

for item in process_results:

    group = groups[item["process_group"]]

    group["process_count"] += 1

    if item["active_mapping_records"] > 0:
        group["mapped_processes"] += 1

    for field in [
        "active_mapping_records",
        "total_control_references",
        "crosswalk_found",
        "valid_not_in_crosswalk",
        "not_in_inventory"
    ]:
        group[field] += item[field]


group_results = []

for name, item in groups.items():

    total = item["total_control_references"]

    group_results.append({
        "process_group": name,
        "process_count": item["process_count"],
        "mapped_processes": item["mapped_processes"],
        "unmapped_processes": (
            item["process_count"] - item["mapped_processes"]
        ),
        "active_mapping_records": item["active_mapping_records"],
        "total_control_references": total,
        "crosswalk_found": item["crosswalk_found"],
        "valid_not_in_crosswalk": item["valid_not_in_crosswalk"],
        "not_in_inventory": item["not_in_inventory"],
        "crosswalk_match_rate": round(
            item["crosswalk_found"] / total * 100, 2
        ) if total else 0
    })


group_fields = list(group_results[0].keys())

with OUTPUT_GROUP.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=group_fields)
    writer.writeheader()
    writer.writerows(group_results)


# Console report
print("=" * 65)
print("CSMPA PROCESS COVERAGE ANALYSIS")
print("=" * 65)

print("Total processes:", len(process_results))

mapped = sum(
    x["active_mapping_records"] > 0
    for x in process_results
)

print("Processes with active mapping:", mapped)
print("Processes without active mapping:", len(process_results) - mapped)

print("\nGROUP RESULTS")

for row in group_results:
    print(
        row["process_group"],
        "| Processes:", row["process_count"],
        "| Mapped:", row["mapped_processes"],
        "| Controls:", row["total_control_references"],
        "| Crosswalk:", str(row["crosswalk_match_rate"]) + "%"
    )

print("\nTOP 5 PROCESSES BY CONTROL REFERENCES")

top = sorted(
    process_results,
    key=lambda x: x["total_control_references"],
    reverse=True
)[:5]

for row in top:
    print(
        row["process_code"],
        "|",
        row["process_name"],
        "| Controls:",
        row["total_control_references"]
    )

print("\nOUTPUTS:")
print(OUTPUT_PROCESS)
print(OUTPUT_GROUP)

print("\nPROCESS COVERAGE ANALYSIS COMPLETED")

