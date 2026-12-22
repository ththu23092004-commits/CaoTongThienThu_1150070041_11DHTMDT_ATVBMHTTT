
import csv
import re
from pathlib import Path
from collections import Counter

BASE = Path("data/processed")

CROSSWALK_FILE = BASE / "NIST_CSF2_SP80053_crosswalk.csv"
ACTIVE_FILE = BASE / "CSMPA_mapping_active.csv"

OUTPUT = BASE / "CSMPA_crosswalk_normalized_audit.csv"
UNMATCHED_OUTPUT = BASE / "CSMPA_crosswalk_unmatched.csv"


def read_csv(path):
    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as f:
        return list(csv.DictReader(f))


def normalize_csf(value):
    return str(value).strip().upper()


def normalize_control(value):
    value = str(value).strip().upper()

    match = re.fullmatch(
        r"([A-Z]{2})[-_ ]*0*(\d+)(?:\((\d+)\))?",
        value
    )

    if not match:
        return value

    family, number, enhancement = match.groups()

    result = f"{family}-{int(number):02d}"

    if enhancement is not None:
        result += f"({int(enhancement):02d})"

    return result


crosswalk = read_csv(CROSSWALK_FILE)
active = read_csv(ACTIVE_FILE)

# Original and normalized reference pairs
raw_pairs = set()
normalized_pairs = set()

for row in crosswalk:

    csf = normalize_csf(row["csf_subcategory"])
    control = row["sp80053_control"].strip().upper()

    raw_pairs.add((csf, control))

    normalized_pairs.add((
        csf,
        normalize_control(control)
    ))


results = []
unmatched = []

raw_found = 0
normalized_found = 0
total = 0

for row in active:

    csf = normalize_csf(row["subcategory_code"])

    controls = [
        x.strip()
        for x in row["sp80053_controls"].split(";")
        if x.strip()
    ]

    for original_control in controls:

        total += 1

        raw_control = original_control.upper()
        standard_control = normalize_control(original_control)

        raw_match = (csf, raw_control) in raw_pairs

        normalized_match = (
            csf,
            standard_control
        ) in normalized_pairs

        if raw_match:
            raw_found += 1

        if normalized_match:
            normalized_found += 1

        status = (
            "FOUND_AFTER_NORMALIZATION"
            if normalized_match
            else "NOT_FOUND"
        )

        record = {
            "process_code": row["process_code"],
            "csf_subcategory": csf,
            "original_control": original_control,
            "normalized_control": standard_control,
            "raw_match": raw_match,
            "normalized_match": normalized_match,
            "status": status
        }

        results.append(record)

        if not normalized_match:
            unmatched.append(record)


fields = [
    "process_code",
    "csf_subcategory",
    "original_control",
    "normalized_control",
    "raw_match",
    "normalized_match",
    "status"
]

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:

    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)


with UNMATCHED_OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:

    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(unmatched)


print("=" * 60)
print("NORMALIZED CROSSWALK RE-AUDIT")
print("=" * 60)

print("Total references:", total)
print("Raw matched:", raw_found)
print("Normalized matched:", normalized_found)
print("Unmatched after normalization:", len(unmatched))

if total:
    print(
        "Raw match rate:",
        round(raw_found / total * 100, 2), "%"
    )

    print(
        "Normalized match rate:",
        round(normalized_found / total * 100, 2), "%"
    )

print("\nOUTPUT FILES:")
print(OUTPUT)
print(UNMATCHED_OUTPUT)

print("\nRE-AUDIT COMPLETED")

