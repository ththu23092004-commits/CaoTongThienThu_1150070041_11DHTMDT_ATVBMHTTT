
from pathlib import Path
from docx import Document
import pandas as pd

BASE = Path("data/raw/csam")
OUT = Path("results/tables")
OUT.mkdir(parents=True, exist_ok=True)

TARGETS = [
    "Table B3.docx",
    "CSAM_Multiple Cybersecurity domain score.docx",
    "CSAM_Random Cybersecurity domain score.docx",
    "CSAM_Single Cybersecurity domain score.docx",
]

records = []

print("=" * 65)
print("CSAM PUBLISHED SCORE EXTRACTION")
print("=" * 65)

for filename in TARGETS:
    files = list(BASE.rglob(filename))

    if not files:
        print("NOT FOUND:", filename)
        continue

    for path in files:
        print("\nFILE:", path)

        doc = Document(path)

        for table_index, table in enumerate(doc.tables):
            print("\nTABLE:", table_index + 1)

            for row_index, row in enumerate(table.rows):
                values = [
                    cell.text.strip().replace("\n", " ")
                    for cell in row.cells
                ]

                print(row_index, values)

                records.append({
                    "source_file": filename,
                    "source_path": str(path),
                    "table_index": table_index + 1,
                    "row_index": row_index,
                    "cells": " | ".join(values)
                })

df = pd.DataFrame(records)

output = OUT / "Table_51_CSAM_Published_Score_Extraction.csv"
df.to_csv(output, index=False, encoding="utf-8-sig")

print("\n" + "=" * 65)
print("EXTRACTION COMPLETED")
print("Total extracted rows:", len(df))
print("Output:", output)
print("=" * 65)

