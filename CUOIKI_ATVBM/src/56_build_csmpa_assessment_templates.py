
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed"
TABLES = BASE / "results" / "tables"

MATURITY_SOURCE = DATA / "CSMPA_maturity_assessment_input.csv"
TECH_SOURCE = TABLES / "Table_14_Technology_Product_Risk_Evidence.csv"
CIA_SOURCE = TABLES / "Table_20_CVSS_CIA_Normalized_Evidence.csv"

print("=" * 65)
print("CSMPA ASSESSMENT INPUT FINALIZATION")
print("=" * 65)

def load_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing required source: {path}")
    return pd.read_csv(path, low_memory=False)

# -------------------------------------------------
# 1. MATURITY ASSESSMENT
# -------------------------------------------------

maturity = load_csv(MATURITY_SOURCE)

maturity = maturity.loc[
    :, ~maturity.columns.duplicated()
].copy()

maturity = maturity.drop_duplicates(
    subset=["process_code"]
)

for col in ["pm", "pw"]:
    maturity[col] = pd.NA

maturity["maturity_status"] = "PENDING_ASSESSMENT"
maturity["assessment_source"] = ""
maturity["assessment_evidence"] = ""

maturity.to_csv(
    TABLES / "Table_23_Maturity_Assessment_Input.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nMATURITY")
print("Processes:", len(maturity))
print("PM assessed:", maturity["pm"].notna().sum())
print("PW assigned:", maturity["pw"].notna().sum())

# -------------------------------------------------
# 2. TECHNOLOGY INVENTORY AND NVD EVIDENCE
# -------------------------------------------------

technology = load_csv(TECH_SOURCE)

required = [
    "vendor", "product", "unique_cves",
    "average_cvss", "maximum_cvss"
]

missing = [c for c in required if c not in technology.columns]

if missing:
    raise ValueError(f"Missing technology columns: {missing}")

technology = technology.drop_duplicates(
    subset=["vendor", "product"]
).copy()

# NVD evidence is retained separately from CSMPA risk ratings.
technology["br"] = pd.NA
technology["rr"] = pd.NA
technology["dr"] = pd.NA
technology["technology_risk"] = pd.NA
technology["risk_status"] = "EVIDENCE_ONLY"
technology["assessment_evidence"] = (
    "NVD CVE/CVSS evidence; BR and RR not assessed"
)

technology.to_csv(
    TABLES / "Table_24_Technology_Risk_Assessment_Input.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nTECHNOLOGY")
print("Technologies:", len(technology))
print("NVD evidence records retained")
print("BR assessed:", technology["br"].notna().sum())
print("RR assessed:", technology["rr"].notna().sum())

# -------------------------------------------------
# 3. CIA EVIDENCE INVENTORY
# -------------------------------------------------

cia = load_csv(CIA_SOURCE)

cia_columns = [
    "cve_id", "source_year", "vendor", "product",
    "cvss_version", "confidentiality_impact",
    "integrity_impact", "availability_impact",
    "cia_source_format", "cia_complete"
]

missing = [c for c in cia_columns if c not in cia.columns]

if missing:
    raise ValueError(f"Missing CIA columns: {missing}")

cia[cia_columns].to_csv(
    TABLES / "Table_25_CIA_Attribute_Evidence.csv",
    index=False,
    encoding="utf-8-sig"
)

# -------------------------------------------------
# 4. SERVICE - TECHNOLOGY ASSESSMENT
# -------------------------------------------------

service_technology = pd.DataFrame(columns=[
    "service_id",
    "service_name",
    "technology_vendor",
    "technology_product",
    "dt",
    "assessment_evidence",
    "assessment_status"
])

service_technology.to_csv(
    TABLES / "Table_26_Service_Technology_Assessment_Input.csv",
    index=False,
    encoding="utf-8-sig"
)

# -------------------------------------------------
# 5. DIVISION - SERVICE ASSESSMENT
# -------------------------------------------------

division_service = pd.DataFrame(columns=[
    "division_id",
    "division_name",
    "service_id",
    "service_name",
    "assessment_evidence",
    "assessment_status"
])

division_service.to_csv(
    TABLES / "Table_27_Division_Service_Assessment_Input.csv",
    index=False,
    encoding="utf-8-sig"
)

# -------------------------------------------------
# 6. CONTROL - ATTRIBUTE ASSESSMENT
# -------------------------------------------------

control_attribute = pd.DataFrame(columns=[
    "process_code",
    "control_id",
    "control_name",
    "attribute_id",
    "attribute_name",
    "ir",
    "cw",
    "assessment_evidence",
    "assessment_status"
])

control_attribute.to_csv(
    TABLES / "Table_28_Control_Attribute_Assessment_Input.csv",
    index=False,
    encoding="utf-8-sig"
)

# -------------------------------------------------
# 7. DATA COMPLETENESS SUMMARY
# -------------------------------------------------

summary = pd.DataFrame([
    {
        "component": "Maturity",
        "source_records": len(maturity),
        "assessed_records": int(maturity["pm"].notna().sum()),
        "status": "PENDING_ASSESSMENT"
    },
    {
        "component": "Technology",
        "source_records": len(technology),
        "assessed_records": 0,
        "status": "NVD_EVIDENCE_AVAILABLE_BR_RR_PENDING"
    },
    {
        "component": "CIA Evidence",
        "source_records": len(cia),
        "assessed_records": int(cia["cia_complete"].sum()),
        "status": "SOURCE_EVIDENCE_AVAILABLE"
    },
    {
        "component": "Service Risk",
        "source_records": 0,
        "assessed_records": 0,
        "status": "PENDING_SERVICE_ASSESSMENT"
    },
    {
        "component": "Division Risk",
        "source_records": 0,
        "assessed_records": 0,
        "status": "PENDING_DIVISION_MAPPING"
    },
    {
        "component": "Control Effectiveness",
        "source_records": 0,
        "assessed_records": 0,
        "status": "PENDING_CONTROL_ATTRIBUTE_ASSESSMENT"
    }
])

summary.to_csv(
    TABLES / "Table_29_CSMPA_Assessment_Completeness.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nOUTPUT FILES")
for name in [
    "Table_23_Maturity_Assessment_Input.csv",
    "Table_24_Technology_Risk_Assessment_Input.csv",
    "Table_25_CIA_Attribute_Evidence.csv",
    "Table_26_Service_Technology_Assessment_Input.csv",
    "Table_27_Division_Service_Assessment_Input.csv",
    "Table_28_Control_Attribute_Assessment_Input.csv",
    "Table_29_CSMPA_Assessment_Completeness.csv"
]:
    print(TABLES / name)

print("\nNo maturity scores, weights or risk ratings fabricated.")
print("CSMPA ASSESSMENT INPUT FINALIZATION COMPLETED")

