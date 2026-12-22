
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
TABLES = BASE / "results" / "tables"

TECH_FILE = TABLES / "Table_36_Technology_Risk_Assessment.csv"
CONTROL_FILE = TABLES / "Table_28_Control_Attribute_Assessment_Input.csv"

OUTPUT = TABLES / "Table_42_Control_Effectiveness_Assessment.csv"
SUMMARY = TABLES / "Table_43_Control_Effectiveness_Readiness.csv"
ATTRIBUTE_OUTPUT = TABLES / "Table_42_Attribute_Risk_Summary.csv"

print("=" * 70)
print("CSMPA CONTROL EFFECTIVENESS ASSESSMENT")
print("=" * 70)

for path in [TECH_FILE, CONTROL_FILE]:
    if not path.exists():
        raise FileNotFoundError(path)

tech = pd.read_csv(TECH_FILE, low_memory=False)
control = pd.read_csv(CONTROL_FILE, low_memory=False)

# --------------------------------------------------
# 1. VALIDATE TECHNOLOGY RISK INPUT
# --------------------------------------------------

required_tech = [
    "vendor", "product", "attribute",
    "br", "dr", "rr"
]

missing = [c for c in required_tech if c not in tech.columns]

if missing:
    raise ValueError(
        f"Technology assessment missing columns: {missing}"
    )

for col in ["br", "dr", "rr"]:
    tech[col] = pd.to_numeric(tech[col], errors="coerce")

# --------------------------------------------------
# 2. CALCULATE ATTRIBUTE RISK
# --------------------------------------------------

# Guide page 16:
# AR = sum(BR * DR * RR) / number of instances (na)

tech["technology_attribute_risk"] = (
    tech["br"] * tech["dr"] * tech["rr"]
)

attribute_summary = (
    tech.groupby("attribute")
    .agg(
        technology_instances=("product", "size"),
        assessed_instances=("technology_attribute_risk",
                            lambda x: x.notna().sum()),
        attribute_risk_sum=("technology_attribute_risk",
                            lambda x: x.sum(min_count=1))
    )
    .reset_index()
)

attribute_summary["ar"] = (
    attribute_summary["attribute_risk_sum"]
    / attribute_summary["assessed_instances"].replace(0, pd.NA)
)

attribute_summary["assessment_status"] = (
    attribute_summary["assessed_instances"]
    == attribute_summary["technology_instances"]
).map({
    True: "COMPLETE",
    False: "INCOMPLETE"
})

attribute_summary.loc[
    attribute_summary["assessed_instances"] == 0,
    "assessment_status"
] = "NOT_CALCULABLE"

attribute_summary.to_csv(
    ATTRIBUTE_OUTPUT,
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 3. VALIDATE CONTROL-ATTRIBUTE INPUT
# --------------------------------------------------

print("\nSOURCE RECORDS")
print("Technology records:", len(tech))
print("Control-attribute records:", len(control))

# Preserve original control mappings.
result = control.copy()

# Flexible field detection.
aliases = {
    "control_id": ["control_id", "control_code", "id"],
    "attribute": ["attribute", "attribute_name"],
    "ir": ["ir", "impact_rating", "impact_rating_ir"]
}

resolved = {}

for target, candidates in aliases.items():
    found = [c for c in candidates if c in result.columns]
    if found:
        resolved[target] = found[0]

if len(result) > 0:
    for field in ["control_id", "attribute"]:
        if field not in resolved:
            raise ValueError(
                f"Control input missing {field}. "
                f"Available columns: {list(result.columns)}"
            )

    if "ir" not in resolved:
        result["ir"] = pd.NA
        resolved["ir"] = "ir"

    # --------------------------------------------------
    # 4. LINK ATTRIBUTE RISK TO CONTROL
    # --------------------------------------------------

    result["attribute"] = (
        result[resolved["attribute"]].astype(str).str.strip()
    )

    result = result.merge(
        attribute_summary[["attribute", "ar",
                           "assessment_status"]],
        on="attribute",
        how="left",
        validate="many_to_one"
    )

    result["ir"] = pd.to_numeric(
        result[resolved["ir"]], errors="coerce"
    )

    result["attribute_control_risk"] = (
        result["ar"] * result["ir"]
    )

    # --------------------------------------------------
    # 5. CALCULATE CONTROL EFFECTIVENESS
    # --------------------------------------------------

    grouped = (
        result.groupby(resolved["control_id"])
        .agg(
            attribute_count=("attribute", "nunique"),
            assessed_attributes=("attribute_control_risk",
                                 lambda x: x.notna().sum()),
            total_attribute_risk=("attribute_control_risk",
                                  lambda x: x.sum(min_count=1))
        )
        .reset_index()
    )

    grouped = grouped.rename(
        columns={resolved["control_id"]: "control_id"}
    )

    grouped["ce"] = (
        100 - grouped["total_attribute_risk"]
    )

    complete = (
        grouped["attribute_count"]
        == grouped["assessed_attributes"]
    ) & grouped["total_attribute_risk"].notna()

    grouped.loc[~complete, "ce"] = pd.NA

    grouped["assessment_status"] = complete.map({
        True: "CALCULATED",
        False: "NOT_CALCULABLE"
    })

    grouped.to_csv(
        OUTPUT,
        index=False,
        encoding="utf-8-sig"
    )

else:
    grouped = pd.DataFrame(columns=[
        "control_id",
        "attribute_count",
        "assessed_attributes",
        "total_attribute_risk",
        "ce",
        "assessment_status"
    ])

    grouped.to_csv(
        OUTPUT,
        index=False,
        encoding="utf-8-sig"
    )

# --------------------------------------------------
# 6. READINESS SUMMARY
# --------------------------------------------------

summary = pd.DataFrame([{
    "technology_attribute_records": len(tech),
    "attributes": tech["attribute"].nunique(),
    "attribute_risk_calculated": int(
        attribute_summary["ar"].notna().sum()
    ),
    "control_attribute_links": len(control),
    "controls_assessed": int(
        grouped["ce"].notna().sum()
    ),
    "controls_not_calculable": int(
        grouped["ce"].isna().sum()
    ),
    "status": (
        "CALCULATED"
        if len(grouped) > 0 and grouped["ce"].notna().all()
        else "NOT_CALCULABLE"
    )
}])

summary.to_csv(
    SUMMARY,
    index=False,
    encoding="utf-8-sig"
)

# --------------------------------------------------
# 7. FINAL REPORT
# --------------------------------------------------

print("\nATTRIBUTE RISK")
print(attribute_summary.to_string(index=False))

print("\nCONTROL EFFECTIVENESS")
print(grouped.to_string(index=False))

print("\nREADINESS")
print(summary.to_string(index=False))

print("\nOUTPUT FILES")
print(ATTRIBUTE_OUTPUT)
print(OUTPUT)
print(SUMMARY)

print("\nNo BR, RR or IR values fabricated.")
print("CONTROL EFFECTIVENESS ASSESSMENT COMPLETED")

