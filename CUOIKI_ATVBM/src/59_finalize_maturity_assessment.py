
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed"
TABLES = BASE / "results" / "tables"

process_file = DATA / "CSMPA_36_processes.csv"
maturity_file = DATA / "Appendix_D_Maturity_Levels.csv"
input_file = TABLES / "Table_23_Maturity_Assessment_Input.csv"

print("=" * 65)
print("CSMPA MATURITY ASSESSMENT REPRODUCTION")
print("=" * 65)

for path in [process_file, maturity_file, input_file]:
    if not path.exists():
        raise FileNotFoundError(f"Missing source: {path}")

processes = pd.read_csv(process_file, dtype=str)
levels = pd.read_csv(maturity_file)
assessment = pd.read_csv(input_file)

# Remove duplicated column names
processes = processes.loc[:, ~processes.columns.duplicated()]
assessment = assessment.loc[:, ~assessment.columns.duplicated()]

def find_column(df, candidates):
    for col in candidates:
        if col in df.columns:
            return col
    raise ValueError(
        f"Cannot find any of these columns: {candidates}"
    )

# Standardize process source
code_col = find_column(processes, ["code", "process_code"])
name_col = find_column(processes, ["name", "process_name"])
group_col = find_column(
    processes, ["group", "process_group"]
)

description_col = next(
    (c for c in ["description", "process_description"]
     if c in processes.columns),
    None
)

process_base = pd.DataFrame({
    "process_code": processes[code_col].astype(str).str.strip(),
    "process_name": processes[name_col].astype(str).str.strip(),
    "process_group": processes[group_col].astype(str).str.strip()
})

if description_col:
    process_base["process_description"] = (
        processes[description_col].fillna("")
    )
else:
    process_base["process_description"] = ""

if process_base["process_code"].duplicated().any():
    raise ValueError("Duplicate process codes in original process source")

# Select assessment data without duplicate identity columns
assessment = assessment.loc[
    :, ~assessment.columns.duplicated()
].copy()

if "process_code" not in assessment.columns:
    raise ValueError("Missing process_code in assessment input")

keep_columns = [
    c for c in [
        "process_code", "median", "iqr",
        "delphi_status", "pm", "pw",
        "assessment_evidence"
    ]
    if c in assessment.columns
]

assessment_data = assessment[keep_columns].copy()
assessment_data["process_code"] = (
    assessment_data["process_code"].astype(str).str.strip()
)

assessment_data = assessment_data.drop_duplicates(
    subset=["process_code"]
)

# Merge using one authoritative process identity source
result = process_base.merge(
    assessment_data,
    on="process_code",
    how="left",
    validate="one_to_one"
)

# Keep actual assessment values unfilled
for col in ["pm", "pw"]:
    if col not in result.columns:
        result[col] = pd.NA

result["assessment_status"] = "PENDING_REAL_ASSESSMENT"
result["assessment_evidence"] = (
    result["assessment_evidence"].fillna("")
)
result["assessor"] = ""

# Preserve Delphi results as separate evidence
result = result.rename(columns={
    "median": "delphi_median",
    "iqr": "delphi_iqr"
})

# Validate six maturity levels
required_level_columns = ["level", "maturity_name"]

missing = [
    c for c in required_level_columns
    if c not in levels.columns
]

if missing:
    raise ValueError(f"Missing maturity level columns: {missing}")

levels = levels.drop_duplicates(subset=["level"])
levels = levels.sort_values("level")

if len(levels) != 6:
    raise ValueError(
        f"Expected 6 maturity levels, found {len(levels)}"
    )

# Validate 36 processes and group distribution
expected_groups = {
    "Strategic": 6,
    "Tactical": 11,
    "Operational": 19
}

if len(result) != 36:
    raise ValueError(
        f"Expected 36 processes, found {len(result)}"
    )

actual_groups = result["process_group"].value_counts().to_dict()

if actual_groups != expected_groups:
    raise ValueError(
        f"Unexpected process distribution: {actual_groups}"
    )

if result["process_code"].duplicated().any():
    raise ValueError("Duplicate process codes after merge")

# Export maturity definitions
levels.to_csv(
    TABLES / "Table_32_Maturity_Level_Definitions.csv",
    index=False,
    encoding="utf-8-sig"
)

# Export final assessment input
output_columns = [
    "process_code",
    "process_name",
    "process_group",
    "process_description",
    "delphi_median",
    "delphi_iqr",
    "pm",
    "pw",
    "assessment_status",
    "assessment_evidence",
    "assessor"
]

result = result[output_columns]

result.to_csv(
    TABLES / "Table_33_Final_Maturity_Assessment_Input.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nMATURITY LEVELS")
print(levels[["level", "maturity_name"]].to_string(index=False))

print("\nPROCESS DISTRIBUTION")
print(result.groupby("process_group").size().to_string())

print("\nASSESSMENT STATUS")
print("Total processes:", len(result))
print("PM assessed:", result["pm"].notna().sum())
print("PW assigned:", result["pw"].notna().sum())

print("\nOUTPUT FILES:")
print(TABLES / "Table_32_Maturity_Level_Definitions.csv")
print(TABLES / "Table_33_Final_Maturity_Assessment_Input.csv")

print("\nVALIDATION: PASSED")
print("No maturity scores or weights fabricated.")
print("MATURITY ASSESSMENT REPRODUCTION COMPLETED")
