
import pandas as pd
from pathlib import Path

OUTPUT = Path("data/processed")
OUTPUT.mkdir(parents=True, exist_ok=True)

# Technology attribute risk assessment
technology_columns = [
    "technology_id",
    "technology_name",
    "process_code",
    "attribute_id",
    "attribute_name",
    "base_risk",
    "risk_adjustment_factor",
    "importance_rating",
    "technology_attribute_risk",
    "assessment_status"
]

# Service and technology dependencies
service_columns = [
    "service_id",
    "service_name",
    "technology_id",
    "delta_technology_risk",
    "assessment_status"
]

# Division and service relationships
division_columns = [
    "division_id",
    "division_name",
    "service_id",
    "service_name",
    "assessment_status"
]

# Control and security attribute relationships
control_columns = [
    "control_id",
    "control_name",
    "attribute_id",
    "attribute_name",
    "impact_rating",
    "control_weight",
    "assessment_status"
]

templates = {
    "CSMPA_technology_attribute_risk_input.csv": technology_columns,
    "CSMPA_service_technology_input.csv": service_columns,
    "CSMPA_division_service_input.csv": division_columns,
    "CSMPA_control_attribute_input.csv": control_columns
}

print("=" * 60)
print("CSMPA TECHNOLOGY RISK INPUT GENERATION")
print("=" * 60)

for filename, columns in templates.items():
    path = OUTPUT / filename

    # Preserve existing assessment data
    if not path.exists():
        pd.DataFrame(columns=columns).to_csv(
            path,
            index=False,
            encoding="utf-8-sig"
        )

    print("CREATED/AVAILABLE:", path)

print("\nINPUT STRUCTURES")

for filename in templates:
    df = pd.read_csv(OUTPUT / filename)
    print(f"{filename}: {len(df)} records")

print("\nNOTE:")
print("No assessment values have been fabricated.")
print("Actual technology, service, division and attribute")
print("assessment data must come from an evidence-based assessment.")

print("\nTECHNOLOGY RISK INPUT GENERATION COMPLETED")

