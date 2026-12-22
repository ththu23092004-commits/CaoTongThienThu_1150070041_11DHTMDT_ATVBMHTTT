
import csv
from pathlib import Path
from collections import Counter

BASE = Path("data/processed")

CROSSWALK_FILE = BASE / "NIST_CSF2_SP80053_crosswalk.csv"
ACTIVE_FILE = BASE / "CSMPA_mapping_active.csv"

OUTPUT = BASE / "CSMPA_CSF_SP80053_crosswalk_audit.csv"


def read_csv(path):
    with path.open(
        encoding="utf-8-sig",
        newline=""
    ) as f:
        return list(csv.DictReader(f))


crosswalk = read_csv(CROSSWALK_FILE)
active = read_csv(ACTIVE_FILE)

# Normalize codes
def normalize(value):
    return str(value).strip().upper().replace("_", "-")


# Build official reference pairs
official_pairs = set()

for row in crosswalk:
    csf = normalize(row["csf_subcategory"])
    control = normalize(row["sp80053_control"])

    if csf and control:
        official_pairs.add((csf, control))


results = []

status_counts = Counter()

for row in active:

    process = row["process_code"]
    csf = normalize(row["subcategory_code"])

    controls = [
        normalize(x)
        for x in row["sp80053_controls"].split(";")
        if x.strip()
    ]

    for control in controls:

        matched = (csf, control) in official_pairs

        status = (
            "FOUND_IN_NIST_CROSSWALK"
            if matched
            else "NOT_FOUND_IN_NIST_CROSSWALK"
        )

        status_counts[status] += 1

        results.append({
            "process_code": process,
            "process_name": row["process_name"],
            "csf_subcategory": csf,
            "sp80053_control": control,
            "crosswalk_status": status
        })


fields = [
    "process_code",
    "process_name",
    "csf_subcategory",
    "sp80053_control",
    "crosswalk_status"
]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:

    writer = csv.DictWriter(
        f, fieldnames=fields
    )

    writer.writeheader()
    writer.writerows(results)


total = len(results)
matched = status_counts["FOUND_IN_NIST_CROSSWALK"]
unmatched = status_counts["NOT_FOUND_IN_NIST_CROSSWALK"]

print("=" * 60)
print("CSMPA - NIST CSF 2.0 - SP 800-53 AUDIT")
print("=" * 60)

print("Active mapping records:", len(active))
print("Official crosswalk pairs:", len(official_pairs))
print("Total control references checked:", total)
print("Found:", matched)
print("Not found:", unmatched)

if total:
    print(
        "Reference match rate:",
        round(matched / total * 100, 2),
        "%"
    )

print("\nSTATUS DETAILS")

for status, count in status_counts.items():
    print(status, ":", count)

print("\nOutput:", OUTPUT)
print("AUDIT COMPLETED")

