from pathlib import Path
from openpyxl import load_workbook
import json

ROOT = Path(__file__).resolve().parents[1]

files = list(
    (ROOT / "data" / "raw").rglob(
        "Scenario II_CSAM domains_main controls.xlsx"
    )
)

if len(files) != 1:
    raise RuntimeError(
        f"Expected exactly 1 workbook, found {len(files)}: {files}"
    )

SOURCE = files[0]

print("=" * 75)
print("ORIGINAL CSAM CONTROL-ATTRIBUTE WORKBOOK AUDIT")
print("=" * 75)

print("SOURCE:", SOURCE)

wb = load_workbook(
    SOURCE,
    read_only=True,
    data_only=True
)

summary = []

for ws in wb.worksheets:

    print("\n" + "=" * 75)
    print("SHEET:", ws.title)
    print("ROWS:", ws.max_row)
    print("COLUMNS:", ws.max_column)

    nonempty_rows = []

    for row in ws.iter_rows(values_only=True):

        values = [
            str(v).strip() if v is not None else ""
            for v in row
        ]

        if any(values):
            nonempty_rows.append(values)

    print("\nNONEMPTY ROWS:", len(nonempty_rows))

    for i, row in enumerate(nonempty_rows[:12], 1):
        print(f"\nROW {i}:")
        print(json.dumps(
            row,
            ensure_ascii=False,
            indent=2
        ))

    keywords = [
        "control",
        "attribute",
        "process",
        "impact",
        "risk",
        "weight",
        "technology"
    ]

    matches = []

    for i, row in enumerate(nonempty_rows):
        joined = " ".join(row).lower()

        if any(k in joined for k in keywords):
            matches.append(i + 1)

    summary.append({
        "sheet": ws.title,
        "rows": ws.max_row,
        "columns": ws.max_column,
        "nonempty_rows": len(nonempty_rows),
        "keyword_matches": len(matches)
    })

print("\n" + "=" * 75)
print("WORKBOOK SUMMARY")
print("=" * 75)

for item in summary:
    print(item)

print("\nWORKBOOK AUDIT COMPLETED")
