
import pandas as pd
from pathlib import Path

BASE = Path("data/processed")
OUTPUT = Path("results/tables")

OUTPUT.mkdir(parents=True, exist_ok=True)

PROCESS_FILE = BASE / "CSMPA_36_processes.csv"
DELPHI_FILE = BASE / "Appendix_A_Delphi_Round3.csv"

# Load source data
processes = pd.read_csv(PROCESS_FILE)
delphi = pd.read_csv(DELPHI_FILE)

# Remove accidental duplicate columns
processes = processes.loc[:, ~processes.columns.duplicated()]
delphi = delphi.loc[:, ~delphi.columns.duplicated()]

# Validate required fields
required_process = {"code", "name", "group"}
required_delphi = {
    "process_code",
    "process_name",
    "mean",
    "median",
    "mode",
    "standard_deviation",
    "iqr"
}

if not required_process.issubset(processes.columns):
    raise ValueError("Missing columns in process inventory")

if not required_delphi.issubset(delphi.columns):
    raise ValueError("Missing columns in Delphi Round 3 data")

# Normalize process codes
processes["code"] = processes["code"].astype(str).str.strip()
delphi["process_code"] = delphi["process_code"].astype(str).str.strip()

# Check duplicates
if processes["code"].duplicated().any():
    raise ValueError("Duplicate process codes in process inventory")

if delphi["process_code"].duplicated().any():
    raise ValueError("Duplicate process codes in Delphi data")

# Convert numerical columns
numeric_columns = [
    "mean",
    "median",
    "mode",
    "standard_deviation",
    "iqr"
]

for col in numeric_columns:
    delphi[col] = pd.to_numeric(delphi[col], errors="coerce")

if delphi[numeric_columns].isna().any().any():
    raise ValueError("Missing or invalid Delphi numerical values")

# Merge process inventory and Delphi results
df = processes.merge(
    delphi,
    left_on="code",
    right_on="process_code",
    how="left",
    validate="one_to_one"
)

# Check that all 36 processes have Delphi results
missing = df[df["median"].isna()]

if not missing.empty:
    raise ValueError(
        "Missing Delphi results: "
        + ", ".join(missing["code"].tolist())
    )

# Apply the original paper's consensus criteria
df["consensus_median"] = df["median"] >= 4
df["consensus_iqr"] = df["iqr"] <= 1

df["validation_status"] = (
    df["consensus_median"] & df["consensus_iqr"]
).map({
    True: "ACCEPTED",
    False: "NEEDS_REVIEW"
})

# Reproduction table: all 36 processes
process_table = df[[
    "code",
    "name",
    "group",
    "mean",
    "median",
    "mode",
    "standard_deviation",
    "iqr",
    "consensus_median",
    "consensus_iqr",
    "validation_status"
]].copy()

process_table = process_table.rename(columns={
    "code": "process_code",
    "name": "process_name",
    "group": "process_group"
})

process_table.to_csv(
    OUTPUT / "Table_1_Delphi_Round3_Process_Results.csv",
    index=False,
    encoding="utf-8-sig"
)

# Group-level results
group_table = (
    process_table
    .groupby("process_group")
    .agg(
        total_processes=("process_code", "count"),
        accepted_processes=(
            "validation_status",
            lambda x: (x == "ACCEPTED").sum()
        ),
        average_mean=("mean", "mean"),
        average_median=("median", "mean"),
        average_iqr=("iqr", "mean")
    )
    .reset_index()
)

group_table["acceptance_rate_percent"] = (
    group_table["accepted_processes"]
    / group_table["total_processes"] * 100
).round(2)

group_table.to_csv(
    OUTPUT / "Table_2_Delphi_Round3_Group_Summary.csv",
    index=False,
    encoding="utf-8-sig"
)

# Overall reproduction summary
total = len(process_table)
accepted = (
    process_table["validation_status"] == "ACCEPTED"
).sum()

summary = pd.DataFrame([
    {
        "metric": "Total processes",
        "value": total
    },
    {
        "metric": "Accepted processes",
        "value": accepted
    },
    {
        "metric": "Processes needing review",
        "value": total - accepted
    },
    {
        "metric": "Acceptance rate (%)",
        "value": round(accepted / total * 100, 2)
    },
    {
        "metric": "Strategic processes",
        "value": (process_table["process_group"] == "Strategic").sum()
    },
    {
        "metric": "Tactical processes",
        "value": (process_table["process_group"] == "Tactical").sum()
    },
    {
        "metric": "Operational processes",
        "value": (process_table["process_group"] == "Operational").sum()
    }
])

summary.to_csv(
    OUTPUT / "Table_3_Delphi_Round3_Overall_Summary.csv",
    index=False,
    encoding="utf-8-sig"
)

# Final checks
assert total == 36
assert (
    process_table["process_group"].value_counts().to_dict()
    == {
        "Operational": 19,
        "Tactical": 11,
        "Strategic": 6
    }
)

print("=" * 60)
print("DELPHI ROUND 3 REPRODUCTION COMPLETED")
print("=" * 60)

print("\nPROCESS RESULTS")
print(process_table["validation_status"].value_counts())

print("\nGROUP SUMMARY")
print(group_table.to_string(index=False))

print("\nOVERALL SUMMARY")
print(summary.to_string(index=False))

print("\nOUTPUT FILES:")
print(OUTPUT / "Table_1_Delphi_Round3_Process_Results.csv")
print(OUTPUT / "Table_2_Delphi_Round3_Group_Summary.csv")
print(OUTPUT / "Table_3_Delphi_Round3_Overall_Summary.csv")

print("\nTOTAL PROCESSES:", total)
print("ACCEPTED:", accepted)
print("NEEDS REVIEW:", total - accepted)

print("\nREPRODUCTION COMPLETED")

