
from pathlib import Path
import pandas as pd
import re
import math

BASE = Path(__file__).resolve().parent.parent
TABLES = BASE / "results" / "tables"

print("=" * 70)
print("CSMPA ORIGINAL APPENDICES VALIDATION")
print("=" * 70)

# ==================================================
# 1. ORIGINAL APPENDIX A - TABLE A1
# Mean, Median, Mode, Standard Deviation, IQR
# ==================================================

original_a = [
    ("SP.1", 4.8, 5, 5, 0.42, 0),
    ("SP.2", 4.4, 4.5, 5, 0.70, 1),
    ("SP.3", 4.1, 4, 4, 0.32, 0),
    ("SP.4", 3.9, 4, 4, 0.74, 0.75),
    ("SP.5", 3.8, 4, 4, 0.79, 1),
    ("SP.6", 4.7, 5, 5, 0.48, 0.75),

    ("TP.1", 3.7, 4, 4, 0.48, 0.75),
    ("TP.2", 4.4, 4, 4, 0.52, 1),
    ("TP.3", 4.3, 4, 4, 0.67, 1),
    ("TP.4", 4.7, 5, 5, 0.48, 0.75),
    ("TP.5", 4.6, 5, 5, 0.52, 1),
    ("TP.6", 4.2, 4, 4, 0.42, 0),
    ("TP.7", 3.9, 4, 4, 0.57, 0),
    ("TP.8", 4.3, 4, 4, 0.67, 1),
    ("TP.9", 4.7, 5, 5, 0.48, 0.75),
    ("TP.10", 4.5, 4.5, 5, 0.53, 1),
    ("TP.11", 4.1, 4, 4, 0.74, 0.75),

    ("OP.1", 5.0, 5, 5, 0.00, 0),
    ("OP.2", 4.9, 5, 5, 0.32, 0),
    ("OP.3", 4.7, 5, 5, 0.48, 0.75),
    ("OP.4", 4.8, 5, 5, 0.42, 0),
    ("OP.5", 4.5, 4.5, 5, 0.53, 1),
    ("OP.6", 4.8, 5, 5, 0.42, 0),
    ("OP.7", 4.3, 4, 4, 0.67, 1),
    ("OP.8", 4.7, 5, 5, 0.48, 0.75),
    ("OP.9", 4.6, 5, 5, 0.52, 1),
    ("OP.10", 3.9, 4, 4, 0.74, 0.75),
    ("OP.11", 4.6, 5, 5, 0.52, 1),
    ("OP.12", 4.1, 4, 4, 0.74, 0.75),
    ("OP.13", 4.3, 4, 4, 0.48, 0.75),
    ("OP.14", 3.7, 4, 4, 0.67, 1),
    ("OP.15", 4.5, 5, 5, 0.71, 1),
    ("OP.16", 4.8, 5, 5, 0.42, 0),
    ("OP.17", 4.7, 5, 5, 0.48, 0.75),
    ("OP.18", 4.8, 5, 5, 0.63, 0),
    ("OP.19", 4.6, 5, 5, 0.52, 1),
]

metrics = [
    "mean", "median", "mode",
    "standard_deviation", "iqr"
]

reference_a = pd.DataFrame(
    original_a,
    columns=["process_code"] + metrics
)

# ==================================================
# 2. ORIGINAL APPENDIX C - TABLE C1
# ==================================================

original_c = [
    ("SP.1", "", "", "GV.OV;GV.RR", ""),
    ("SP.2", "SSP-2;SSP-6", "", "", ""),
    ("SP.3", "GP-3", "11", "", "APO13.01/3"),
    ("SP.4", "TSP-3;TSP-6", "2", "PR.IR", ""),
    ("SP.5", "", "8.3", "RS.CO", ""),
    ("SP.6", "SSP-1", "", "", ""),

    ("TP.1", "", "1", "GV.PO", ""),
    ("TP.2", "SSP-4;TSP-2", "", "GV.RR", ""),
    ("TP.3", "TSP-4", "12", "ID.IM", ""),
    ("TP.4", "", "3;4", "ID.RA;GV.RM", "APO13.02"),
    ("TP.5", "", "6", "GV.SC", ""),
    ("TP.6", "OSP-3", "", "", ""),
    ("TP.7", "OSP-2", "", "", ""),
    ("TP.8", "OSP-8", "5", "PR.PS", ""),
    ("TP.9", "GP-2;OSP-19;OSP-21", "10", "", ""),
    ("TP.10", "", "", "PR.AA", ""),
    ("TP.11", "TSP-9;TSP-11", "7", "PR.AT", ""),

    ("OP.1", "TSP-14;OSP-22;OSP-23;OSP-28",
     "8", "DE.AE;DE.CM", "DSS05.07"),

    ("OP.2", "OSP-24", "",
     "RS.MA;RS.CO;RS.MI;RS.AN;RC.RP;RC.CO", ""),

    ("OP.3", "OSP-17", "", "", "DSS05.01"),
    ("OP.4", "OSP-12", "", "PR.AA", "DSS05.04"),
    ("OP.5", "OSP-11", "", "PR.AA", "DSS05.04"),
    ("OP.6", "", "", "PR.AA", "DSS05.04"),
    ("OP.7", "OSP-16", "", "", "DSS05.02"),
    ("OP.8", "", "", "PR.PS", "DSS05.03"),
    ("OP.9", "", "", "ID.RA", ""),
    ("OP.10", "OSP-6", "", "", ""),
    ("OP.11", "OSP-7", "", "", ""),
    ("OP.12", "OSP-25", "", "RS.AN", ""),
    ("OP.13", "", "", "ID.RA", ""),
    ("OP.14", "TSP-7;TSP-8;TSP-10", "", "", ""),
    ("OP.15", "", "", "", "DSS05.03"),
    ("OP.16", "", "", "PR.AA", ""),
    ("OP.17", "OSP-10", "", "PR.DS;RC.RP", "DSS04.07"),
    ("OP.18", "OSP-4;OSP-9", "9", "ID.RA", ""),
    ("OP.19", "", "", "PR.DS", ""),
]

standards = [
    "ISM3", "ISO_27022", "NIST_CSF", "COBIT"
]

reference_c = pd.DataFrame(
    original_c,
    columns=["process_code"] + standards
)

# ==================================================
# 3. ORIGINAL APPENDIX D
# ==================================================

reference_d = {
    0: "Non-existent",
    1: "Initial",
    2: "Informal",
    3: "Defined",
    4: "Managed and Measurable",
    5: "Optimized",
}

# ==================================================
# 4. LOAD REPRODUCED RESULTS
# ==================================================

a_path = TABLES / "Table_1_Delphi_Round3_Process_Results.csv"
c_path = TABLES / "Table_30_Standards_Crosswalk_Reproduced.csv"
d_path = TABLES / "Table_32_Maturity_Level_Definitions.csv"

for path in [a_path, c_path, d_path]:
    if not path.exists():
        raise FileNotFoundError(path)

a = pd.read_csv(a_path, dtype=str).fillna("")
c = pd.read_csv(c_path, dtype=str).fillna("")
d = pd.read_csv(d_path, dtype=str).fillna("")

def normalize_header(value):
    return re.sub(r"[^a-z0-9]", "", value.lower())

def find_column(df, aliases):
    lookup = {
        normalize_header(col): col
        for col in df.columns
    }

    for alias in aliases:
        key = normalize_header(alias)
        if key in lookup:
            return lookup[key]

    return None

def process_index(df):
    key = find_column(df, [
        "process_code", "code", "process_id"
    ])

    if key is None:
        raise ValueError("Missing process identifier")

    df = df.copy()
    df[key] = df[key].str.strip().str.upper()

    if df[key].duplicated().any():
        raise ValueError("Duplicate process identifiers")

    return df.set_index(key)

a = process_index(a)
c = process_index(c)

audit = []

def record(section, process, field, expected, actual, status):
    audit.append({
        "appendix": section,
        "process_code": process,
        "field": field,
        "original": expected,
        "reproduced": actual,
        "status": status
    })

# ==================================================
# 5. APPENDIX A - NUMERIC COMPARISON
# ==================================================

aliases = {
    "mean": ["mean", "average", "mean_score"],
    "median": ["median", "median_score"],
    "mode": ["mode", "mode_score"],
    "standard_deviation": [
        "standard_deviation", "std_dev", "std",
        "sd", "stdev", "standard deviation"
    ],
    "iqr": ["iqr", "interquartile_range"]
}

for row in reference_a.to_dict("records"):
    code = row["process_code"]

    for metric in metrics:
        expected = row[metric]
        col = find_column(a, aliases[metric])

        if code not in a.index or col is None:
            record("A1", code, metric,
                   expected, "", "MISSING")
            continue

        actual = a.at[code, col]

        try:
            value = float(actual)
            passed = math.isclose(
                value, expected,
                rel_tol=0,
                abs_tol=0.000001
            )
        except (ValueError, TypeError):
            passed = False

        record(
            "A1", code, metric,
            expected, actual,
            "MATCH" if passed else "DIFFERENT"
        )

# ==================================================
# 6. APPENDIX C - CELL BY CELL COMPARISON
# ==================================================

def normalize_mapping(value):
    value = str(value).strip().upper()

    tokens = re.split(r"[;,，\n]+", value)

    return sorted(
        token.strip()
        for token in tokens
        if token.strip()
    )

for row in reference_c.to_dict("records"):
    code = row["process_code"]

    for field in standards:
        expected = row[field]
        col = find_column(c, [field])

        if code not in c.index or col is None:
            record("C1", code, field,
                   expected, "", "MISSING")
            continue

        actual = c.at[code, col]

        passed = (
            normalize_mapping(expected)
            == normalize_mapping(actual)
        )

        record(
            "C1", code, field,
            expected, actual,
            "MATCH" if passed else "DIFFERENT"
        )

# ==================================================
# 7. APPENDIX D - LEVEL AND NAME COMPARISON
# ==================================================

level_col = find_column(d, ["level", "maturity_level"])
name_col = find_column(d, ["maturity_name", "name"])

for level, expected in reference_d.items():

    actual = ""
    status = "MISSING"

    if level_col and name_col:
        levels = pd.to_numeric(
            d[level_col], errors="coerce"
        )

        rows = d.loc[levels == level, name_col]

        if len(rows) == 1:
            actual = rows.iloc[0]

            status = (
                "MATCH"
                if actual.strip().lower()
                == expected.lower()
                else "DIFFERENT"
            )
        elif len(rows) > 1:
            status = "DUPLICATE"

    record("D1", str(level), "maturity_name",
           expected, actual, status)

# ==================================================
# 8. EXPORT VALIDATION
# ==================================================

audit_df = pd.DataFrame(audit)

summary = (
    audit_df.groupby(["appendix", "status"])
    .size()
    .reset_index(name="records")
)

differences = audit_df[
    audit_df["status"] != "MATCH"
].copy()

reference_a.to_csv(
    TABLES / "Appendix_A1_Original_Reference.csv",
    index=False, encoding="utf-8-sig"
)

reference_c.to_csv(
    TABLES / "Appendix_C1_Original_Reference.csv",
    index=False, encoding="utf-8-sig"
)

audit_df.to_csv(
    TABLES / "Table_45_Original_Appendices_Validation.csv",
    index=False, encoding="utf-8-sig"
)

summary.to_csv(
    TABLES / "Table_46_Appendices_Validation_Summary.csv",
    index=False, encoding="utf-8-sig"
)

differences.to_csv(
    TABLES / "Table_47_Appendices_Differences.csv",
    index=False, encoding="utf-8-sig"
)

print("\nVALIDATION SUMMARY")
print(summary.to_string(index=False))

print("\nTOTAL COMPARISONS:", len(audit_df))
print("MATCHED:", (audit_df["status"] == "MATCH").sum())
print("DIFFERENCES OR MISSING:", len(differences))

if not differences.empty:
    print("\nDIFFERENCES:")
    print(differences.to_string(index=False))

print("\nOUTPUT FILES:")
print("Table_45_Original_Appendices_Validation.csv")
print("Table_46_Appendices_Validation_Summary.csv")
print("Table_47_Appendices_Differences.csv")

print("\nAppendix B descriptions require separate text validation.")
print("Appendix D validation covers level numbers and names.")
print("Original Delphi respondent-level data is not reconstructed.")
print("No original research values were overwritten.")

print("\nAPPENDICES VALIDATION COMPLETED")

