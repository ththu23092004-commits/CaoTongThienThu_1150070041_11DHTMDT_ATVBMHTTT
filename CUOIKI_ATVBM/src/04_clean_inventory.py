
import csv
from pathlib import Path

INPUTS = [
    Path("data/processed/NIST_SP800_53_inventory.csv"),
    Path("data/processed/NIST_CSF_2_inventory.csv")
]

OUTPUT = Path("data/processed/cleaned")
OUTPUT.mkdir(parents=True, exist_ok=True)

for source in INPUTS:
    with source.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fields = reader.fieldnames

    cleaned = []

    for row in rows:
        record = {
            key: (value.strip() if value is not None else "")
            for key, value in row.items()
        }

        # Không tự điền parent cho nhóm gốc.
        # Giữ nguyên giá trị rỗng nếu không có parent.

        if not record["standard"] or not record["id"] \
                or not record["title"] or not record["type"]:
            continue

        cleaned.append(record)

    destination = OUTPUT / source.name

    with destination.open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(cleaned)

    print("\nDataset:", source.name)
    print("Before cleaning:", len(rows))
    print("After cleaning:", len(cleaned))
    print("Removed:", len(rows) - len(cleaned))
    print("Saved:", destination)

print("\nDATA CLEANING COMPLETED")

