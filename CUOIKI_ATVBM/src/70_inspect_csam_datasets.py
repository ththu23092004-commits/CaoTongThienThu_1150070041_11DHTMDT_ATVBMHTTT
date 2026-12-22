
from pathlib import Path
import pandas as pd
from docx import Document
from openpyxl import load_workbook
import json

BASE = Path("data/raw/csam")
OUT = Path("results/reports")
OUT.mkdir(parents=True, exist_ok=True)

report = []

print("=" * 65)
print("CSAM DATASET DEEP INSPECTION")
print("=" * 65)

# Inspect Excel files
for path in sorted(BASE.rglob("*.xlsx")):
    print(f"\nEXCEL: {path}")

    try:
        wb = load_workbook(path, read_only=True, data_only=True)

        for ws in wb.worksheets:
            rows = list(ws.iter_rows(values_only=True))

            nonempty = [
                row for row in rows
                if any(v is not None for v in row)
            ]

            print(f"\nSheet: {ws.title}")
            print("Rows:", len(nonempty))

            for row in nonempty[:6]:
                print(row)

            report.append({
                "file": str(path),
                "type": "EXCEL",
                "sheet": ws.title,
                "nonempty_rows": len(nonempty),
                "sample": str(nonempty[:6])
            })

        wb.close()

    except Exception as e:
        print("ERROR:", e)

# Inspect Word files
for path in sorted(BASE.rglob("*.docx")):
    print(f"\nWORD: {path}")

    try:
        doc = Document(path)

        paragraphs = [
            p.text.strip()
            for p in doc.paragraphs
            if p.text.strip()
        ]

        tables = []

        for index, table in enumerate(doc.tables):
            data = []

            for row in table.rows:
                data.append([
                    cell.text.strip()
                    for cell in row.cells
                ])

            tables.append({
                "table_index": index,
                "rows": len(data),
                "data": data
            })

        print("Paragraphs:", len(paragraphs))
        print("Tables:", len(tables))

        for index, table in enumerate(tables):
            print(
                f"Table {index + 1}:",
                table["rows"],
                "rows"
            )

            for row in table["data"][:5]:
                print(row)

        report.append({
            "file": str(path),
            "type": "WORD",
            "paragraphs": paragraphs,
            "tables": tables
        })

    except Exception as e:
        print("ERROR:", e)

# Save inspection report
output = OUT / "CSAM_Dataset_Inspection.json"

with open(output, "w", encoding="utf-8") as f:
    json.dump(
        report,
        f,
        ensure_ascii=False,
        indent=2
    )

print("\n" + "=" * 65)
print("INSPECTION COMPLETED")
print("Files inspected:", len(report))
print("Output:", output)
print("=" * 65)

