
import csv
from pathlib import Path

BASE = Path("data/processed")


def read_csv(name):
    with (BASE / name).open(
        encoding="utf-8-sig",
        newline=""
    ) as f:
        return list(csv.DictReader(f))


processes = read_csv("CSMPA_36_processes.csv")
coverage = read_csv("CSMPA_process_coverage_final.csv")
active = read_csv("CSMPA_mapping_active.csv")
lifecycle = read_csv("CSMPA_lifecycle_aware_mapping.csv")
audit = read_csv("CSMPA_final_mapping_audit.csv")
queue = read_csv("CSMPA_expert_review_queue.csv")
summary = read_csv("CSMPA_final_mapping_summary.csv")

checks = []

def check(name, condition, detail):
    checks.append({
        "check": name,
        "status": "PASS" if condition else "FAIL",
        "detail": detail
    })


check(
    "Process inventory",
    len(processes) == 36 and
    len(set(x["code"] for x in processes)) == 36,
    f"{len(processes)} processes"
)

check(
    "Active mapping count",
    len(active) == 174,
    f"{len(active)} active records"
)

check(
    "Active mapped processes",
    sum(int(x["active_mapping_records"]) > 0
        for x in coverage) == 24,
    "Expected 24/36"
)

check(
    "Lifecycle mapping count",
    len(lifecycle) == 212,
    f"{len(lifecycle)} lifecycle records"
)

check(
    "Final audit references",
    len(audit) == 1139,
    f"{len(audit)} references"
)

statuses = {
    x["audit_status"]: int(x["reference_count"])
    for x in summary
}

check(
    "Crosswalk match count",
    statuses.get("FOUND_IN_NIST_CROSSWALK") == 1102,
    str(statuses.get("FOUND_IN_NIST_CROSSWALK"))
)

check(
    "Valid controls outside crosswalk",
    statuses.get("VALID_CONTROL_NOT_IN_CROSSWALK") == 37,
    str(statuses.get("VALID_CONTROL_NOT_IN_CROSSWALK"))
)

check(
    "Missing inventory controls",
    statuses.get("CONTROL_NOT_FOUND_IN_INVENTORY") == 0,
    str(statuses.get("CONTROL_NOT_FOUND_IN_INVENTORY"))
)

check(
    "Expert review queue",
    len(queue) == 60,
    f"{len(queue)} candidates"
)

check(
    "Expert validation not performed",
    sum(bool(x["expert_decision"].strip())
        for x in queue) == 0,
    "0 expert decisions"
)

output = BASE / "CSMPA_final_consistency_report.csv"

with output.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["check", "status", "detail"]
    )
    writer.writeheader()
    writer.writerows(checks)

print("=" * 60)
print("FINAL RESEARCH CONSISTENCY CHECK")
print("=" * 60)

for item in checks:
    print(
        item["status"],
        "|",
        item["check"],
        "|",
        item["detail"]
    )

passed = sum(x["status"] == "PASS" for x in checks)

print("\nPassed:", passed)
print("Failed:", len(checks) - passed)

print("\nOutput:", output)

print(
    "\nOVERALL:",
    "PASS" if passed == len(checks) else "REVIEW REQUIRED"
)

