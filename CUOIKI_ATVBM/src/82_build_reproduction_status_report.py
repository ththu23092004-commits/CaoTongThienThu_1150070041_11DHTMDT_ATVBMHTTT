from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed"
TABLES = BASE / "results" / "tables"
REPORTS = BASE / "results" / "reports"
TABLES.mkdir(parents=True, exist_ok=True)
REPORTS.mkdir(parents=True, exist_ok=True)

def load(path):
    p = BASE / path
    if not p.exists():
        return None
    return pd.read_csv(p, dtype=str).fillna("")

def rows(df):
    return 0 if df is None else len(df)

def nonempty_count(df, col):
    if df is None or col not in df.columns:
        return 0
    return int(df[col].astype(str).str.strip().ne("").sum())

# Sources already present in the project as delivered.
processes = load("data/processed/CSMPA_36_processes.csv")
delphi = load("data/processed/Appendix_A_Delphi_Round3.csv")
maturity = load("data/processed/CSMPA_maturity_assessment_input.csv")
control_attr = load("data/processed/CSMPA_control_attribute_input.csv")
tech_input = load("data/processed/CSMPA_technology_attribute_risk_input.csv")
service_input = load("data/processed/CSMPA_service_technology_input.csv")
division_input = load("data/processed/CSMPA_division_service_input.csv")
nvd = load("results/tables/CSMPA_NVD_CVSS_CIA_Evidence.csv")
enterprise = load("data/raw/enterprise/enterprise-application-inventory.csv")
appendix_validation = load("results/tables/Table_45_Original_Appendices_Validation.csv")
formula_tests = load("results/tables/Table_44_CSMPA_Formula_Verification.csv")
nist_summary = load("results/tables/Table_12_Final_NIST_Crosswalk_Summary.csv")

# Evidence-backed status: structural reproduction vs empirical assessment.
items = [
    ("Original process model", rows(processes), "STRUCTURE_REPRODUCED",
     "36 process records are present; compare group counts against paper (6/11/19)."),
    ("Delphi Round 3 published statistics", rows(delphi), "PUBLISHED_SUMMARY_REPRODUCED",
     "36 rows with published aggregate statistics; respondent-level raw answers are not available."),
    ("Appendix A1/C1/D1 validation", rows(appendix_validation), "CELL_LEVEL_VALIDATED",
     "Existing audit reports 330/330 matched fields; this is not whole-paper reproduction."),
    ("Process Maturity empirical assessment", rows(maturity), "NOT_CALCULABLE",
     "36 process templates exist but maturity_level and process_weight are not assessed."),
    ("Control-Attribute empirical assessment", rows(control_attr), "NOT_CALCULABLE",
     "No control-attribute assessment links/impact/weights in the current input."),
    ("Technology risk empirical assessment", rows(tech_input), "NOT_CALCULABLE",
     "Technology assessment template lacks assessed BR/RR/DR inputs; NVD is evidence, not assessor ratings."),
    ("Service risk empirical assessment", rows(service_input), "NOT_CALCULABLE",
     "No service-technology assessment links and assessed DT values."),
    ("Division risk empirical assessment", rows(division_input), "NOT_CALCULABLE",
     "No division-service assessment links and assessed service risks."),
    ("NVD technical evidence extension", rows(nvd), "SUPPLEMENTARY_EVIDENCE_AVAILABLE",
     "NVD/CVSS/CIA evidence is an extension; it does not automatically establish BR, RR or assessor impact."),
    ("Enterprise application inventory extension", rows(enterprise), "SUPPLEMENTARY_INVENTORY_AVAILABLE",
     "Inventory describes applications, vendors and departments; it does not prove technology deployment or CSMPA service mappings."),
    ("Formula engine verification", rows(formula_tests), "UNIT_TESTED_NOT_EMPIRICALLY_VALIDATED",
     "Synthetic unit tests verify code paths, not original organization assessment scores."),
    ("NIST CSF 2.0 -> SP 800-53 extension", 0 if nist_summary is None else int(pd.to_numeric(nist_summary.get("records", pd.Series(dtype=str)), errors="coerce").fillna(0).sum()),
     "SUPPLEMENTARY_CROSSWALK", "This is an additional extension, not original Appendix C1's four standards."),
]
status = pd.DataFrame(items, columns=["component","source_records","status","evidence_and_limitation"])
status.to_csv(TABLES / "Table_63_Final_Reproduction_Status.csv", index=False, encoding="utf-8-sig")

formula_rows = [
    ("Overall maturity", "maturity = sum(pm * pw) / sum(pw)", "pm: assessor-entered process maturity (0-5); pw: assessor-assigned process weight", "User Guide p.15", "Cannot calculate without assessed PM and PW."),
    ("Maturity risk adjustment", "dr selected from Appendix Table 1", "Initial=200%; Informal=150%; Defined=100%; Managed=75%; Optimized=50%", "User Guide p.15, p.18", "Appendix D includes level 0 Non-existent; User Guide risk table does not define a factor for level 0. Do not invent one."),
    ("Technology risk", "tr = sum(br * dr * rr)", "br: externally calculated base risk; dr: maturity risk factor; rr: assessor-entered attribute impact on technology", "User Guide p.16", "NVD CVSS/CIA can support evidence but is not automatically identical to BR or RR."),
    ("Service risk", "sr = sum(tr * dt)", "dt: assessor-entered impact of technology loss on service", "User Guide p.16", "Requires actual service-technology relationships and DT."),
    ("Division risk", "gr = sum(sr) / ns", "ns: number of services in the division", "User Guide p.16", "Requires actual division-service relationships and service risks."),
    ("Attribute risk", "ar = sum(br * dr * rr) / na", "na: number of technology instances for the attribute; assessor risk override takes precedence", "User Guide pp.16-17", "Requires technology-attribute instances and valid BR/DR/RR or documented override."),
    ("Control effectiveness", "ce = 100% - sum(ar * ir)", "ir: assessor-entered impact of each attribute on the control", "User Guide p.17", "Requires Control-Attribute links, attribute risk and IR."),
    ("Overall effectiveness", "effectiveness = sum(ce * cw) / sum(cw)", "cw: assessor-assigned control weight", "User Guide p.17", "Requires assessed CE and CW."),
    ("Potential cyber risk cost", "sc = sr * (sv + bv)", "sv: service value; bv: breach cost", "User Guide p.17", "Requires assessed service risk, service value and breach cost."),
]
formulas = pd.DataFrame(formula_rows, columns=["component","published_formula_or_rule","variable_definition","source_location","reproduction_limit"])
formulas.to_csv(TABLES / "Table_64_User_Guide_Formula_Specification.csv", index=False, encoding="utf-8-sig")

# Summary report: avoid a misleading single percentage for unlike workstreams.
lines = [
    "CSMPA REPRODUCTION STATUS REPORT",
    "=" * 72,
    "",
    "INTERPRETATION",
    "This report separates reproduction of published structure/statistics from",
    "empirical assessment of an organization. A single overall percentage is",
    "not defensible because the workstreams have different denominators and",
    "some original respondent/organizational data were not published.",
    "",
    "CONFIRMED COMPLETED WORK",
    "- 36-process model is present in the project.",
    "- Appendix A1, C1 and D1 audit previously reported 330/330 matched fields.",
    "- Delphi Round 3 aggregate statistics are present for 36 processes.",
    "- Formula engine has 23 synthetic unit tests (verify separately from empirical results).",
    "",
    "NOT YET EMPIRICALLY CALCULABLE",
    "- Overall maturity: process maturity levels (PM) and weights (PW) are blank.",
    "- Technology risk: assessed BR, RR and valid DR inputs are missing.",
    "- Service risk: service-technology relationships and DT are missing.",
    "- Division risk: division-service relationships and assessed service risks are missing.",
    "- Control effectiveness: control-attribute links, attribute risk and IR are missing.",
    "- Overall effectiveness: CE and CW are missing.",
    "- Potential cyber risk cost: SR, SV and BV are missing.",
    "",
    "IMPORTANT SOURCE LIMITATIONS",
    "- The paper reports aggregate Delphi statistics; it does not provide individual expert response records.",
    "- The Supplementary User Guide describes formulas and assessor-entered fields, but does not provide a complete organization-level assessment dataset.",
    "- User Guide maturity risk factors list Initial, Informal, Defined, Managed and Optimized. Appendix D includes level 0 Non-existent, for which the guide's risk-factor table does not specify a factor.",
    "- NVD/CVSS/CIA and enterprise inventory are supplementary evidence, not substitutes for assessor-entered CSMPA values or confirmed business-service relationships.",
    "- NIST CSF 2.0 -> SP 800-53 is an additional extension, not the original four-framework Appendix C1 mapping.",
    "",
    "OUTPUT TABLES",
    "- Table_63_Final_Reproduction_Status.csv",
    "- Table_64_User_Guide_Formula_Specification.csv",
]
(REPORTS / "CSMPA_Reproduction_Status_Report.txt").write_text("\n".join(lines), encoding="utf-8")
print(status.to_string(index=False))
print("\nCreated:")
print(TABLES / "Table_63_Final_Reproduction_Status.csv")
print(TABLES / "Table_64_User_Guide_Formula_Specification.csv")
print(REPORTS / "CSMPA_Reproduction_Status_Report.txt")
