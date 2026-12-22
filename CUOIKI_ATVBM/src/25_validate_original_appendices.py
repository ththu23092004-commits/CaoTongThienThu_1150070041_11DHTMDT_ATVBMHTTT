
import csv
from pathlib import Path

BASE = Path("data/processed")

files = {
    "Appendix A": (BASE / "Appendix_A_Delphi_Round3.csv", "process_code"),
    "Appendix B": (BASE / "CSMPA_36_processes.csv", "code"),
    "Appendix C": (BASE / "CSMPA_standards_mapping.csv", "process_code")
}

data = {}

for name, (path, code_column) in files.items():
    if not path.exists():
        raise FileNotFoundError(path)

    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    data[name] = rows

    print("\n" + "=" * 50)
    print(name)
    print("=" * 50)
    print("Records:", len(rows))

codes = {
    name: [row[column] for row in rows]
    for name, rows in data.items()
    for _, column in [files[name]]
}

print("\nPROCESS CODE VALIDATION")

reference = set(codes["Appendix A"])

for name, values in codes.items():
    print(name, ":", len(set(values)), "unique codes")

    if name != "Appendix A":
        print("Missing codes:", sorted(reference - set(values)))
        print("Extra codes:", sorted(set(values) - reference))

print("\nDUPLICATE CHECK")

for name, values in codes.items():
    print(name, "duplicates:", len(values) - len(set(values)))

print("\nAPPENDIX A STATISTICS")

stats = [
    "mean",
    "median",
    "mode",
    "standard_deviation",
    "iqr"
]

for col in stats:
    missing = sum(
        1 for row in data["Appendix A"]
        if not row[col].strip()
    )
    print(col, "missing:", missing)

print("\nVALIDATION COMPLETED")
