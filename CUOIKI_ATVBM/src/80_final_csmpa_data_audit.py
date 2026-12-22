
from pathlib import Path
import pandas as pd

ROOT = Path(".")
OUT = ROOT / "results" / "reports"
OUT.mkdir(parents=True, exist_ok=True)

# All paths refer to existing project datasets.
SOURCES = [
    {
        "component": "Overall Maturity",
        "path": "data/processed/CSMPA_maturity_assessment_input.csv",
        "required": ["process_code", "maturity_level", "process_weight"],
        "note": "PM and PW must come from assessment evidence."
    },
    {
        "component": "Technology Risk",
        "path": "data/processed/CSMPA_technology_attribute_risk_input.csv",
        "required": ["br", "rr", "dr"],
        "note": "BR must be independently calculated; RR assessed; DR maturity-derived."
    },
    {
        "component": "Service Risk",
        "path": "data/processed/CSMPA_service_technology_input.csv",
        "required": ["service_id", "technology_id"],
        "note": "Requires actual service-technology relationships and DT."
    },
    {
        "component": "Division Risk",
        "path": "data/processed/CSMPA_division_service_input.csv",
        "required": ["division_id", "service_id"],
        "note": "Requires actual division-service relationships."
    },
    {
        "component": "Control Effectiveness",
        "path": "data/processed/CSMPA_control_attribute_input.csv",
        "required": ["control_id", "attribute_id"],
        "note": "Requires actual control-attribute links, AR and IR."
    },
    {
        "component": "Enterprise Inventory",
        "path": "data/raw/enterprise/enterprise-application-inventory.csv",
        "required": [
            "Application Name",
            "Vendor",
            "Responsible Department"
        ],
        "note": "Supporting organizational inventory, not a CSMPA service catalog."
    },
    {
        "component": "NVD CIA Evidence",
        "path": "results/tables/CSMPA_NVD_CVSS_CIA_Evidence.csv",
        "required": ["cve_id"],
        "note": "Technical vulnerability evidence; not automatically BR."
    },
    {
        "component": "Standards Crosswalk",
        "path": "results/tables/Table_30_Standards_Crosswalk_Reproduced.csv",
        "required": ["process_code"],
        "note": "Structural mapping evidence, not assessment scores."
    }
]

def inspect(spec):
    path = ROOT / spec["path"]

    result = {
        "component": spec["component"],
        "file": spec["path"],
        "exists": path.exists(),
        "records": 0,
        "columns": "",
        "missing_columns": "",
        "empty_required_fields": "",
        "status": "NOT_AVAILABLE",
        "note": spec["note"]
    }

    if not path.exists():
        return result

    try:
        df = pd.read_csv(path, dtype=str, keep_default_na=False)

        result["records"] = len(df)
        result["columns"] = ";".join(df.columns)

        missing_columns = [
            c for c in spec["required"]
            if c not in df.columns
        ]

        result["missing_columns"] = ";".join(missing_columns)

        if missing_columns:
            result["status"] = "SCHEMA_INCOMPLETE"
            return result

        if len(df) == 0:
            result["status"] = "NO_RECORDS"
            return result

        empty_fields = {}

        for col in spec["required"]:
            count = int(
                df[col].astype(str).str.strip().eq("").sum()
            )

            if count:
                empty_fields[col] = count

        result["empty_required_fields"] = ";".join(
            f"{k}:{v}" for k, v in empty_fields.items()
        )

        if empty_fields:
            result["status"] = "INCOMPLETE_VALUES"
        else:
            result["status"] = "STRUCTURE_AVAILABLE"

    except Exception as e:
        result["status"] = f"READ_ERROR: {str(e)}"

    return result


print("=" * 75)
print("FINAL CSMPA INPUT DATA AUDIT")
print("=" * 75)

results = [inspect(spec) for spec in SOURCES]

report = pd.DataFrame(results)

print("\nDATA READINESS")
print(
    report[
        ["component", "records", "status"]
    ].to_string(index=False)
)

print("\nMISSING COLUMNS")
for _, row in report.iterrows():
    if row["missing_columns"]:
        print(row["component"], ":", row["missing_columns"])

print("\nINCOMPLETE REQUIRED VALUES")
for _, row in report.iterrows():
    if row["empty_required_fields"]:
        print(
            row["component"],
            ":",
            row["empty_required_fields"]
        )

output = OUT / "CSMPA_Final_Input_Audit.csv"

report.to_csv(
    output,
    index=False,
    encoding="utf-8-sig"
)

print("\nFINAL AUDIT SUMMARY")
print("Datasets inspected:", len(report))
print("Available files:", int(report["exists"].sum()))
print("Output:", output)

print("\nNo data was modified.")
print("No assessment values were fabricated.")
print("No risk formulas were executed.")

print("\nFINAL CSMPA INPUT AUDIT COMPLETED")

