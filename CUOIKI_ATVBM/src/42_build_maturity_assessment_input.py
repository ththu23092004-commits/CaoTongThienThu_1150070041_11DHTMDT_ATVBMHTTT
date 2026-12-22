
import pandas as pd
from pathlib import Path

BASE = Path("data/processed")
OUTPUT = BASE / "CSMPA_maturity_assessment_input.csv"

# Load source data
processes = pd.read_csv(BASE / "CSMPA_36_processes.csv")
delphi = pd.read_csv(BASE / "CSMPA_delphi_validation.csv")

# Keep only required Delphi columns
delphi = delphi[
    ["process_code", "median", "iqr", "validation_status"]
]

# Merge using process codes
df = processes.merge(
    delphi,
    left_on="code",
    right_on="process_code",
    how="left",
    validate="one_to_one"
)

# Remove duplicate join key and rename columns
df = df.drop(columns=["process_code"])

df = df.rename(columns={
    "code": "process_code",
    "name": "process_name",
    "group": "process_group",
    "description": "process_description",
    "validation_status": "delphi_status"
})

# Prepare assessment fields
df["maturity_level"] = pd.NA
df["maturity_name"] = ""
df["process_weight"] = pd.NA
df["assessment_evidence"] = ""
df["assessment_status"] = "NOT_ASSESSED"

columns = [
    "process_code",
    "process_name",
    "process_group",
    "process_description",
    "median",
    "iqr",
    "delphi_status",
    "maturity_level",
    "maturity_name",
    "process_weight",
    "assessment_evidence",
    "assessment_status"
]

df = df[columns]

# Validate output
assert len(df) == 36
assert df["process_code"].is_unique
assert df["delphi_status"].notna().all()

df.to_csv(OUTPUT, index=False, encoding="utf-8-sig")

print("=" * 55)
print("CSMPA MATURITY ASSESSMENT INPUT")
print("=" * 55)
print("Total processes:", len(df))
print("Unique process codes:", df["process_code"].nunique())
print("Delphi accepted:", (df["delphi_status"] == "ACCEPTED").sum())
print("Maturity assessed:", df["maturity_level"].notna().sum())
print("Weights assigned:", df["process_weight"].notna().sum())

print("\nOUTPUT:", OUTPUT)
print("\nMATURITY ASSESSMENT INPUT GENERATED")
