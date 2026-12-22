
from pathlib import Path
import pandas as pd

SOURCE = Path(
    "data/raw/enterprise/enterprise-application-inventory.csv"
)

OUT = Path("results/tables")
OUT.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("ENTERPRISE DIVISION - APPLICATION INVENTORY")
print("=" * 70)

# 1. Load source
df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = [
    "Reporting Year",
    "Application Name",
    "Description",
    "Vendor",
    "Frequency Collected",
    "Frequency Updated",
    "Responsible Department",
    "Types of Data Collected"
]

missing = [c for c in required if c not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

original_count = len(df)

# 2. Normalize whitespace without changing source meaning
for col in required:
    df[col] = df[col].astype(str).str.strip()

# 3. Validate mandatory identifiers
invalid = df[
    (df["Application Name"] == "")
    | (df["Responsible Department"] == "")
    | (df["Reporting Year"] == "")
]

if not invalid.empty:
    raise ValueError(
        f"{len(invalid)} records lack mandatory identifiers"
    )

# 4. Preserve all original records
df["source_file"] = str(SOURCE)
df["relationship_status"] = "SOURCE_RECORDED"
df["relationship_basis"] = (
    "Enterprise Inventory: Application Name + Responsible Department"
)

raw_output = OUT / "Table_58_Enterprise_Division_Application_Raw.csv"

df.to_csv(
    raw_output,
    index=False,
    encoding="utf-8-sig"
)

# 5. Build unique department-application relationships
relationship_columns = [
    "Responsible Department",
    "Application Name",
    "Vendor",
    "Description"
]

relationships = (
    df.groupby(
        relationship_columns,
        dropna=False
    )
    .agg(
        reporting_years=(
            "Reporting Year",
            lambda x: ";".join(sorted(set(x)))
        ),
        source_record_count=("Reporting Year", "size"),
        collection_frequencies=(
            "Frequency Collected",
            lambda x: ";".join(sorted(set(x)))
        ),
        update_frequencies=(
            "Frequency Updated",
            lambda x: ";".join(sorted(set(x)))
        ),
        data_types=(
            "Types of Data Collected",
            lambda x: ";".join(sorted(set(v for v in x if v)))
        )
    )
    .reset_index()
)

relationships["relationship_status"] = "SOURCE_RECORDED"

relationship_output = (
    OUT / "Table_59_Division_Application_Relationships.csv"
)

relationships.to_csv(
    relationship_output,
    index=False,
    encoding="utf-8-sig"
)

# 6. Division summary
division_summary = (
    df.groupby("Responsible Department")
    .agg(
        application_records=("Application Name", "size"),
        unique_applications=("Application Name", "nunique"),
        unique_vendors=("Vendor", "nunique"),
        reporting_years=("Reporting Year", "nunique")
    )
    .reset_index()
    .rename(
        columns={
            "Responsible Department": "division_name"
        }
    )
)

summary_output = (
    OUT / "Table_60_Division_Inventory_Summary.csv"
)

division_summary.to_csv(
    summary_output,
    index=False,
    encoding="utf-8-sig"
)

# 7. Validation
assert len(df) == original_count
assert df["Application Name"].nunique() == 77
assert df["Responsible Department"].nunique() == 13

print("\nSOURCE VALIDATION")
print("Original records:", original_count)
print("Preserved records:", len(df))
print("Unique applications:", df["Application Name"].nunique())
print("Unique divisions:", df["Responsible Department"].nunique())

print("\nRELATIONSHIP RESULTS")
print("Unique division-application relationships:", len(relationships))

print("\nDIVISION SUMMARY")
print(division_summary.to_string(index=False))

print("\nOUTPUT FILES")
print(raw_output)
print(relationship_output)
print(summary_output)

print("\nNo Service IDs were invented.")
print("No Service-Technology links were fabricated.")
print("No risk scores were calculated.")

print("\nDIVISION APPLICATION INVENTORY COMPLETED")

