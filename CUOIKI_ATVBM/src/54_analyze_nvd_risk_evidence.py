
from pathlib import Path
import pandas as pd
import re

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed"
TABLES = BASE / "results" / "tables"

INPUT = TABLES / "Table_13_Technology_CVE_Relationships.csv"
OUTPUT = TABLES

print("=" * 65)
print("CSMPA - NVD RISK EVIDENCE ANALYSIS")
print("=" * 65)

# --------------------------------------------------
# 1. LOAD TECHNOLOGY-CVE RELATIONSHIPS
# --------------------------------------------------

if not INPUT.exists():
    raise FileNotFoundError(INPUT)

df = pd.read_csv(INPUT, low_memory=False)

required = [
    "cve_id", "cpe", "vendor", "product",
    "cvss_score", "cvss_severity", "source_year"
]

missing = [c for c in required if c not in df.columns]

if missing:
    raise ValueError(f"Missing relationship columns: {missing}")

print("\nTechnology-CVE records:", len(df))

# --------------------------------------------------
# 2. RECOVER CVSS VECTOR FROM ORIGINAL PROCESSED NVD
# --------------------------------------------------

vector_frames = []

master = DATA / "CSMPA_NVD_CVE_2024_2026.csv"

if master.exists():
    source = pd.read_csv(master, low_memory=False)
    vector_frames.append(source)
else:
    yearly_files = [
        (2024, DATA / "CSMPA_NVD_CVE_2024.csv"),
        (2025, DATA / "CSMPA_NVD_CVE_2025.csv"),
        (2026, DATA / "CSMPA_NVD_CVE_2026.csv")
    ]

    for year, file in yearly_files:
        if not file.exists():
            raise FileNotFoundError(file)

        source = pd.read_csv(file, low_memory=False)

        if "source_year" not in source.columns:
            source["source_year"] = year

        vector_frames.append(source)

vectors = pd.concat(
    vector_frames,
    ignore_index=True
)

# Case-insensitive column detection
column_lookup = {
    str(col).strip().lower(): col
    for col in vectors.columns
}

required_source = ["cve_id", "source_year", "cvss_vector"]

missing_source = [
    col for col in required_source
    if col not in column_lookup
]

if missing_source:
    raise ValueError(
        "Original processed NVD data does not contain: "
        + ", ".join(missing_source)
        + ". Cannot calculate CIA evidence without the original CVSS vector."
    )

vectors = vectors.rename(columns={
    column_lookup["cve_id"]: "cve_id",
    column_lookup["source_year"]: "source_year",
    column_lookup["cvss_vector"]: "cvss_vector"
})

vectors["source_year"] = pd.to_numeric(
    vectors["source_year"], errors="coerce"
)

df["source_year"] = pd.to_numeric(
    df["source_year"], errors="coerce"
)

vectors = vectors[
    ["cve_id", "source_year", "cvss_vector"]
].drop_duplicates(
    subset=["cve_id", "source_year"]
)

# Join original CVSS vector to technology-CVE relationships
df = df.merge(
    vectors,
    on=["cve_id", "source_year"],
    how="left",
    validate="many_to_one"
)

matched = df["cvss_vector"].notna().sum()

print("CVSS vectors recovered:", matched)
print("CVSS vectors missing:", len(df) - matched)

if matched == 0:
    raise ValueError(
        "No CVSS vectors could be recovered. "
        "Check the original NVD processed CSV files."
    )

# --------------------------------------------------
# 3. PARSE CVSS METRICS
# --------------------------------------------------

def parse_vector(value):
    result = {
        "AV": None,
        "AC": None,
        "PR": None,
        "UI": None,
        "S": None,
        "C": None,
        "I": None,
        "A": None
    }

    if pd.isna(value):
        return result

    for item in str(value).split("/"):
        if ":" not in item:
            continue

        key, val = item.split(":", 1)

        if key in result:
            result[key] = val

    return result


metrics = df["cvss_vector"].apply(parse_vector)

for col in ["AV", "AC", "PR", "UI", "S", "C", "I", "A"]:
    df["cvss_" + col] = metrics.apply(
        lambda x: x[col]
    )

# --------------------------------------------------
# 4. CLEAN AND VALIDATE
# --------------------------------------------------

df["cvss_score"] = pd.to_numeric(
    df["cvss_score"], errors="coerce"
)

df["vendor"] = df["vendor"].fillna("UNKNOWN")
df["product"] = df["product"].fillna("UNKNOWN")

df["cvss_severity"] = (
    df["cvss_severity"].fillna("NOT_REPORTED")
)

df = df.drop_duplicates(
    subset=["cve_id", "cpe", "source_year"]
).copy()

# --------------------------------------------------
# 5. PRODUCT-LEVEL VULNERABILITY EVIDENCE
# --------------------------------------------------

product_summary = (
    df.groupby(["vendor", "product"], dropna=False)
    .agg(
        unique_cves=("cve_id", "nunique"),
        cpe_records=("cpe", "count"),
        average_cvss=("cvss_score", "mean"),
        maximum_cvss=("cvss_score", "max"),

        critical_count=(
            "cvss_severity",
            lambda x: (x == "CRITICAL").sum()
        ),
        high_count=(
            "cvss_severity",
            lambda x: (x == "HIGH").sum()
        ),
        medium_count=(
            "cvss_severity",
            lambda x: (x == "MEDIUM").sum()
        ),
        low_count=(
            "cvss_severity",
            lambda x: (x == "LOW").sum()
        ),

        confidentiality_high_count=(
            "cvss_C",
            lambda x: (x == "H").sum()
        ),
        integrity_high_count=(
            "cvss_I",
            lambda x: (x == "H").sum()
        ),
        availability_high_count=(
            "cvss_A",
            lambda x: (x == "H").sum()
        )
    )
    .reset_index()
)

product_summary["average_cvss"] = (
    product_summary["average_cvss"].round(4)
)

product_summary.to_csv(
    OUTPUT / "Table_16_NVD_Product_Risk_Evidence.csv",
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 6. CVSS CIA AND ATTACK CHARACTERISTICS
# --------------------------------------------------

vector_summary = (
    df.groupby(["vendor", "product"], dropna=False)
    .agg(
        total_records=("cve_id", "count"),

        network_attack_count=(
            "cvss_AV",
            lambda x: (x == "N").sum()
        ),
        high_complexity_count=(
            "cvss_AC",
            lambda x: (x == "H").sum()
        ),
        no_privileges_required_count=(
            "cvss_PR",
            lambda x: (x == "N").sum()
        ),
        no_user_interaction_count=(
            "cvss_UI",
            lambda x: (x == "N").sum()
        ),

        confidentiality_high_count=(
            "cvss_C",
            lambda x: (x == "H").sum()
        ),
        integrity_high_count=(
            "cvss_I",
            lambda x: (x == "H").sum()
        ),
        availability_high_count=(
            "cvss_A",
            lambda x: (x == "H").sum()
        )
    )
    .reset_index()
)

vector_summary.to_csv(
    OUTPUT / "Table_17_NVD_CVSS_Vector_Analysis.csv",
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 7. ANNUAL EVIDENCE
# --------------------------------------------------

annual_summary = (
    df.groupby("source_year")
    .agg(
        unique_cves=("cve_id", "nunique"),
        unique_products=("product", "nunique"),
        unique_vendors=("vendor", "nunique"),
        average_cvss=("cvss_score", "mean"),
        maximum_cvss=("cvss_score", "max")
    )
    .reset_index()
)

annual_summary.to_csv(
    OUTPUT / "Table_18_NVD_Annual_Evidence.csv",
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 8. SEVERITY DISTRIBUTION
# --------------------------------------------------

severity_summary = (
    df.groupby("cvss_severity")
    .agg(
        cve_cpe_records=("cve_id", "count"),
        unique_cves=("cve_id", "nunique")
    )
    .reset_index()
)

severity_summary.to_csv(
    OUTPUT / "Table_19_NVD_Severity_Distribution.csv",
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 9. EXPORT DETAILED EVIDENCE
# --------------------------------------------------

detail_columns = [
    "cve_id", "cpe", "source_year",
    "vendor", "product",
    "cvss_version", "cvss_score",
    "cvss_severity", "cvss_vector",
    "cvss_AV", "cvss_AC", "cvss_PR",
    "cvss_UI", "cvss_S",
    "cvss_C", "cvss_I", "cvss_A"
]

detail_columns = [
    c for c in detail_columns if c in df.columns
]

df[detail_columns].to_csv(
    OUTPUT / "CSMPA_NVD_CVSS_CIA_Evidence.csv",
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 10. FINAL REPORT
# --------------------------------------------------

print("\n" + "=" * 65)
print("VALIDATION RESULTS")
print("=" * 65)

print("CVE-CPE relationships:", len(df))
print("Unique CVEs:", df["cve_id"].nunique())
print("Unique products:", product_summary.shape[0])
print("Unique vendors:", df["vendor"].nunique())

print("CVSS vectors recovered:", matched)
print("CVSS vectors missing:", len(df) - matched)

print("CIA completeness:")
for col in ["C", "I", "A"]:
    print(
        col + ":",
        df["cvss_" + col].notna().sum()
    )

print("\nOUTPUT FILES:")
print("Table_16_NVD_Product_Risk_Evidence.csv")
print("Table_17_NVD_CVSS_Vector_Analysis.csv")
print("Table_18_NVD_Annual_Evidence.csv")
print("Table_19_NVD_Severity_Distribution.csv")
print("CSMPA_NVD_CVSS_CIA_Evidence.csv")

print("\nNo BR, RR, DT, IR or maturity scores were fabricated.")
print("\nNVD RISK EVIDENCE ANALYSIS COMPLETED")
