
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
TABLES = BASE / "results" / "tables"

TECH_FILE = TABLES / "Table_24_Technology_Risk_Assessment_Input.csv"
CIA_FILE = TABLES / "Table_25_CIA_Attribute_Evidence.csv"

OUTPUT_FILE = TABLES / "Table_34_Technology_Attribute_Risk_Input.csv"
AUDIT_FILE = TABLES / "Table_34_Technology_Attribute_Audit.csv"

print("=" * 70)
print("CSMPA TECHNOLOGY ATTRIBUTE EVIDENCE BUILDER")
print("=" * 70)

# --------------------------------------------------
# 1. CHECK INPUT FILES
# --------------------------------------------------

for path in [TECH_FILE, CIA_FILE]:
    if not path.exists():
        raise FileNotFoundError(
            f"Required input file not found: {path}"
        )

tech = pd.read_csv(TECH_FILE, low_memory=False)
cia = pd.read_csv(CIA_FILE, low_memory=False)

# Remove duplicated column names, not duplicated records.
tech = tech.loc[:, ~tech.columns.duplicated()].copy()
cia = cia.loc[:, ~cia.columns.duplicated()].copy()

print("\nSOURCE RECORDS")
print("Technology records:", len(tech))
print("CIA records:", len(cia))

# --------------------------------------------------
# 2. VALIDATE SOURCE SCHEMA
# --------------------------------------------------

required_tech = ["vendor", "product"]

required_cia = [
    "cve_id",
    "vendor",
    "product",
    "confidentiality_impact",
    "integrity_impact",
    "availability_impact"
]

missing_tech = [
    c for c in required_tech if c not in tech.columns
]

missing_cia = [
    c for c in required_cia if c not in cia.columns
]

if missing_tech:
    raise ValueError(
        f"Technology source missing columns: {missing_tech}"
    )

if missing_cia:
    raise ValueError(
        f"CIA source missing columns: {missing_cia}"
    )

# --------------------------------------------------
# 3. CREATE UNIQUE SOURCE ROW IDENTIFIERS
# --------------------------------------------------

# Each source row gets its own identifier.
# Repeated CVE/vendor/product combinations are preserved.

cia = cia.reset_index(drop=True).copy()

cia.insert(
    0,
    "source_record_id",
    range(1, len(cia) + 1)
)

# --------------------------------------------------
# 4. NORMALIZE TECHNOLOGY IDENTIFIERS
# --------------------------------------------------

def normalize(value):
    if pd.isna(value):
        return ""

    return str(value).strip().lower()

tech_keys = set(
    zip(
        tech["vendor"].map(normalize),
        tech["product"].map(normalize)
    )
)

cia["vendor_normalized"] = cia["vendor"].map(normalize)
cia["product_normalized"] = cia["product"].map(normalize)

# Use membership lookup instead of many-to-many merge.
# This prevents record multiplication.

cia["technology_match"] = [
    (vendor, product) in tech_keys
    and vendor != ""
    and product != ""
    for vendor, product in zip(
        cia["vendor_normalized"],
        cia["product_normalized"]
    )
]

# --------------------------------------------------
# 5. EXPAND THREE SECURITY ATTRIBUTES
# --------------------------------------------------

attribute_definitions = [
    ("Confidentiality", "confidentiality_impact"),
    ("Integrity", "integrity_impact"),
    ("Availability", "availability_impact")
]

records = []

for attribute, source_column in attribute_definitions:

    part = cia[
        [
            "source_record_id",
            "cve_id",
            "vendor",
            "product",
            "vendor_normalized",
            "product_normalized",
            source_column,
            "technology_match"
        ]
    ].copy()

    part = part.rename(
        columns={
            source_column: "source_impact"
        }
    )

    part["attribute"] = attribute

    # CSMPA assessment values:
    # Leave empty until evidence-based assessment exists.

    part["br"] = pd.NA
    part["rr"] = pd.NA
    part["dr"] = pd.NA

    part["assessment_status"] = "EVIDENCE_ONLY"
    part["evidence_source"] = "NVD_CVSS_CIA"

    records.append(part)

# Concatenate without merging source records.
result = pd.concat(
    records,
    ignore_index=True
)

# --------------------------------------------------
# 6. VALIDATE GENERATED RECORDS
# --------------------------------------------------

expected_records = len(cia) * 3

if len(result) != expected_records:
    raise ValueError(
        f"Record count mismatch. "
        f"Expected {expected_records}, got {len(result)}"
    )

# Every source row must have exactly three attributes.

attribute_counts = (
    result.groupby("source_record_id")["attribute"]
    .nunique()
)

if not (attribute_counts == 3).all():
    raise ValueError(
        "Some source records do not contain exactly 3 attributes."
    )

# Check generated row identity.
if result.duplicated(
    subset=["source_record_id", "attribute"]
).any():
    raise ValueError(
        "Duplicate generated row identifiers detected."
    )

expected_attributes = {
    "Confidentiality",
    "Integrity",
    "Availability"
}

actual_attributes = set(result["attribute"].unique())

if actual_attributes != expected_attributes:
    raise ValueError(
        f"Attribute mismatch: {actual_attributes}"
    )

# --------------------------------------------------
# 7. CREATE ATTRIBUTE AUDIT SUMMARY
# --------------------------------------------------

audit_records = []

for attribute in expected_attributes:

    subset = result[
        result["attribute"] == attribute
    ]

    audit_records.append({
        "attribute": attribute,
        "source_records": len(subset),
        "matched_technology_records": int(
            subset["technology_match"].sum()
        ),
        "unmatched_technology_records": int(
            (~subset["technology_match"]).sum()
        ),
        "br_assessed": int(subset["br"].notna().sum()),
        "rr_assessed": int(subset["rr"].notna().sum()),
        "dr_assessed": int(subset["dr"].notna().sum()),
        "status": "EVIDENCE_ONLY"
    })

audit = pd.DataFrame(audit_records)

# --------------------------------------------------
# 8. EXPORT RESULTS
# --------------------------------------------------

result.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8-sig"
)

audit.to_csv(
    AUDIT_FILE,
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 9. FINAL REPORT
# --------------------------------------------------

print("\n" + "=" * 70)
print("SOURCE VALIDATION")
print("=" * 70)

print("Original CIA records:", len(cia))
print("Original technology records:", len(tech))
print("Unique technology keys:", len(tech_keys))

print(
    "Matched CIA source records:",
    int(cia["technology_match"].sum())
)

print(
    "Unmatched CIA source records:",
    int((~cia["technology_match"]).sum())
)

print("\nATTRIBUTE DISTRIBUTION")
print(
    result.groupby("attribute").size().to_string()
)

print("\nGENERATED DATA")
print("Expected records:", expected_records)
print("Actual records:", len(result))
print(
    "Unique source identifiers:",
    result["source_record_id"].nunique()
)

print("\nASSESSMENT COMPLETENESS")
print("BR assessed:", result["br"].notna().sum())
print("RR assessed:", result["rr"].notna().sum())
print("DR assessed:", result["dr"].notna().sum())

print("\nOUTPUT FILES")
print(OUTPUT_FILE)
print(AUDIT_FILE)

print("\n" + "=" * 70)
print("VALIDATION: PASSED")
print("All original CIA rows preserved.")
print("No many-to-many merge performed.")
print("No source records artificially removed.")
print("No BR, RR or DR values fabricated.")
print("=" * 70)

print("\nTECHNOLOGY ATTRIBUTE EVIDENCE COMPLETED")
