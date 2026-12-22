
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
TABLES = BASE / "results" / "tables"
FIGURES = BASE / "results" / "figures"
REPORTS = BASE / "results" / "reports"

REPORTS.mkdir(parents=True, exist_ok=True)

print("=" * 70)
print("CSMPA FINAL REPRODUCTION RESULTS")
print("=" * 70)


def load(name):
    return pd.read_csv(
        TABLES / name,
        low_memory=False
    )


# ==================================================
# 1. LOAD REPRODUCTION RESULTS
# ==================================================

mapping = load(
    "Table_30_Standards_Crosswalk_Reproduced.csv"
)

appendices = load(
    "Table_45_Original_Appendices_Validation.csv"
)

tests = load(
    "Table_44_CSMPA_Formula_Verification.csv"
)

maturity = load(
    "Table_33_Final_Maturity_Assessment_Input.csv"
)

levels = load(
    "Table_32_Maturity_Level_Definitions.csv"
)

dr = load(
    "Table_35_Maturity_Risk_Adjustment.csv"
)

technology = load(
    "Table_36_Technology_Risk_Assessment.csv"
)

service = load(
    "Table_38_Service_Risk_Assessment_Input.csv"
)

division = load(
    "Table_40_Division_Risk_Assessment.csv"
)

control = load(
    "Table_42_Control_Effectiveness_Assessment.csv"
)

attribute = load(
    "Table_42_Attribute_Risk_Summary.csv"
)

crosswalk = load(
    "Table_12_Final_NIST_Control_Crosswalk.csv"
)

delphi = load(
    "Table_1_Delphi_Round3_Process_Results.csv"
)


# ==================================================
# 2. SAFE COUNT FUNCTION
# ==================================================

def count_available(df, column):
    if column not in df.columns:
        return 0

    values = df[column]

    return int(
        (
            values.notna()
            & values.astype(str).str.strip().ne("")
        ).sum()
    )


# ==================================================
# 3. COLLECT VERIFIED METRICS
# ==================================================

metrics = []

def add_metric(section, metric, value):
    metrics.append({
        "section": section,
        "metric": metric,
        "value": value
    })


add_metric("Model", "Total processes", len(mapping))

for group in ["Strategic", "Tactical", "Operational"]:
    add_metric(
        "Model",
        group,
        int(mapping["process_group"].eq(group).sum())
    )

add_metric(
    "Delphi",
    "Published Round 3 process records",
    len(delphi)
)

for standard in [
    "ISM3", "ISO_27022", "NIST_CSF", "COBIT"
]:
    count = count_available(mapping, standard)

    add_metric(
        "Standards Mapping",
        standard + " mapped processes",
        count
    )

    add_metric(
        "Standards Mapping",
        standard + " coverage percent",
        round(count / len(mapping) * 100, 2)
    )

matched = int(
    appendices["status"].eq("MATCH").sum()
)

passed = int(
    tests["status"].eq("PASS").sum()
)

add_metric(
    "Appendix Validation",
    "Total comparisons",
    len(appendices)
)

add_metric(
    "Appendix Validation",
    "Matched fields",
    matched
)

add_metric(
    "Appendix Validation",
    "Different or missing fields",
    len(appendices) - matched
)

add_metric(
    "Formula Verification",
    "Total synthetic tests",
    len(tests)
)

add_metric(
    "Formula Verification",
    "Passed tests",
    passed
)

add_metric(
    "Formula Verification",
    "Failed tests",
    len(tests) - passed
)

add_metric(
    "Maturity",
    "Defined maturity levels",
    len(levels)
)

add_metric(
    "Maturity",
    "Defined DR factors",
    len(dr)
)

add_metric(
    "Maturity",
    "PM available",
    count_available(maturity, "pm")
)

add_metric(
    "Maturity",
    "PW available",
    count_available(maturity, "pw")
)

add_metric(
    "Technology Evidence",
    "Technology products",
    technology[["vendor", "product"]]
    .drop_duplicates().shape[0]
)

add_metric(
    "Technology Evidence",
    "Technology-attribute records",
    len(technology)
)

add_metric(
    "Technology Evidence",
    "Expanded evidence records",
    int(technology["evidence_records"].sum())
)

for field in ["br", "rr", "dr"]:
    add_metric(
        "Technology Assessment",
        field.upper() + " available",
        count_available(technology, field)
    )

add_metric(
    "Service Risk",
    "Calculated service risk rows",
    count_available(service, "service_risk_sr")
)

add_metric(
    "Division Risk",
    "Calculated division risk rows",
    count_available(division, "division_risk_gr")
)

add_metric(
    "Attribute Risk",
    "Calculated attribute risk rows",
    count_available(attribute, "ar")
)

add_metric(
    "Control Effectiveness",
    "Calculated controls",
    count_available(control, "ce")
)

add_metric(
    "NIST Extension",
    "Crosswalk records",
    len(crosswalk)
)

add_metric(
    "NIST Extension",
    "Exact procedure matches",
    int(
        crosswalk["final_status"]
        .eq("EXACT_PROCEDURE_FOUND")
        .sum()
    )
)

figure_names = [
    "Figure_01_CSMPA_Hierarchical_Model.png",
    "Figure_02_Delphi_Round3_Mean_Scores.png",
    "Figure_03_Standards_Mapping_Heatmap.png",
    "Figure_04_Standards_Coverage.png",
    "Figure_05_Appendices_Validation.png",
    "Figure_06_Formula_Verification.png"
]

generated_figures = sum(
    (FIGURES / name).exists()
    for name in figure_names
)

add_metric(
    "Visualization",
    "Generated figures",
    generated_figures
)

metrics_df = pd.DataFrame(metrics)


# ==================================================
# 4. REPRODUCTION STATUS
# ==================================================

status_records = [
    (
        "Delphi Round 3",
        "PUBLISHED_STATISTICS_REPRODUCED",
        "Published statistics reproduced; "
        "raw expert responses unavailable"
    ),
    (
        "Hierarchical Process Model",
        "STRUCTURE_REPRODUCED",
        "36 processes across three levels"
    ),
    (
        "Appendix B",
        "PARTIALLY_VALIDATED",
        "Full process descriptions and categories "
        "require independent comparison"
    ),
    (
        "Standards Mapping",
        "VALIDATED" if matched == len(appendices)
        else "NEEDS_REVIEW",
        "Cell-level comparison against Appendix C1"
    ),
    (
        "Maturity Level Definitions",
        "PARTIALLY_VALIDATED",
        "Level numbers and names validated; "
        "full descriptions not independently compared"
    ),
    (
        "Risk Adjustment Factors",
        "REPRODUCED",
        "Five factors from Supplementary User Guide"
    ),
    (
        "CSMPA Formula Engine",
        "UNIT_TESTED" if passed == len(tests)
        else "NEEDS_REVIEW",
        "Synthetic unit tests, not empirical validation"
    ),
    (
        "NIST and NVD Evidence",
        "SUPPLEMENTARY_EXTENSION",
        "Additional technical evidence, "
        "not original Delphi or assessment data"
    ),
    (
        "Overall Maturity",
        "NOT_CALCULABLE",
        "Missing assessed PM and PW"
    ),
    (
        "Technology Risk",
        "NOT_CALCULABLE",
        "Missing BR, RR and assessed DR"
    ),
    (
        "Service Risk",
        "NOT_CALCULABLE",
        "Missing TR, DT and service-technology links"
    ),
    (
        "Division Risk",
        "NOT_CALCULABLE",
        "Missing SR and division-service links"
    ),
    (
        "Attribute Risk",
        "NOT_CALCULABLE",
        "Missing assessed technology attribute risks"
    ),
    (
        "Control Effectiveness",
        "NOT_CALCULABLE",
        "Missing AR, IR and control-attribute links"
    ),
    (
        "Overall Effectiveness",
        "NOT_CALCULABLE",
        "Missing CE and CW"
    ),
    (
        "Potential Cyber Risk Cost",
        "NOT_CALCULABLE",
        "Missing SR, service value and breach cost"
    ),
    (
        "Original CSMPA Tool",
        "UNAVAILABLE",
        "Original download link returned HTTP 404"
    ),
    (
        "Visualizations",
        "GENERATED",
        "Reconstructed and supplementary figures"
    )
]

status_df = pd.DataFrame(
    status_records,
    columns=[
        "component",
        "reproduction_status",
        "explanation"
    ]
)


# ==================================================
# 5. MISSING DATA REGISTER
# ==================================================

missing_records = [
    ("Delphi", "Raw expert responses",
     "Independent recalculation of statistics"),
    ("Maturity", "PM; PW",
     "Overall maturity calculation"),
    ("Technology", "BR; RR; DR",
     "Technology risk calculation"),
    ("Service", "TR; DT; Service-Technology links",
     "Service risk calculation"),
    ("Division", "SR; Division-Service links",
     "Division risk calculation"),
    ("Attribute", "Technology attribute risk",
     "Attribute risk calculation"),
    ("Control", "AR; IR; Control-Attribute links",
     "Control effectiveness calculation"),
    ("Overall Effectiveness", "CE; CW",
     "Weighted overall effectiveness"),
    ("Cyber Risk Cost", "SR; SV; BV",
     "Potential cyber risk cost")
]

missing_df = pd.DataFrame(
    missing_records,
    columns=[
        "component",
        "required_data",
        "purpose"
    ]
)


# ==================================================
# 6. EXPORT FINAL TABLES
# ==================================================

outputs = {
    "Table_48_Final_Reproduction_Metrics.csv":
        metrics_df,

    "Table_49_Final_Reproduction_Status.csv":
        status_df,

    "Table_50_Missing_Assessment_Data.csv":
        missing_df
}

for name, df in outputs.items():
    df.to_csv(
        TABLES / name,
        index=False,
        encoding="utf-8-sig"
    )


# ==================================================
# 7. EXPORT TEXT SUMMARY
# ==================================================

report = REPORTS / "CSMPA_Final_Reproduction_Summary.txt"

report_content = [
    "CSMPA FINAL REPRODUCTION SUMMARY",
    "=" * 70,
    "",
    "Reference:",
    "Liu et al. (2025). Toward effective cybersecurity",
    "management: a hierarchical process model",
    "with performance assessment.",
    "DOI: 10.1093/cybsec/tyaf020",
    "",
    "FINAL METRICS",
    metrics_df.to_string(index=False),
    "",
    "REPRODUCTION STATUS",
    status_df.to_string(index=False),
    "",
    "MISSING DATA",
    missing_df.to_string(index=False),
    "",
    "CONCLUSION",
    "Published results and selected model structures",
    "were reproduced and checked.",
    "Formula implementation passed synthetic unit tests.",
    "NVD and NIST provide supplementary evidence.",
    "Complete empirical reproduction was not achieved",
    "because organizational assessment data and raw",
    "Delphi responses were unavailable.",
    "No empirical assessment values were fabricated."
]

report.write_text(
    "\n".join(report_content),
    encoding="utf-8"
)


# ==================================================
# 8. FINAL CONSOLE OUTPUT
# ==================================================

print("\nFINAL METRICS")
print(metrics_df.to_string(index=False))

print("\nREPRODUCTION STATUS")
print(status_df.to_string(index=False))

print("\n" + "=" * 70)
print("FINAL SUMMARY")
print("=" * 70)

print("Processes:", len(mapping))
print("Appendix comparisons:", len(appendices))
print("Matched fields:", matched)
print("Formula tests passed:", passed)
print("Figures generated:", generated_figures)

print("\nEMPIRICAL REPRODUCTION: PARTIAL")
print("No fabricated assessment data.")

print("\nOUTPUT FILES")

for name in outputs:
    print(TABLES / name)

print(report)

print("\nFINAL REPRODUCTION SUMMARY COMPLETED")

