
import csv
from pathlib import Path

BASE = Path("data/processed")

PROCESS_FILE = BASE / "CSMPA_36_processes.csv"
COVERAGE_FILE = BASE / "CSMPA_process_coverage_final.csv"
REVIEW_FILE = BASE / "CSMPA_semantic_review_summary.csv"
QUEUE_FILE = BASE / "CSMPA_expert_review_queue.csv"

OUTPUT = BASE / "CSMPA_research_comparison.csv"


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


processes = read_csv(PROCESS_FILE)
coverage = read_csv(COVERAGE_FILE)
reviews = read_csv(REVIEW_FILE)
queue = read_csv(QUEUE_FILE)

total_processes = len(processes)

baseline_mapped = sum(
    int(row["active_mapping_records"]) > 0
    for row in coverage
)

baseline_unmapped = total_processes - baseline_mapped

candidate_processes = sum(
    row["decision"] == "NEEDS_REVIEW"
    for row in reviews
)

rejected_processes = sum(
    row["decision"] == "REJECT"
    for row in reviews
)

candidate_records = sum(
    row["candidate_status"] == "NEEDS_REVIEW"
    for row in queue
)

rejected_records = sum(
    row["candidate_status"] == "REJECT"
    for row in queue
)

not_selected = sum(
    row["candidate_status"] == "NOT_SELECTED"
    for row in queue
)

expert_performed = sum(
    bool(row["expert_decision"].strip())
    for row in queue
)

results = [
    {
        "metric": "Total processes",
        "baseline": total_processes,
        "proposed": total_processes,
        "unit": "processes"
    },
    {
        "metric": "Processes with active mapping",
        "baseline": baseline_mapped,
        "proposed": baseline_mapped,
        "unit": "processes"
    },
    {
        "metric": "Processes without active mapping",
        "baseline": baseline_unmapped,
        "proposed": baseline_unmapped,
        "unit": "processes"
    },
    {
        "metric": "Baseline process coverage",
        "baseline": round(
            baseline_mapped / total_processes * 100, 2
        ),
        "proposed": "",
        "unit": "percent"
    },
    {
        "metric": "Processes with proposed candidates",
        "baseline": 0,
        "proposed": candidate_processes,
        "unit": "processes"
    },
    {
        "metric": "Processes with rejected candidates",
        "baseline": 0,
        "proposed": rejected_processes,
        "unit": "processes"
    },
    {
        "metric": "Proposed candidate records",
        "baseline": 0,
        "proposed": candidate_records,
        "unit": "records"
    },
    {
        "metric": "Rejected candidate records",
        "baseline": 0,
        "proposed": rejected_records,
        "unit": "records"
    },
    {
        "metric": "Not selected candidate records",
        "baseline": 0,
        "proposed": not_selected,
        "unit": "records"
    },
    {
        "metric": "Expert validations performed",
        "baseline": 0,
        "proposed": expert_performed,
        "unit": "records"
    }
]

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["metric", "baseline", "proposed", "unit"]
    )
    writer.writeheader()
    writer.writerows(results)


print("=" * 60)
print("RESEARCH COMPARISON SUMMARY")
print("=" * 60)

print("Total processes:", total_processes)
print("Baseline mapped:", baseline_mapped)
print("Baseline coverage:",
      round(baseline_mapped / total_processes * 100, 2), "%")

print("Proposed candidate processes:", candidate_processes)
print("Proposed candidate records:", candidate_records)
print("Rejected processes:", rejected_processes)
print("Rejected candidate records:", rejected_records)
print("Expert validations:", expert_performed)

print("\nOutput:", OUTPUT)
print("RESEARCH COMPARISON COMPLETED")

