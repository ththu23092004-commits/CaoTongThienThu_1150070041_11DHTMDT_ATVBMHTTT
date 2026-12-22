
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
TABLES = BASE / "results" / "tables"

INPUT = TABLES / "Table_27_Division_Service_Assessment_Input.csv"

OUTPUT = TABLES / "Table_40_Division_Risk_Assessment.csv"
SUMMARY = TABLES / "Table_41_Division_Risk_Readiness.csv"

print("=" * 70)
print("CSMPA DIVISION RISK ASSESSMENT")
print("=" * 70)

if not INPUT.exists():
    raise FileNotFoundError(INPUT)

source = pd.read_csv(INPUT, low_memory=False)

print("\nSOURCE INFORMATION")
print("Input file:", INPUT.name)
print("Division-service records:", len(source))
print("Source columns:", list(source.columns))

# --------------------------------------------------
# 1. DEFINE OUTPUT STRUCTURE
# --------------------------------------------------

output_columns = [
    "division_id",
    "division_name",
    "service_id",
    "service_name",
    "service_risk_sr",
    "service_count",
    "division_risk_gr",
    "assessment_status"
]

# --------------------------------------------------
# 2. HANDLE EMPTY SOURCE
# --------------------------------------------------

if source.empty:

    result = pd.DataFrame(columns=output_columns)

    summary = pd.DataFrame([{
        "division_count": 0,
        "division_service_links": 0,
        "service_risk_available": 0,
        "division_risk_calculated": 0,
        "unassessed_divisions": 0,
        "status": "NOT_CALCULABLE",
        "reason": "No division-service assessment records available"
    }])

    result.to_csv(
        OUTPUT,
        index=False,
        encoding="utf-8-sig"
    )

    summary.to_csv(
        SUMMARY,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nCALCULATION NOT PERFORMED")
    print("Reason: Division-service input contains 0 records.")
    print("No division or service data fabricated.")

else:

    # --------------------------------------------------
    # 3. IDENTIFY SOURCE COLUMNS
    # --------------------------------------------------

    aliases = {
        "division_id": [
            "division_id", "division_code", "division"
        ],
        "division_name": [
            "division_name", "division"
        ],
        "service_id": [
            "service_id", "service_code"
        ],
        "service_name": [
            "service_name", "service"
        ],
        "service_risk_sr": [
            "service_risk_sr", "sr"
        ]
    }

    resolved = {}

    for target, candidates in aliases.items():
        found = [
            col for col in candidates
            if col in source.columns
        ]

        if found:
            resolved[target] = found[0]

    # Division and service identifiers are required.
    for field in [
        "division_id",
        "service_id"
    ]:
        if field not in resolved:
            raise ValueError(
                f"Missing required source field: {field}. "
                f"Available columns: {list(source.columns)}"
            )

    if "service_risk_sr" not in resolved:
        raise ValueError(
            "Service Risk (SR) is not available. "
            "Division Risk cannot be calculated."
        )

    # --------------------------------------------------
    # 4. BUILD DIVISION-SERVICE RECORDS
    # --------------------------------------------------

    result = pd.DataFrame()

    for field in output_columns:
        if field in resolved:
            result[field] = source[resolved[field]]
        elif field in source.columns:
            result[field] = source[field]
        else:
            result[field] = pd.NA

    result["service_risk_sr"] = pd.to_numeric(
        result["service_risk_sr"],
        errors="coerce"
    )

    # --------------------------------------------------
    # 5. VALIDATE SERVICE RISK
    # --------------------------------------------------

    valid = result[
        result["division_id"].notna()
        & result["service_id"].notna()
        & result["service_risk_sr"].notna()
    ].copy()

    # A service must not be counted twice within a division.
    if valid.duplicated(
        ["division_id", "service_id"]
    ).any():
        raise ValueError(
            "Duplicate division-service relationships detected. "
            "Resolve source duplication before calculation."
        )

    # --------------------------------------------------
    # 6. CALCULATE DIVISION RISK
    # --------------------------------------------------

    division_summary = (
        valid.groupby(
            "division_id",
            dropna=False
        )
        .agg(
            service_count=("service_id", "nunique"),
            division_risk_gr=("service_risk_sr", "mean")
        )
        .reset_index()
    )

    division_names = (
        result[
            ["division_id", "division_name"]
        ]
        .dropna(subset=["division_id"])
        .drop_duplicates("division_id")
    )

    division_summary = division_summary.merge(
        division_names,
        on="division_id",
        how="left",
        validate="one_to_one"
    )

    # --------------------------------------------------
    # 7. VALIDATE AND EXPORT
    # --------------------------------------------------

    if not division_summary.empty:
        division_summary["assessment_status"] = "CALCULATED"

    division_summary.to_csv(
        OUTPUT,
        index=False,
        encoding="utf-8-sig"
    )

    summary = pd.DataFrame([{
        "division_count": result["division_id"].nunique(),
        "division_service_links": len(result),
        "service_risk_available": len(valid),
        "division_risk_calculated": len(division_summary),
        "unassessed_divisions": (
            result["division_id"].nunique()
            - len(division_summary)
        ),
        "status": (
            "CALCULATED"
            if len(division_summary) > 0
            else "NOT_CALCULABLE"
        ),
        "reason": (
            "Division Risk calculated from available service risks"
            if len(division_summary) > 0
            else "No valid Service Risk values"
        )
    }])

    summary.to_csv(
        SUMMARY,
        index=False,
        encoding="utf-8-sig"
    )

    print("\nDIVISION RISK RESULTS")
    print(division_summary.to_string(index=False))

    print("\nREADINESS")
    print(summary.to_string(index=False))

print("\nOUTPUT FILES")
print(OUTPUT)
print(SUMMARY)

print("\nNo Division, Service or Risk values fabricated.")
print("DIVISION RISK ASSESSMENT COMPLETED")

