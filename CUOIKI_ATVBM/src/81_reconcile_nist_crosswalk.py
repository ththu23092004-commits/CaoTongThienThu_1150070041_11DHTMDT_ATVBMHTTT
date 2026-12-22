
from pathlib import Path
import re
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed"
TABLES = BASE / "results" / "tables"

TABLES.mkdir(parents=True, exist_ok=True)

SOURCE = DATA / "NIST_CSF2_SP80053_crosswalk.csv"
VALIDATED = TABLES / "Table_12_Final_NIST_Control_Crosswalk.csv"


def normalize_reference(code):
    code = str(code).strip().lower()

    match = re.fullmatch(
        r"([a-z]{2})-(\d+)(?:\((\d+)\))?",
        code
    )

    if not match:
        return code

    family, control, enhancement = match.groups()
    control = str(int(control))

    if enhancement:
        return f"{family}-{control}.{int(enhancement)}"

    return f"{family}-{control}"


if not SOURCE.exists():
    raise FileNotFoundError(f"Missing source: {SOURCE}")

if not VALIDATED.exists():
    raise FileNotFoundError(f"Missing validated crosswalk: {VALIDATED}")


raw = pd.read_csv(SOURCE, dtype=str).fillna("")
val = pd.read_csv(VALIDATED, dtype=str).fillna("")

raw["normalized_reference"] = (
    raw["sp80053_control"].map(normalize_reference)
)

val["normalized_reference"] = (
    val["sp80053_normalized"].map(normalize_reference)
)

lookup = val.set_index(
    ["csf_subcategory", "normalized_reference"],
    drop=False
)

records = []

for _, row in raw.iterrows():

    key = (
        row["csf_subcategory"],
        row["normalized_reference"]
    )

    if key in lookup.index:

        match = lookup.loc[key]

        if isinstance(match, pd.DataFrame):
            match = match.iloc[0]

        status = match["final_status"]

        inventory_id = match.get("inventory_id", "")
        inventory_title = match.get("inventory_title", "")
        inventory_type = match.get("inventory_type", "")
        control_id = match.get("control_id", "")

    else:

        status = "FAMILY_LEVEL_REFERENCE_NOT_CONTROL_ID"

        inventory_id = ""
        inventory_title = ""
        inventory_type = ""
        control_id = ""

    records.append({
        "csf_subcategory": row["csf_subcategory"],
        "sp80053_original": row["sp80053_control"],
        "normalized_reference": row["normalized_reference"],
        "validation_status": status,
        "inventory_id": inventory_id,
        "inventory_title": inventory_title,
        "inventory_type": inventory_type,
        "control_id": control_id
    })


result = pd.DataFrame(records)

summary = (
    result.groupby("validation_status")
    .size()
    .reset_index(name="relationship_rows")
)

summary["percentage"] = (
    summary["relationship_rows"] / len(result) * 100
).round(2)


result.to_csv(
    TABLES / "Table_61_NIST_CSF2_SP80053_Reconciled.csv",
    index=False,
    encoding="utf-8-sig"
)

summary.to_csv(
    TABLES / "Table_62_NIST_CSF2_SP80053_Reconciliation_Summary.csv",
    index=False,
    encoding="utf-8-sig"
)


print("=" * 68)
print("NIST CSF 2.0 -> SP 800-53 CROSSWALK RECONCILIATION")
print("=" * 68)

print("Source relationship rows:", len(raw))
print("Validated control-level rows:", len(val))

print("\nRECONCILIATION:")
print(summary.to_string(index=False))

print("\nOutputs:")
print(TABLES / "Table_61_NIST_CSF2_SP80053_Reconciled.csv")
print(TABLES / "Table_62_NIST_CSF2_SP80053_Reconciliation_Summary.csv")

print("\nThis is a supplementary NIST extension, not original Appendix C1.")
