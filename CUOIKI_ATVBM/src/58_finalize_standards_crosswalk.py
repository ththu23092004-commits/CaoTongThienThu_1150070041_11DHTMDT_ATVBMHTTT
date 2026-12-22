
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
DATA = BASE / "data" / "processed"
TABLES = BASE / "results" / "tables"

SOURCE = DATA / "CSMPA_standards_mapping.csv"

print("=" * 65)
print("CSMPA STANDARDS CROSSWALK REPRODUCTION")
print("=" * 65)

if not SOURCE.exists():
    raise FileNotFoundError(SOURCE)

df = pd.read_csv(SOURCE, dtype=str).fillna("")

required = [
    "process_code",
    "process_name",
    "process_group",
    "ISM3",
    "ISO_27022",
    "NIST_CSF",
    "COBIT"
]

missing = [c for c in required if c not in df.columns]

if missing:
    raise ValueError(f"Missing columns: {missing}")

df = df[required].copy()

# Validate unique processes
duplicate_codes = df[
    df.duplicated("process_code", keep=False)
]

expected_groups = {
    "Strategic": 6,
    "Tactical": 11,
    "Operational": 19
}

expected_mappings = {
    "ISM3": 23,
    "ISO_27022": 12,
    "NIST_CSF": 24,
    "COBIT": 11
}

results = []

def add_result(item, expected, actual, status):
    results.append({
        "validation_item": item,
        "expected": expected,
        "actual": actual,
        "status": status
    })

# Process count
add_result(
    "Total processes",
    36,
    len(df),
    "PASS" if len(df) == 36 else "FAIL"
)

# Unique process codes
add_result(
    "Unique process codes",
    36,
    df["process_code"].nunique(),
    "PASS" if df["process_code"].nunique() == 36 else "FAIL"
)

# Duplicate check
add_result(
    "Duplicate process codes",
    0,
    len(duplicate_codes),
    "PASS" if duplicate_codes.empty else "FAIL"
)

# Group validation
for group, expected in expected_groups.items():
    actual = int((df["process_group"] == group).sum())

    add_result(
        f"{group} processes",
        expected,
        actual,
        "PASS" if actual == expected else "FAIL"
    )

# Standards mapping coverage
for column, expected in expected_mappings.items():
    actual = int(
        df[column].astype(str).str.strip().ne("").sum()
    )

    add_result(
        f"{column} mapped processes",
        expected,
        actual,
        "PASS" if actual == expected else "FAIL"
    )

# Missing process codes
expected_codes = (
    [f"SP.{i}" for i in range(1, 7)]
    + [f"TP.{i}" for i in range(1, 12)]
    + [f"OP.{i}" for i in range(1, 20)]
)

missing_codes = sorted(set(expected_codes) - set(df["process_code"]))
unexpected_codes = sorted(set(df["process_code"]) - set(expected_codes))

add_result(
    "Missing process codes",
    0,
    len(missing_codes),
    "PASS" if not missing_codes else "FAIL"
)

add_result(
    "Unexpected process codes",
    0,
    len(unexpected_codes),
    "PASS" if not unexpected_codes else "FAIL"
)

# Export reproduced table
output = TABLES / "Table_30_Standards_Crosswalk_Reproduced.csv"

df.to_csv(
    output,
    index=False,
    encoding="utf-8-sig"
)

# Export validation
validation = pd.DataFrame(results)

validation.to_csv(
    TABLES / "Table_31_Standards_Crosswalk_Validation.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nPROCESS DISTRIBUTION")
print(df.groupby("process_group").size().to_string())

print("\nSTANDARDS COVERAGE")

for column in expected_mappings:
    count = df[column].astype(str).str.strip().ne("").sum()
    print(f"{column}: {count}/{len(df)}")

print("\nVALIDATION RESULTS")
print(validation.to_string(index=False))

print("\nMISSING CODES:", missing_codes)
print("UNEXPECTED CODES:", unexpected_codes)

print("\nOUTPUT FILES:")
print(output)
print(TABLES / "Table_31_Standards_Crosswalk_Validation.csv")

if (validation["status"] == "PASS").all():
    print("\nSTRUCTURAL VALIDATION: PASSED")
else:
    print("\nSTRUCTURAL VALIDATION: NEEDS REVIEW")

print("\nCROSSWALK REPRODUCTION COMPLETED")
print("Note: Structural validation does not establish cell-by-cell")
print("equivalence with the original Appendix C.")

