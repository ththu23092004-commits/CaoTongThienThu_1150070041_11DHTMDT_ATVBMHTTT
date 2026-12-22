
import csv
import re
from pathlib import Path
from collections import Counter

CROSSWALK = Path(
    "data/processed/NIST_CSF2_SP80053_crosswalk.csv"
)

INVENTORY = Path(
    "data/processed/cleaned/NIST_SP800_53_inventory.csv"
)

OUTPUT = Path(
    "data/processed/NIST_SP80053_validation.csv"
)


def normalize_reference(code):
    """
    Convert NIST reference notation to OSCAL notation.

    AC-01       -> ac-1
    CM-07(02)   -> cm-7.2
    CP-02(08)   -> cp-2.8
    """

    code = code.strip().lower()

    match = re.fullmatch(
        r"([a-z]{2})-(\d+)(?:\((\d+)\))?",
        code
    )

    if not match:
        return code

    family = match.group(1)
    control = str(int(match.group(2)))

    enhancement = match.group(3)

    if enhancement:
        enhancement = str(int(enhancement))
        return f"{family}-{control}.{enhancement}"

    return f"{family}-{control}"


# Load inventory
with INVENTORY.open(
    encoding="utf-8-sig",
    newline=""
) as f:
    inventory = list(csv.DictReader(f))

lookup = {
    row["id"].strip().lower(): row
    for row in inventory
    if row["type"] != "group"
}

# Load crosswalk
with CROSSWALK.open(
    encoding="utf-8-sig",
    newline=""
) as f:
    crosswalk = list(csv.DictReader(f))

results = []

for row in crosswalk:
    original_code = row["sp80053_control"].strip()
    normalized = normalize_reference(original_code)

    matched = lookup.get(normalized)

    results.append({
        "csf_subcategory": row["csf_subcategory"],
        "sp80053_original": original_code,
        "sp80053_normalized": normalized,
        "matched": bool(matched),
        "inventory_id": matched["id"] if matched else "",
        "inventory_title": matched["title"] if matched else "",
        "inventory_type": matched["type"] if matched else ""
    })


# Export audit
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w",
    encoding="utf-8-sig",
    newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=list(results[0].keys())
    )
    writer.writeheader()
    writer.writerows(results)


matched_count = sum(
    1 for row in results if row["matched"]
)

unmatched_count = len(results) - matched_count

unique_references = set(
    row["sp80053_normalized"] for row in results
)

unique_matched = set(
    row["sp80053_normalized"]
    for row in results if row["matched"]
)

unique_unmatched = sorted(
    set(
        row["sp80053_normalized"]
        for row in results if not row["matched"]
    )
)

print("=" * 60)
print("SP 800-53 CROSSWALK VALIDATION - NORMALIZED")
print("=" * 60)

print("Total mapping records:", len(results))
print("Unique control references:", len(unique_references))
print("Matched records:", matched_count)
print("Unmatched records:", unmatched_count)

if results:
    print(
        "Record match rate: {:.2f}%".format(
            matched_count / len(results) * 100
        )
    )

print("Unique matched controls:", len(unique_matched))
print("Unique unmatched controls:", len(unique_unmatched))

print("\nUnmatched unique control codes:")

for code in unique_unmatched:
    print("-", code)

print("\nMatched inventory types:")

types = Counter(
    row["inventory_type"]
    for row in results if row["matched"]
)

for name, count in types.items():
    print(name, ":", count)

print("\nOutput:", OUTPUT)
print("VALIDATION COMPLETED")
