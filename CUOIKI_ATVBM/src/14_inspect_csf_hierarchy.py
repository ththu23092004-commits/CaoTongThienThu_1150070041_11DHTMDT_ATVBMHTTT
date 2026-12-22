
import csv
from pathlib import Path
from collections import Counter

FILE = Path(
    "data/processed/cleaned/NIST_CSF_2_inventory.csv"
)

with FILE.open(
    "r", encoding="utf-8-sig", newline=""
) as f:
    rows = list(csv.DictReader(f))

print("=" * 55)
print("NIST CSF 2.0 HIERARCHY INSPECTION")
print("=" * 55)

types = Counter(row["type"] for row in rows)

print("\nRecord types:")
for name, count in types.items():
    print(name, ":", count)

print("\nCategory samples:")

for row in rows:
    if row["type"] == "category":
        print(
            "ID:", row["id"],
            "| Parent:", row["parent"],
            "| Title:", row["title"]
        )

print("\nSubcategory samples:")

for row in rows:
    if row["type"] == "subcategory":
        print(
            "ID:", row["id"],
            "| Parent:", row["parent"],
            "| Title:", row["title"]
        )

print("\nParent relationship examples:")

for row in rows:
    if row["type"] == "subcategory":
        print(row["parent"], "->", row["id"])
        if row["id"] == "GV.OC-01":
            break

print("\nHIERARCHY INSPECTION COMPLETED")

