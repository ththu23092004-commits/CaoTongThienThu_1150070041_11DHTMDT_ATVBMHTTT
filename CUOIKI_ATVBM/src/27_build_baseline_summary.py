
import csv
from pathlib import Path

SOURCE = Path("data/processed/CSMPA_standards_mapping.csv")
OUTPUT = Path("data/processed/baseline_summary.csv")

standards = ["ISM3", "ISO_27022", "NIST_CSF", "COBIT"]

with SOURCE.open(
    encoding="utf-8-sig",
    newline=""
) as f:
    rows = list(csv.DictReader(f))

total = len(rows)

results = []

for standard in standards:
    mapped = sum(
        1 for row in rows
        if row[standard].strip()
    )

    unmapped = total - mapped
    coverage = mapped / total * 100

    results.append({
        "standard": standard,
        "total_processes": total,
        "mapped_processes": mapped,
        "unmapped_processes": unmapped,
        "coverage_percent": round(coverage, 2)
    })

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w",
    encoding="utf-8-sig",
    newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "standard",
            "total_processes",
            "mapped_processes",
            "unmapped_processes",
            "coverage_percent"
        ]
    )
    writer.writeheader()
    writer.writerows(results)

print("=" * 55)
print("ORIGINAL PAPER - BASELINE SUMMARY")
print("=" * 55)

for row in results:
    print(
        row["standard"],
        "| Mapped:", row["mapped_processes"],
        "| Unmapped:", row["unmapped_processes"],
        "| Coverage:", row["coverage_percent"], "%"
    )

print("\nOutput:", OUTPUT)
print("BASELINE EXPORT COMPLETED")

