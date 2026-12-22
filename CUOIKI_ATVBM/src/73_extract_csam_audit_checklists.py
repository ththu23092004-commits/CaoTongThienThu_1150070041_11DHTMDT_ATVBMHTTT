
from pathlib import Path
from docx import Document
import pandas as pd
import json

BASE = Path("data/raw/csam")
OUT = Path("results/tables")
OUT.mkdir(parents=True, exist_ok=True)

records = []
summary = []

files = sorted(
    BASE.rglob("Cybersecurity Audit Checklist*.docx")
)

print("=" * 70)
print("CSAM AUDIT CHECKLIST EXTRACTION")
print("=" * 70)

if not files:
    raise FileNotFoundError(
        "No CSAM audit checklist files found."
    )

for path in files:
    print("\n" + "=" * 60)
    print("FILE:", path.name)

    doc = Document(path)

    for table_index, table in enumerate(doc.tables, start=1):
        print("\nTABLE:", table_index)

        for row_index, row in enumerate(table.rows):
            cells = [
                cell.text.strip().replace("\n", " ")
                for cell in row.cells
            ]

            if not any(cells):
                continue

            records.append({
                "source_file": path.name,
                "source_path": str(path),
                "table_index": table_index,
                "row_index": row_index,
                "cell_count": len(cells),
                "cells_json": json.dumps(
                    cells,
                    ensure_ascii=False
                )
            })

            nonempty = sum(
                1 for value in cells
                if value.strip()
            )

            summary.append({
                "source_file": path.name,
                "table_index": table_index,
                "row_index": row_index,
                "cell_count": len(cells),
                "nonempty_cells": nonempty,
                "empty_cells": len(cells) - nonempty
            })

    print("Paragraphs:", len([
        p for p in doc.paragraphs if p.text.strip()
    ]))
    print("Tables:", len(doc.tables))

df = pd.DataFrame(records)
audit = pd.DataFrame(summary)

raw_output = OUT / "Table_53_CSAM_Checklist_Raw_Extraction.csv"
audit_output = OUT / "Table_54_CSAM_Checklist_Row_Audit.csv"

df.to_csv(
    raw_output,
    index=False,
    encoding="utf-8-sig"
)

audit.to_csv(
    audit_output,
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 70)
print("CHECKLIST EXTRACTION SUMMARY")
print("=" * 70)

print("Checklist files:", len(files))
print("Extracted table rows:", len(df))

print("\nROWS PER CHECKLIST:")
print(
    df.groupby("source_file")
      .size()
      .to_string()
)

print("\nNONEMPTY CELL DISTRIBUTION:")
print(
    audit.groupby("source_file")[
        ["nonempty_cells", "empty_cells"]
    ].sum().to_string()
)

print("\nOUTPUT FILES:")
print(raw_output)
print(audit_output)

print("\nNo assessment values were fabricated.")
print("CHECKLIST EXTRACTION COMPLETED")

