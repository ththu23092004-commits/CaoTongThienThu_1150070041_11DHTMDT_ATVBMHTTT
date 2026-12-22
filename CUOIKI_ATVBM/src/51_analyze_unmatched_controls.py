
import pandas as pd
import re
from pathlib import Path

BASE = Path("data/processed")
OUTPUT = Path("results/tables")
OUTPUT.mkdir(parents=True, exist_ok=True)

mapping = pd.read_csv(
    BASE / "validated_control_mappings.csv",
    encoding="utf-8-sig"
)

procedures = pd.read_csv(
    BASE / "CSMPA_NIST_800_53A_procedures.csv",
    encoding="utf-8-sig"
)

def normalize_control_id(value):
    if pd.isna(value):
        return ""

    value = str(value).strip().lower()

    match = re.match(
        r"^([a-z]{2})\s*-\s*0*(\d+)"
        r"(?:\s*\(\s*0*(\d+)\s*\)|\s*\.\s*0*(\d+))?$",
        value
    )

    if not match:
        return re.sub(r"\s+", "", value)

    family = match.group(1)
    number = int(match.group(2))
    enhancement = match.group(3) or match.group(4)

    result = f"{family}-{number}"

    if enhancement:
        result += f"({int(enhancement)})"

    return result


def base_control(value):
    normalized = normalize_control_id(value)

    return re.sub(r"\(\d+\)$", "", normalized)


# Normalize both datasets
mapping["normalized_id"] = (
    mapping["sp80053_original"].apply(normalize_control_id)
)

mapping["base_id"] = (
    mapping["normalized_id"].apply(base_control)
)

procedures["normalized_id"] = (
    procedures["identifier"].apply(normalize_control_id)
)

procedures["base_id"] = (
    procedures["normalized_id"].apply(base_control)
)

# Build reference sets
exact_ids = set(procedures["normalized_id"])
base_ids = set(procedures["base_id"])

# Classify matches
def classify(row):
    if row["normalized_id"] in exact_ids:
        return "EXACT_MATCH"

    if row["base_id"] in base_ids:
        return "BASE_CONTROL_MATCH"

    return "NO_MATCH"


mapping["diagnostic_status"] = mapping.apply(
    classify,
    axis=1
)

# Save detailed diagnostics
mapping.to_csv(
    OUTPUT / "Table_11_Control_Matching_Normalized.csv",
    index=False,
    encoding="utf-8-sig"
)

# Summary
summary = (
    mapping["diagnostic_status"]
    .value_counts()
    .rename_axis("status")
    .reset_index(name="records")
)

summary["percentage"] = (
    summary["records"] / len(mapping) * 100
).round(2)

summary.to_csv(
    OUTPUT / "Table_11_Control_Matching_Summary.csv",
    index=False,
    encoding="utf-8-sig"
)

# Show unmatched examples
unmatched = mapping[
    mapping["diagnostic_status"] == "NO_MATCH"
]

unmatched.to_csv(
    OUTPUT / "Table_11_Unmatched_Controls.csv",
    index=False,
    encoding="utf-8-sig"
)

# Report
print("=" * 65)
print("NIST CONTROL NORMALIZATION AND MATCHING")
print("=" * 65)

print("\nMapping records:", len(mapping))
print("Unique procedure identifiers:", len(exact_ids))

print("\nMATCHING RESULTS:")
print(summary.to_string(index=False))

print("\nUNMATCHED CONTROL EXAMPLES:")
print(
    unmatched[
        [
            "sp80053_original",
            "sp80053_normalized",
            "normalized_id",
            "diagnostic_status"
        ]
    ].head(20).to_string(index=False)
)

print("\nOUTPUT FILES:")
print("Table_11_Control_Matching_Normalized.csv")
print("Table_11_Control_Matching_Summary.csv")
print("Table_11_Unmatched_Controls.csv")

print("\nNORMALIZATION COMPLETED")
