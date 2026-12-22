
import csv
from pathlib import Path
from collections import Counter

BASE = Path("data/processed")

FILES = {
    "active": BASE / "CSMPA_mapping_active.csv",
    "withdrawn": BASE / "CSMPA_mapping_withdrawn.csv",
    "replacement": BASE / "CSMPA_replacement_crosswalk_audit.csv",
    "crosswalk": BASE / "NIST_CSF2_SP80053_crosswalk.csv"
}

OUTPUT = BASE / "CSMPA_lifecycle_aware_mapping.csv"


def read_csv(path):
    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


for name, path in FILES.items():
    if not path.exists():
        raise FileNotFoundError(path)

active = read_csv(FILES["active"])
withdrawn = read_csv(FILES["withdrawn"])
replacement = read_csv(FILES["replacement"])
crosswalk = read_csv(FILES["crosswalk"])

# Build lookup for replacement target descriptions
replacement_lookup = {}

# Build target -> unique SP 800-53 controls
control_lookup = {}

for row in crosswalk:
    code = row["csf_subcategory"].strip()
    control = row["sp80053_control"].strip()

    if code and control:
        control_lookup.setdefault(code, set()).add(control)

results = []

# 1. Preserve currently active original mappings
for row in active:
    results.append({
        "process_code": row["process_code"],
        "original_subcategory": row["subcategory_code"],
        "effective_subcategory": row["subcategory_code"],
        "sp80053_controls": row["sp80053_controls"],
        "mapping_origin": "ORIGINAL_ACTIVE",
        "review_status": "PENDING"
    })

# 2. Add replacement candidates
for row in replacement:
    target = row["replacement_code"].strip()

    if target:
        controls = sorted(control_lookup.get(target, set()))

        results.append({
            "process_code": row["process_code"],
            "original_subcategory": row["old_subcategory"],
            "effective_subcategory": target,
            "sp80053_controls": "; ".join(controls),
            "mapping_origin": "REPLACEMENT_CANDIDATE",
            "review_status": "PENDING"
        })

    else:
        results.append({
            "process_code": row["process_code"],
            "original_subcategory": row["old_subcategory"],
            "effective_subcategory": "",
            "sp80053_controls": "",
            "mapping_origin": "UNRESOLVED_WITHDRAWN",
            "review_status": "PENDING"
        })

fields = [
    "process_code",
    "original_subcategory",
    "effective_subcategory",
    "sp80053_controls",
    "mapping_origin",
    "review_status"
]

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

counts = Counter(
    row["mapping_origin"] for row in results
)

print("=" * 60)
print("LIFECYCLE-AWARE MAPPING")
print("=" * 60)

print("Total records:", len(results))

for name, count in counts.items():
    print(name, ":", count)

print("Unique processes:", len(set(
    row["process_code"] for row in results
)))

print("Review status: PENDING")
print("Output:", OUTPUT)
print("BUILD COMPLETED")

