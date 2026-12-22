
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed"
TABLES = BASE / "results" / "tables"

INPUT = TABLES / "Table_13_Technology_CVE_Relationships.csv"
MASTER = DATA / "CSMPA_NVD_CVE_2024_2026.csv"

print("=" * 65)
print("CVSS VERSION-AWARE CIA NORMALIZATION")
print("=" * 65)

relationships = pd.read_csv(INPUT, low_memory=False)
source = pd.read_csv(MASTER, low_memory=False)

source = source[
    ["cve_id", "source_year", "cvss_vector"]
].drop_duplicates(["cve_id", "source_year"])

df = relationships.merge(
    source,
    on=["cve_id", "source_year"],
    how="left",
    validate="many_to_one"
)

def parse_vector(value):
    if pd.isna(value):
        return {}

    result = {}

    for item in str(value).split("/"):
        if ":" in item:
            key, val = item.split(":", 1)
            result[key] = val

    return result

vectors = df["cvss_vector"].apply(parse_vector)

def get_metric(vector, keys):
    for key in keys:
        if key in vector:
            return vector[key]
    return None

# Preserve original values and normalize CIA semantics.
df["confidentiality_impact"] = vectors.apply(
    lambda v: get_metric(v, ["C", "VC"])
)

df["integrity_impact"] = vectors.apply(
    lambda v: get_metric(v, ["I", "VI"])
)

df["availability_impact"] = vectors.apply(
    lambda v: get_metric(v, ["A", "VA"])
)

df["cia_source_format"] = vectors.apply(
    lambda v: (
        "CVSS_V4" if any(k in v for k in ["VC", "VI", "VA"])
        else "CVSS_V2_V3" if any(k in v for k in ["C", "I", "A"])
        else "NO_CIA_METRICS"
    )
)

# Evidence completeness, not a risk score.
cia_cols = [
    "confidentiality_impact",
    "integrity_impact",
    "availability_impact"
]

df["cia_complete"] = df[cia_cols].notna().all(axis=1)

# Save detailed evidence.
detail_columns = [
    "cve_id", "source_year", "vendor", "product",
    "cpe", "cvss_version", "cvss_vector",
    "confidentiality_impact",
    "integrity_impact",
    "availability_impact",
    "cia_source_format",
    "cia_complete",
    "cvss_score",
    "cvss_severity"
]

detail_columns = [
    c for c in detail_columns if c in df.columns
]

df[detail_columns].to_csv(
    TABLES / "Table_20_CVSS_CIA_Normalized_Evidence.csv",
    index=False,
    encoding="utf-8-sig"
)

# Version-level coverage.
version_summary = (
    df.groupby(
        ["cvss_version", "cia_source_format"],
        dropna=False
    )
    .agg(
        records=("cve_id", "count"),
        unique_cves=("cve_id", "nunique"),
        complete_cia=("cia_complete", "sum")
    )
    .reset_index()
)

version_summary.to_csv(
    TABLES / "Table_21_CVSS_Version_Coverage.csv",
    index=False,
    encoding="utf-8-sig"
)

# CIA impact distribution.
impact_rows = []

for metric, label in [
    ("confidentiality_impact", "Confidentiality"),
    ("integrity_impact", "Integrity"),
    ("availability_impact", "Availability")
]:
    counts = (
        df[metric]
        .fillna("NOT_REPORTED")
        .value_counts()
    )

    for value, count in counts.items():
        impact_rows.append({
            "attribute": label,
            "impact_value": value,
            "records": int(count)
        })

impact_summary = pd.DataFrame(impact_rows)

impact_summary.to_csv(
    TABLES / "Table_22_CIA_Impact_Distribution.csv",
    index=False,
    encoding="utf-8-sig"
)

# Final report.
print("\nTOTAL RELATIONSHIPS:", len(df))
print("UNIQUE CVEs:", df["cve_id"].nunique())

print("\nCIA COMPLETENESS:")
print(df["cia_complete"].value_counts(dropna=False))

print("\nCVSS VERSION DISTRIBUTION:")
print(version_summary.to_string(index=False))

print("\nCIA IMPACT DISTRIBUTION:")
print(impact_summary.to_string(index=False))

print("\nOUTPUT FILES:")
print("Table_20_CVSS_CIA_Normalized_Evidence.csv")
print("Table_21_CVSS_Version_Coverage.csv")
print("Table_22_CIA_Impact_Distribution.csv")

print("\nNo BR, RR, DR, DT or IR values were fabricated.")
print("\nCVSS CIA NORMALIZATION COMPLETED")

