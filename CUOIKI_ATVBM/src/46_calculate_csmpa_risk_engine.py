
import pandas as pd
from pathlib import Path

BASE = Path("data/processed")
RESULTS = Path("results/tables")
RESULTS.mkdir(parents=True, exist_ok=True)

FILES = {
    "technology": BASE / "CSMPA_technology_attribute_risk_input.csv",
    "service": BASE / "CSMPA_service_technology_input.csv",
    "division": BASE / "CSMPA_division_service_input.csv",
    "control": BASE / "CSMPA_control_attribute_input.csv",
    "maturity": RESULTS / "Table_6_Overall_Maturity_Summary.csv"
}

def load_csv(path):
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")
    return pd.read_csv(path)

def require_columns(df, columns, name):
    missing = set(columns) - set(df.columns)
    if missing:
        raise ValueError(
            f"{name}: missing columns {sorted(missing)}"
        )

def numeric(df, columns, name):
    for col in columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

        if df[col].isna().any():
            raise ValueError(
                f"{name}: missing or invalid values in {col}"
            )

def save(df, filename):
    df.to_csv(
        RESULTS / filename,
        index=False,
        encoding="utf-8-sig"
    )

print("=" * 65)
print("CSMPA RISK AND EFFECTIVENESS ENGINE")
print("=" * 65)

# Load inputs
tech = load_csv(FILES["technology"])
service = load_csv(FILES["service"])
division = load_csv(FILES["division"])
control = load_csv(FILES["control"])
maturity = load_csv(FILES["maturity"])

# Required input structures
require_columns(
    tech,
    [
        "technology_id", "attribute_id",
        "base_risk", "risk_adjustment_factor",
        "importance_rating"
    ],
    "Technology input"
)

require_columns(
    service,
    [
        "service_id", "technology_id",
        "delta_technology_risk"
    ],
    "Service input"
)

require_columns(
    division,
    ["division_id", "service_id"],
    "Division input"
)

require_columns(
    control,
    [
        "control_id", "attribute_id",
        "impact_rating", "control_weight"
    ],
    "Control input"
)

# Stop safely if assessment data is unavailable
input_counts = {
    "Technology attributes": len(tech),
    "Service-technology links": len(service),
    "Division-service links": len(division),
    "Control-attribute links": len(control)
}

print("\nINPUT RECORD COUNTS")

for name, count in input_counts.items():
    print(f"{name}: {count}")

if any(count == 0 for count in input_counts.values()):
    status = pd.DataFrame([
        {
            "component": name,
            "records": count,
            "status": "MISSING_ASSESSMENT_DATA" if count == 0
                      else "INPUT_AVAILABLE"
        }
        for name, count in input_counts.items()
    ])

    save(status, "CSMPA_risk_engine_input_status.csv")

    print("\nCALCULATION NOT PERFORMED")
    print("Reason: assessment input records are incomplete.")
    print("No risk values have been invented.")
    print("\nStatus file:")
    print(RESULTS / "CSMPA_risk_engine_input_status.csv")
    raise SystemExit(0)

# Validate numerical inputs
numeric(
    tech,
    [
        "base_risk",
        "risk_adjustment_factor",
        "importance_rating"
    ],
    "Technology input"
)

numeric(
    service,
    ["delta_technology_risk"],
    "Service input"
)

numeric(
    control,
    ["impact_rating", "control_weight"],
    "Control input"
)

if (tech["base_risk"] < 0).any():
    raise ValueError("Base risk cannot be negative.")

if (tech["risk_adjustment_factor"] <= 0).any():
    raise ValueError("Risk adjustment factor must be positive.")

if (tech["importance_rating"] < 0).any():
    raise ValueError("Importance rating cannot be negative.")

if (service["delta_technology_risk"] < 0).any():
    raise ValueError("Delta technology risk cannot be negative.")

if (control["control_weight"] <= 0).any():
    raise ValueError("Control weight must be positive.")

# 1. TECHNOLOGY RISK
# tr = sum(base risk * maturity adjustment * importance rating)

tech["technology_attribute_risk"] = (
    tech["base_risk"]
    * tech["risk_adjustment_factor"]
    * tech["importance_rating"]
)

technology_risk = (
    tech.groupby("technology_id", as_index=False)
    ["technology_attribute_risk"]
    .sum()
    .rename(columns={
        "technology_attribute_risk": "technology_risk"
    })
)

save(
    tech,
    "Table_7_Technology_Attribute_Risk.csv"
)

save(
    technology_risk,
    "Table_8_Technology_Risk.csv"
)

# 2. SERVICE RISK
# sr = sum(technology risk * delta technology risk)

service_calc = service.merge(
    technology_risk,
    on="technology_id",
    how="left",
    validate="many_to_one"
)

if service_calc["technology_risk"].isna().any():
    raise ValueError(
        "Some service technology IDs have no technology risk."
    )

service_calc["service_technology_risk"] = (
    service_calc["technology_risk"]
    * service_calc["delta_technology_risk"]
)

service_risk = (
    service_calc.groupby("service_id", as_index=False)
    ["service_technology_risk"]
    .sum()
    .rename(columns={
        "service_technology_risk": "service_risk"
    })
)

save(
    service_calc,
    "Table_9_Service_Technology_Risk.csv"
)

save(
    service_risk,
    "Table_10_Service_Risk.csv"
)

# 3. DIVISION RISK
# gr = average service risk in each division

division_calc = division.merge(
    service_risk,
    on="service_id",
    how="left",
    validate="many_to_one"
)

if division_calc["service_risk"].isna().any():
    raise ValueError(
        "Some division services have no service risk."
    )

division_risk = (
    division_calc.groupby("division_id", as_index=False)
    ["service_risk"]
    .mean()
    .rename(columns={
        "service_risk": "division_risk"
    })
)

save(
    division_risk,
    "Table_11_Division_Risk.csv"
)

# 4. ATTRIBUTE RISK
# ar = average technology-related risk per attribute

attribute_risk = (
    tech.groupby("attribute_id", as_index=False)
    ["technology_attribute_risk"]
    .mean()
    .rename(columns={
        "technology_attribute_risk": "attribute_risk"
    })
)

save(
    attribute_risk,
    "Table_12_Attribute_Risk.csv"
)

# 5. CONTROL EFFECTIVENESS
# ce = 100 - sum(attribute risk * impact rating)

control_calc = control.merge(
    attribute_risk,
    on="attribute_id",
    how="left",
    validate="many_to_one"
)

if control_calc["attribute_risk"].isna().any():
    raise ValueError(
        "Some control attributes have no calculated attribute risk."
    )

control_calc["weighted_attribute_risk"] = (
    control_calc["attribute_risk"]
    * control_calc["impact_rating"]
)

control_effectiveness = (
    control_calc.groupby("control_id", as_index=False)
    .agg(
        total_weighted_attribute_risk=(
            "weighted_attribute_risk", "sum"
        ),
        control_weight=("control_weight", "first")
    )
)

control_effectiveness["control_effectiveness"] = (
    100
    - control_effectiveness["total_weighted_attribute_risk"]
)

if (
    (control_effectiveness["control_effectiveness"] < 0)
    | (control_effectiveness["control_effectiveness"] > 100)
).any():
    raise ValueError(
        "Control effectiveness outside 0-100. "
        "Check risk and impact measurement scales."
    )

save(
    control_calc,
    "Table_13_Control_Attribute_Effectiveness.csv"
)

save(
    control_effectiveness,
    "Table_14_Control_Effectiveness.csv"
)

# 6. OVERALL EFFECTIVENESS
# weighted average of control effectiveness

total_weight = control_effectiveness["control_weight"].sum()

overall_effectiveness = (
    (
        control_effectiveness["control_effectiveness"]
        * control_effectiveness["control_weight"]
    ).sum()
    / total_weight
)

overall = pd.DataFrame([{
    "total_technologies": technology_risk["technology_id"].nunique(),
    "total_services": service_risk["service_id"].nunique(),
    "total_divisions": division_risk["division_id"].nunique(),
    "total_attributes": attribute_risk["attribute_id"].nunique(),
    "total_controls": len(control_effectiveness),
    "overall_control_effectiveness": overall_effectiveness
}])

save(overall, "Table_15_Overall_Effectiveness.csv")

print("\nCALCULATION RESULTS")
print("Technology records:", len(technology_risk))
print("Service records:", len(service_risk))
print("Division records:", len(division_risk))
print("Attribute records:", len(attribute_risk))
print("Control records:", len(control_effectiveness))
print(
    "Overall effectiveness:",
    round(overall_effectiveness, 4), "%"
)

print("\nOUTPUT DIRECTORY:", RESULTS)
print("CSMPA RISK ENGINE COMPLETED")

