
import csv
from pathlib import Path
from collections import Counter

FILES = [
    Path("data/processed/NIST_SP800_53_inventory.csv"),
    Path("data/processed/NIST_CSF_2_inventory.csv")
]

for path in FILES:
    print("\n" + "=" * 60)
    print("DATASET:", path.name)
    print("=" * 60)

    if not path.exists():
        print("ERROR: File not found:", path)
        continue

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    print("Total records:", len(rows))
    print("Columns:", reader.fieldnames)

    columns = reader.fieldnames or []

    print("\nMissing values:")
    for column in columns:
        missing = sum(
            1 for row in rows
            if row.get(column) is None
            or row.get(column, "").strip() == ""
        )
        print(column, ":", missing)

    print("\nDuplicate IDs:")
    ids = [row.get("id", "").strip() for row in rows]
    id_counts = Counter(ids)

    duplicates = {
        key: count
        for key, count in id_counts.items()
        if key and count > 1
    }

    print("Duplicate ID count:", sum(duplicates.values()))
    print("Duplicate ID groups:", len(duplicates))

    if duplicates:
        print("Duplicate details:")
        for key, count in duplicates.items():
            print(key, ":", count)

    print("\nDuplicate rows:")
    seen = set()
    duplicate_rows = 0

    for row in rows:
        key = tuple(row.get(col, "") for col in columns)
        if key in seen:
            duplicate_rows += 1
        else:
            seen.add(key)

    print("Duplicate rows:", duplicate_rows)

    print("\nRecord types:")
    types = Counter(row.get("type", "") for row in rows)

    for item_type, count in types.items():
        print(item_type, ":", count)

    print("\nQUALITY CHECK COMPLETED")
