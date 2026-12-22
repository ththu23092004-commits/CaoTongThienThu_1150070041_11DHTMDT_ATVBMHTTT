
import csv
from pathlib import Path
from collections import defaultdict

BASE = Path("data/processed")

REPLACEMENTS = BASE / "CSMPA_withdrawn_replacement_audit.csv"
CROSSWALK = BASE / "NIST_CSF2_SP80053_crosswalk.csv"

OUTPUT = BASE / "CSMPA_replacement_crosswalk_audit.csv"


def read_csv(path):
    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


replacements = read_csv(REPLACEMENTS)
crosswalk = read_csv(CROSSWALK)

# Build target Subcategory -> SP 800-53 controls
control_lookup = defaultdict(set)

for row in crosswalk:
    code = row["csf_subcategory"].strip()
    control = row["sp80053_control"].strip()

    if code and control:
        control_lookup[code].add(control)

results = []

for row in replacements:
    target = row["replacement_code"].strip()

    if not target:
        status = "NO_REPLACEMENT_RECORDED"
        controls = []
    elif target in control_lookup:
        status = "HAS_SP80053_REFERENCES"
        controls = sorted(control_lookup[target])
    else:
        status = "NO_SP80053_REFERENCE_IN_EXTRACTED_FILE"
        controls = []

    results.append({
        "process_code": row["process_code"],
        "old_subcategory": row["old_subcategory"],
        "replacement_code": target,
        "replacement_status": row["replacement_status"],
        "crosswalk_status": status,
        "sp80053_control_count": len(controls),
        "sp80053_controls": "; ".join(controls)
    })

fields = list(results[0].keys())

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

from collections import Counter

counts = Counter(
    row["crosswalk_status"] for row in results
)

print("=" * 60)
print("REPLACEMENT CROSSWALK AUDIT")
print("=" * 60)

print("Total records:", len(results))

for status, count in counts.items():
    print(status, ":", count)

print("\nDetailed results:")

for row in results:
    print(
        row["process_code"],
        "|",
        row["old_subcategory"],
        "->",
        row["replacement_code"] or "NONE",
        "| Controls:",
        row["sp80053_control_count"],
        "|",
        row["crosswalk_status"]
    )

print("\nOutput:", OUTPUT)
print("AUDIT COMPLETED")

