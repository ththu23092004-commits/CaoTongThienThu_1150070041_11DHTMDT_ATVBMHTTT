
from pathlib import Path
from openpyxl import load_workbook

FILE = Path(
    "data/raw/NIST_CSF2_Informative_References.xlsx"
)

if not FILE.exists():
    raise FileNotFoundError(FILE)

workbook = load_workbook(FILE, read_only=True, data_only=True)

print("FILE:", FILE.name)
print("SHEETS:", workbook.sheetnames)

for sheet in workbook.worksheets:
    print("\n" + "=" * 60)
    print("SHEET:", sheet.title)
    print("ROWS:", sheet.max_row)
    print("COLUMNS:", sheet.max_column)

    for row in sheet.iter_rows(min_row=1, max_row=min(8, sheet.max_row),
                               values_only=True):
        print(row)

workbook.close()

