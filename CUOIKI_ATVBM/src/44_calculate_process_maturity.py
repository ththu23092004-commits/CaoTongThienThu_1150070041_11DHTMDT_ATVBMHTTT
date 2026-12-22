
import pandas as pd
from pathlib import Path

BASE = Path("data/processed")
OUTPUT = Path("results/tables")

OUTPUT.mkdir(parents=True, exist_ok=True)

INPUT_FILE = BASE / "CSMPA_maturity_assessment_input.csv"
LEVEL_FILE = BASE / "Appendix_D_Maturity_Levels.csv"

# Risk adjustment factors explicitly specified in the CSMPA User Guide.
# Level 0 has no factor specified in the guide, so it is not inferred.
RISK_FACTORS = {
    1: 2.00,
    2: 1.50,
    3: 1.00,
    4: 0.75,
    5: 0.50
}

# Load input files
assessment = pd.read_csv(INPUT_FILE)
levels = pd.read_csv(LEVEL_FILE)

assessment = assessment.loc[:, ~assessment.columns.duplicated()]
levels = levels.loc[:, ~levels.columns.duplicated()]

# Validate required columns
required = {
    "process_code",
    "process_name",
    "process_group",
    "maturity_level",
    "process_weight",
    "assessment_status"
}

missing_columns = required - set(assessment.columns)

if missing_columns:
    raise ValueError(
        f"Missing input columns: {sorted(missing_columns)}"
    )

# Normalize and convert data
assessment["maturity_level"] = pd.to_numeric(
    assessment["maturity_level"], errors="coerce"
)

assessment["process_weight"] = pd.to_numeric(
    assessment["process_weight"], errors="coerce"
)

levels["level"] = pd.to_numeric(
    levels["level"], errors="coerce"
)

# Build maturity reference table
levels["risk_adjustment_factor"] = levels["level"].map(
    RISK_FACTORS
)

levels["risk_adjustment_percent"] = (
    levels["risk_adjustment_factor"] * 100
)

levels["factor_status"] = levels["level"].apply(
    lambda x: (
        "NOT_SPECIFIED_IN_USER_GUIDE"
        if x == 0
        else "DEFINED_IN_USER_GUIDE"
    )
)

levels.to_csv(
    OUTPUT / "Table_4_Maturity_Risk_Adjustment.csv",
    index=False,
    encoding="utf-8-sig"
)

# Validate maturity assessment values
valid_levels = set(levels["level"].dropna().astype(int))

assessment["valid_maturity_level"] = (
    assessment["maturity_level"].isin(valid_levels)
)

assessment["valid_weight"] = (
    assessment["process_weight"].notna()
    & (assessment["process_weight"] > 0)
)

assessment["risk_adjustment_factor"] = (
    assessment["maturity_level"].map(RISK_FACTORS)
)

assessment["maturity_contribution"] = (
    assessment["maturity_level"]
    * assessment["process_weight"]
)

assessment["assessment_complete"] = (
    assessment["valid_maturity_level"]
    & assessment["valid_weight"]
    & assessment["assessment_status"].astype(str).str.upper().eq("ASSESSED")
)

# Calculate only when every process has valid assessment data
total_processes = len(assessment)
assessed_processes = int(
    assessment["assessment_complete"].sum()
)

overall_maturity = None
overall_risk_factor = None
overall_maturity_name = None

if (
    total_processes > 0
    and assessed_processes == total_processes
):
    total_weight = assessment["process_weight"].sum()

    if total_weight > 0:
        overall_maturity = (
            assessment["maturity_contribution"].sum()
            / total_weight
        )

        # Map maturity score to the maturity level intervals.
        # The intervals follow the six ordered maturity levels.
        if overall_maturity < 1:
            overall_level = 0
        elif overall_maturity < 2:
            overall_level = 1
        elif overall_maturity < 3:
            overall_level = 2
        elif overall_maturity < 4:
            overall_level = 3
        elif overall_maturity < 5:
            overall_level = 4
        else:
            overall_level = 5

        level_row = levels[
            levels["level"] == overall_level
        ]

        if not level_row.empty:
            overall_maturity_name = level_row.iloc[0][
                "maturity_name"
            ]

        overall_risk_factor = RISK_FACTORS.get(
            overall_level
        )

# Export process-level assessment
assessment.to_csv(
    OUTPUT / "Table_5_Process_Maturity_Assessment.csv",
    index=False,
    encoding="utf-8-sig"
)

# Export overall calculation status
summary = pd.DataFrame([{
    "total_processes": total_processes,
    "assessed_processes": assessed_processes,
    "unassessed_processes": total_processes - assessed_processes,
    "assessment_completion_percent": round(
        assessed_processes / total_processes * 100, 2
    ) if total_processes else 0,
    "overall_maturity_score": overall_maturity,
    "overall_maturity_level": (
        overall_maturity_name
        if overall_maturity_name is not None
        else "NOT_CALCULATED"
    ),
    "overall_risk_adjustment_factor": overall_risk_factor,
    "calculation_status": (
        "COMPLETED"
        if overall_maturity is not None
        else "WAITING_FOR_ASSESSMENT_DATA"
    )
}])

summary.to_csv(
    OUTPUT / "Table_6_Overall_Maturity_Summary.csv",
    index=False,
    encoding="utf-8-sig"
)

print("=" * 60)
print("CSMPA MATURITY CALCULATION")
print("=" * 60)

print("Total processes:", total_processes)
print("Assessed processes:", assessed_processes)
print("Unassessed processes:", total_processes - assessed_processes)

if overall_maturity is not None:
    print("Overall maturity:", round(overall_maturity, 4))
    print("Maturity level:", overall_maturity_name)
    print("Risk adjustment factor:", overall_risk_factor)
else:
    print("Overall maturity: NOT CALCULATED")
    print("Reason: Actual maturity ratings and weights are missing.")

print("\nOUTPUT FILES:")
print(OUTPUT / "Table_4_Maturity_Risk_Adjustment.csv")
print(OUTPUT / "Table_5_Process_Maturity_Assessment.csv")
print(OUTPUT / "Table_6_Overall_Maturity_Summary.csv")

print("\nMATURITY CALCULATION COMPLETED")

