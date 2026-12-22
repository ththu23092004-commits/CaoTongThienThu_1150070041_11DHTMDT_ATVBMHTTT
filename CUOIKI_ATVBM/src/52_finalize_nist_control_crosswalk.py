
import pandas as pd
import re
from pathlib import Path

BASE = Path("data/processed")
OUTPUT = Path("results/tables")
OUTPUT.mkdir(parents=True, exist_ok=True)

mapping = pd.read_csv(BASE / "validated_control_mappings.csv")
inventory = pd.read_csv(BASE / "NIST_SP800_53_inventory.csv")
procedures = pd.read_csv(BASE / "CSMPA_NIST_800_53A_procedures.csv")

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
    return re.sub(
        r"\(\d+\)$",
        "",
        normalize_control_id(value)
    )

mapping["control_id"] = mapping[
    "sp80053_original"
].apply(normalize_control_id)

inventory["control_id"] = inventory[
    "id"
].apply(normalize_control_id)

procedures["control_id"] = procedures[
    "identifier"
].apply(normalize_control_id)

inventory_ids = set(inventory["control_id"])
procedure_ids = set(procedures["control_id"])

procedure_base_ids = set(
    procedures["control_id"].apply(base_control)
)

def classify(control_id):
    if control_id in procedure_ids:
        return "EXACT_PROCEDURE_FOUND"

    if control_id in procedure_base_ids:
        return "BASE_PROCEDURE_FOUND"

    if control_id in inventory_ids:
        return "CONTROL_EXISTS_NO_PROCEDURE"

    return "CONTROL_NOT_FOUND_IN_INVENTORY"

mapping["final_status"] = mapping[
    "control_id"
].apply(classify)

inventory_info = inventory[
    ["control_id", "title", "type"]
].drop_duplicates("control_id")

mapping = mapping.merge(
    inventory_info,
    on="control_id",
    how="left"
)

mapping.rename(
    columns={
        "title": "nist_control_title",
        "type": "nist_control_type"
    },
    inplace=True
)

mapping.to_csv(
    OUTPUT / "Table_12_Final_NIST_Control_Crosswalk.csv",
    index=False,
    encoding="utf-8-sig"
)

summary = (
    mapping["final_status"]
    .value_counts()
    .rename_axis("status")
    .reset_index(name="records")
)

summary["percentage"] = (
    summary["records"] / len(mapping) * 100
).round(2)

summary.to_csv(
    OUTPUT / "Table_12_Final_NIST_Crosswalk_Summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("=" * 65)
print("FINAL NIST CONTROL CROSSWALK - CORRECTED")
print("=" * 65)

print("\nTotal mappings:", len(mapping))
print("\nFinal matching results:")
print(summary.to_string(index=False))

print("\nUNMATCHED CONTROLS:")

print(
    mapping[
        mapping["final_status"] == "CONTROL_EXISTS_NO_PROCEDURE"
    ][
        ["csf_subcategory", "sp80053_original", "nist_control_title"]
    ].to_string(index=False)
)

print("\nOUTPUT FILES:")
print("Table_12_Final_NIST_Control_Crosswalk.csv")
print("Table_12_Final_NIST_Crosswalk_Summary.csv")

print("\nCROSSWALK COMPLETED")
