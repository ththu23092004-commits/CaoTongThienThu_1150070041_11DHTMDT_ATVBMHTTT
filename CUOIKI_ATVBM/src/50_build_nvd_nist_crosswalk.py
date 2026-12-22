
import pandas as pd
import re
from pathlib import Path

BASE = Path("data/processed")
OUTPUT = Path("results/tables")
OUTPUT.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 1. LOAD NVD DATA
# --------------------------------------------------

cve = pd.read_csv(
    BASE / "CSMPA_NVD_CVE_2024_2026.csv",
    low_memory=False
)

cpe = pd.read_csv(
    BASE / "CSMPA_NVD_CPE_2024_2026.csv",
    low_memory=False
)

# --------------------------------------------------
# 2. PARSE CPE 2.3
# --------------------------------------------------

def parse_cpe(value):
    parts = str(value).split(":")

    if len(parts) < 6 or parts[0] != "cpe":
        return None

    return {
        "cpe_type": parts[2],
        "vendor": parts[3],
        "product": parts[4],
        "version": parts[5]
    }


parsed = cpe["cpe"].apply(parse_cpe)

parsed_df = pd.DataFrame(
    parsed.tolist(),
    index=cpe.index
)

cpe = pd.concat([cpe, parsed_df], axis=1)

cpe = cpe.dropna(
    subset=["vendor", "product"]
)

cpe = cpe.merge(
    cve[
        [
            "cve_id",
            "cvss_score",
            "cvss_severity",
            "published",
            "source_year"
        ]
    ],
    on=["cve_id", "source_year"],
    how="left"
)

# --------------------------------------------------
# 3. TECHNOLOGY VULNERABILITY SUMMARY
# --------------------------------------------------

technology_summary = (
    cpe.groupby(
        ["vendor", "product", "cpe_type"],
        dropna=False
    )
    .agg(
        cve_count=("cve_id", "nunique"),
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
        )
    )
    .reset_index()
    .sort_values(
        ["cve_count", "maximum_cvss"],
        ascending=False
    )
)

technology_summary.to_csv(
    OUTPUT / "Table_7_NVD_Technology_Vulnerability_Summary.csv",
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 4. CONTROL - ASSESSMENT PROCEDURE CROSSWALK
# --------------------------------------------------

procedures = pd.read_csv(
    BASE / "CSMPA_NIST_800_53A_procedures.csv",
    encoding="utf-8-sig"
)

mappings = pd.read_csv(
    BASE / "validated_control_mappings.csv",
    encoding="utf-8-sig"
)

def normalize_id(value):
    if pd.isna(value):
        return ""

    return re.sub(
        r"[^a-z0-9]",
        "",
        str(value).lower()
    )

procedures["join_id"] = (
    procedures["identifier"].apply(normalize_id)
)

mappings["join_id"] = (
    mappings["sp80053_normalized"].apply(normalize_id)
)

crosswalk = mappings.merge(
    procedures,
    on="join_id",
    how="left",
    suffixes=("_mapping", "_procedure")
)

crosswalk["procedure_match_status"] = (
    crosswalk["identifier"].notna()
    .map({
        True: "PROCEDURE_FOUND",
        False: "NO_EXACT_PROCEDURE_MATCH"
    })
)

crosswalk.to_csv(
    OUTPUT / "Table_8_Control_Assessment_Procedure_Crosswalk.csv",
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 5. SUMMARY
# --------------------------------------------------

matched = (
    crosswalk["procedure_match_status"]
    == "PROCEDURE_FOUND"
).sum()

unmatched = len(crosswalk) - matched

summary = pd.DataFrame([
    {
        "metric": "Unique CVEs",
        "value": cve["cve_id"].nunique()
    },
    {
        "metric": "CVE-CPE relationships",
        "value": len(cpe)
    },
    {
        "metric": "Unique vendors",
        "value": cpe["vendor"].nunique()
    },
    {
        "metric": "Unique products",
        "value": cpe["product"].nunique()
    },
    {
        "metric": "Validated control mappings",
        "value": len(mappings)
    },
    {
        "metric": "Assessment procedure matches",
        "value": matched
    },
    {
        "metric": "Unmatched control mappings",
        "value": unmatched
    }
])

summary.to_csv(
    OUTPUT / "Table_9_NVD_NIST_Crosswalk_Summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("=" * 65)
print("NVD - NIST CROSSWALK COMPLETED")
print("=" * 65)

print("\nNVD TECHNOLOGY SUMMARY")
print("Unique vendors:", cpe["vendor"].nunique())
print("Unique products:", cpe["product"].nunique())

print("\nCONTROL ASSESSMENT CROSSWALK")
print("Total mappings:", len(crosswalk))
print("Procedure matches:", matched)
print("Unmatched:", unmatched)

print("\nOUTPUT FILES:")
for file in sorted(OUTPUT.glob("Table_7*")):
    print(file)

for file in sorted(OUTPUT.glob("Table_8*")):
    print(file)

for file in sorted(OUTPUT.glob("Table_9*")):
    print(file)

print("\nCROSSWALK COMPLETED")

