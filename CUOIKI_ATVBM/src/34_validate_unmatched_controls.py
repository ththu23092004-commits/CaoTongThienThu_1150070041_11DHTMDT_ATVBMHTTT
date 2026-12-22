
import csv
import re
from pathlib import Path
from collections import Counter

BASE = Path("data/processed")

UNMATCHED_FILE = BASE / "CSMPA_crosswalk_unmatched.csv"

INVENTORY_FILE = (
    BASE / "cleaned" /
    "NIST_SP800_53_inventory.csv"
)

OUTPUT = BASE / "CSMPA_unmatched_control_validation.csv"


def read_csv(path):
    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as f:
        return list(csv.DictReader(f))


def normalize_control(value):
    value = str(value).strip().lower()

    # Convert family-number(enhancement) to family-number.enhancement
    match = re.fullmatch(
        r"([a-z]{2})[-_ ]*0*(\d+)"
        r"(?:\((\d+)\)|\.(\d+))?",
        value
    )

    if not match:
        return value

    family, number, parenthetical, dotted = match.groups()

    result = f"{family}-{int(number)}"

    enhancement = parenthetical or dotted

    if enhancement is not None:
        result += f".{int(enhancement)}"

    return result


unmatched = read_csv(UNMATCHED_FILE)
inventory = read_csv(INVENTORY_FILE)

# Create official inventory lookup
inventory_lookup = {}

for row in inventory:

    control_id = normalize_control(row["id"])

    inventory_lookup[control_id] = {
        "title": row["title"],
        "type": row["type"],
        "parent": row["parent"]
    }


results = []
counts = Counter()

for row in unmatched:

    original = row["original_control"]
    normalized = normalize_control(original)

    item = inventory_lookup.get(normalized)

    if item is not None:

        status = "EXISTS_IN_INVENTORY"

        title = item["title"]
        record_type = item["type"]
        parent = item["parent"]

    else:

        status = "NOT_FOUND_IN_INVENTORY"

        title = ""
        record_type = ""
        parent = ""

    counts[status] += 1

    results.append({
        "process_code": row["process_code"],
        "csf_subcategory": row["csf_subcategory"],
        "original_control": original,
        "normalized_control": normalized,
        "inventory_status": status,
        "inventory_title": title,
        "inventory_type": record_type,
        "parent_control": parent
    })


fields = [
    "process_code",
    "csf_subcategory",
    "original_control",
    "normalized_control",
    "inventory_status",
    "inventory_title",
    "inventory_type",
    "parent_control"
]

with OUTPUT.open(
    "w",
    encoding="utf-8-sig",
    newline=""
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=fields
    )

    writer.writeheader()
    writer.writerows(results)


print("=" * 60)
print("UNMATCHED CONTROL INVENTORY VALIDATION")
print("=" * 60)

print("Total unmatched references:", len(results))

for status, count in counts.items():
    print(status, ":", count)

print("\nRECORD TYPES")

types = Counter(
    row["inventory_type"]
    for row in results
    if row["inventory_type"]
)

for record_type, count in types.items():
    print(record_type, ":", count)

print("\nOUTPUT:", OUTPUT)
print("VALIDATION COMPLETED")

