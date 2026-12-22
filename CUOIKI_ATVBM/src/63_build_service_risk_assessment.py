
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
TABLES = BASE / "results" / "tables"

SERVICE_FILE = TABLES / "Table_26_Service_Technology_Assessment_Input.csv"
TECH_FILE = TABLES / "Table_36_Technology_Risk_Assessment.csv"

OUTPUT = TABLES / "Table_38_Service_Risk_Assessment_Input.csv"
SUMMARY = TABLES / "Table_39_Service_Risk_Readiness.csv"

print("=" * 65)
print("CSMPA SERVICE RISK ASSESSMENT")
print("=" * 65)

for path in [SERVICE_FILE, TECH_FILE]:
    if not path.exists():
        raise FileNotFoundError(path)

service = pd.read_csv(SERVICE_FILE, low_memory=False)
tech = pd.read_csv(TECH_FILE, low_memory=False)

# Preserve original service-technology records.
service = service.loc[
    :, ~service.columns.duplicated()
].copy()

tech = tech.loc[
    :, ~tech.columns.duplicated()
].copy()

print("\nSOURCE RECORDS")
print("Service-technology links:", len(service))
print("Technology-attribute records:", len(tech))

# Preserve source columns and add assessment fields.
result = service.copy()

for column in [
    "technology_risk_tr",
    "delta_technology_risk_dt",
    "service_risk_sr"
]:
    if column not in result.columns:
        result[column] = pd.NA

if "assessment_status" not in result.columns:
    result["assessment_status"] = "PENDING_ASSESSMENT"

# No calculation without actual TR and DT.
if len(result) > 0:
    complete = (
        result["technology_risk_tr"].notna()
        & result["delta_technology_risk_dt"].notna()
    )

    result.loc[
        complete, "service_risk_sr"
    ] = (
        result.loc[complete, "technology_risk_tr"]
        * result.loc[complete, "delta_technology_risk_dt"]
    )

    result.loc[
        complete, "assessment_status"
    ] = "CALCULATED"

    result.loc[
        ~complete, "assessment_status"
    ] = "NOT_CALCULABLE"

result.to_csv(
    OUTPUT,
    index=False,
    encoding="utf-8-sig"
)

# Readiness report
summary = pd.DataFrame([{
    "service_technology_links": len(result),
    "technology_risk_available": int(
        result["technology_risk_tr"].notna().sum()
    ),
    "delta_technology_risk_available": int(
        result["delta_technology_risk_dt"].notna().sum()
    ),
    "service_risk_calculated": int(
        result["service_risk_sr"].notna().sum()
    ),
    "unassessed_records": int(
        result["service_risk_sr"].isna().sum()
    ),
    "readiness_status": (
        "CALCULATED"
        if len(result) > 0
        and result["service_risk_sr"].notna().all()
        else "NOT_CALCULABLE"
    )
}])

summary.to_csv(
    SUMMARY,
    index=False,
    encoding="utf-8-sig"
)

print("\nSERVICE RISK RESULTS")
print(summary.to_string(index=False))

print("\nOUTPUT FILES")
print(OUTPUT)
print(SUMMARY)

print("\nNo TR or DT values fabricated.")
print("SERVICE RISK ASSESSMENT COMPLETED")

