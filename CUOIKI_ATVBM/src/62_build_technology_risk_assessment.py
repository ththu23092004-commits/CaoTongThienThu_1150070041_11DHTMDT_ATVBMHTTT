
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
TABLES = BASE / "results" / "tables"

EVIDENCE_FILE = TABLES / "Table_34_Technology_Attribute_Risk_Input.csv"
MATURITY_FILE = TABLES / "Table_33_Final_Maturity_Assessment_Input.csv"

OUTPUT_FILE = TABLES / "Table_36_Technology_Risk_Assessment.csv"
SUMMARY_FILE = TABLES / "Table_37_Technology_Risk_Readiness.csv"

print("=" * 70)
print("CSMPA TECHNOLOGY RISK ASSESSMENT")
print("=" * 70)

# --------------------------------------------------
# 1. LOAD SOURCES
# --------------------------------------------------

for path in [EVIDENCE_FILE, MATURITY_FILE]:
    if not path.exists():
        raise FileNotFoundError(path)

evidence = pd.read_csv(EVIDENCE_FILE, low_memory=False)
maturity = pd.read_csv(MATURITY_FILE, low_memory=False)

required = [
    "vendor",
    "product",
    "attribute",
    "source_impact",
    "cve_id"
]

missing = [c for c in required if c not in evidence.columns]

if missing:
    raise ValueError(f"Missing evidence columns: {missing}")

# --------------------------------------------------
# 2. NORMALIZE TECHNOLOGY IDENTIFIERS
# --------------------------------------------------

for col in ["vendor", "product", "attribute"]:
    evidence[col] = (
        evidence[col].fillna("")
        .astype(str).str.strip()
    )

if evidence[["vendor", "product"]].eq("").any(axis=None):
    raise ValueError("Missing technology identifiers in evidence")

# --------------------------------------------------
# 3. AGGREGATE EVIDENCE AT TECHNOLOGY-ATTRIBUTE LEVEL
# --------------------------------------------------

# Count evidence records and unique CVEs.
# These are evidence counts, NOT risk scores.

grouped = (
    evidence.groupby(
        ["vendor", "product", "attribute"],
        dropna=False
    )
    .agg(
        evidence_records=("cve_id", "size"),
        unique_cves=("cve_id", "nunique")
    )
    .reset_index()
)

# --------------------------------------------------
# 4. CREATE ASSESSMENT TEMPLATE
# --------------------------------------------------

grouped["br"] = pd.NA
grouped["rr"] = pd.NA
grouped["dr"] = pd.NA

grouped["maturity_level"] = pd.NA
grouped["maturity_name"] = pd.NA

grouped["calculated_attribute_risk"] = pd.NA
grouped["assessment_status"] = "PENDING_ASSESSMENT"

grouped["evidence_source"] = "NVD_CVSS_CIA"

# --------------------------------------------------
# 5. CALCULABILITY CHECK
# --------------------------------------------------

required_inputs = ["br", "rr", "dr"]

grouped["missing_inputs"] = grouped.apply(
    lambda row: ";".join(
        col.upper()
        for col in required_inputs
        if pd.isna(row[col])
    ),
    axis=1
)

complete = grouped[required_inputs].notna().all(axis=1)

# Calculate only when all three actual inputs exist.
grouped.loc[complete, "calculated_attribute_risk"] = (
    grouped.loc[complete, "br"]
    * grouped.loc[complete, "dr"]
    * grouped.loc[complete, "rr"]
)

grouped.loc[complete, "assessment_status"] = "CALCULATED"

# --------------------------------------------------
# 6. READINESS SUMMARY
# --------------------------------------------------

summary = (
    grouped.groupby("attribute")
    .agg(
        technology_count=("product", "size"),
        evidence_records=("evidence_records", "sum"),
        unique_cves=("unique_cves", "sum"),
        assessed_records=("calculated_attribute_risk",
                          lambda x: x.notna().sum())
    )
    .reset_index()
)

summary["unassessed_records"] = (
    summary["technology_count"] - summary["assessed_records"]
)

summary["readiness_status"] = summary[
    "assessed_records"
].apply(
    lambda x: "READY" if x > 0 else "NOT_CALCULABLE"
)

# Maturity assessment completeness is reported separately.
pm_count = (
    maturity["pm"].notna().sum()
    if "pm" in maturity.columns else 0
)

pw_count = (
    maturity["pw"].notna().sum()
    if "pw" in maturity.columns else 0
)

# --------------------------------------------------
# 7. VALIDATION
# --------------------------------------------------

expected_attributes = {
    "Confidentiality",
    "Integrity",
    "Availability"
}

actual_attributes = set(grouped["attribute"].unique())

if actual_attributes != expected_attributes:
    raise ValueError(
        f"Unexpected attributes: {actual_attributes}"
    )

if grouped.duplicated(
    ["vendor", "product", "attribute"]
).any():
    raise ValueError("Duplicate technology-attribute records")

# --------------------------------------------------
# 8. EXPORT
# --------------------------------------------------

grouped.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

summary.to_csv(
    SUMMARY_FILE,
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 9. REPORT
# --------------------------------------------------

print("\nSOURCE DATA")
print("Evidence records:", len(evidence))
print("Unique technologies:", evidence[
    ["vendor", "product"]
].drop_duplicates().shape[0])

print("\nASSESSMENT TEMPLATE")
print("Technology-attribute records:", len(grouped))
print("BR available:", grouped["br"].notna().sum())
print("RR available:", grouped["rr"].notna().sum())
print("DR available:", grouped["dr"].notna().sum())

print("\nMATURITY INPUT")
print("PM assessed:", pm_count)
print("PW assigned:", pw_count)

print("\nRISK CALCULATION")
print("Calculated:", complete.sum())
print("Not calculable:", (~complete).sum())

print("\nATTRIBUTE SUMMARY")
print(summary.to_string(index=False))

print("\nOUTPUT FILES")
print(OUTPUT_FILE)
print(SUMMARY_FILE)

print("\nNo BR, RR, DR or risk scores fabricated.")
print("TECHNOLOGY RISK ASSESSMENT COMPLETED")

