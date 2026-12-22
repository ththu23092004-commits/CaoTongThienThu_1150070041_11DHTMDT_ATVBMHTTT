
from pathlib import Path
from docx import Document
import pandas as pd
import re

BASE = Path("data/raw/csam")
OUT = Path("results/tables")
OUT.mkdir(parents=True, exist_ok=True)

FILES = [
    "Table B3.docx",
    "CSAM_Multiple Cybersecurity domain score.docx",
    "CSAM_Random Cybersecurity domain score.docx",
    "CSAM_Single Cybersecurity domain score.docx",
]

records = []
pattern = re.compile(r"^\s*(\d+(?:\.\d+)?)%\s*$")

def get_percentage(cells):
    for cell in reversed(cells):
        match = pattern.match(cell)
        if match:
            return float(match.group(1))
    return None

def scenario_name(filename):
    if filename == "Table B3.docx":
        return "Table B3 - Multiple Ratings"
    if "Multiple" in filename:
        return "Multiple Cybersecurity Domain"
    if "Random" in filename:
        return "Random Cybersecurity Domain"
    if "Single" in filename:
        return "Single Cybersecurity Domain"
    return filename

for filename in FILES:
    paths = list(BASE.rglob(filename))

    for path in paths:
        doc = Document(path)
        scenario = scenario_name(filename)

        for table_index, table in enumerate(doc.tables):
            current_domain = None

            for row in table.rows:
                cells = [
                    cell.text.strip().replace("\n", " ")
                    for cell in row.cells
                ]

                cells = [c for c in cells]

                if not any(cells):
                    continue

                # Table B3: domain rating distribution
                if cells[0].lower() == "domain":
                    current_domain = next(
                        (
                            c for c in cells[1:]
                            if re.match(r"^\d+[-.]", c)
                        ),
                        None
                    )

                    if current_domain:
                        current_domain = re.sub(
                            r"^\d+[-.]", "", current_domain
                        ).strip()

                    continue

                if filename == "Table B3.docx":
                    rating = next(
                        (
                            c for c in cells[1:]
                            if c.lower() in {
                                "immature",
                                "developing",
                                "mature",
                                "advanced"
                            }
                        ),
                        None
                    )

                    score = get_percentage(cells)

                    if current_domain and rating:
                        records.append({
                            "source_file": filename,
                            "scenario": scenario,
                            "domain": current_domain,
                            "rating_level": rating,
                            "score_percent": score,
                            "record_type": "DOMAIN_RATING_DISTRIBUTION",
                            "source_path": str(path)
                        })

                else:
                    score = get_percentage(cells)

                    if score is None:
                        continue

                    if cells[0].lower().startswith("final"):
                        records.append({
                            "source_file": filename,
                            "scenario": scenario,
                            "domain": "OVERALL",
                            "rating_level": None,
                            "score_percent": score,
                            "record_type": "PUBLISHED_OVERALL_SCORE",
                            "source_path": str(path)
                        })

                    elif len(cells) > 1 and cells[0].isdigit():
                        records.append({
                            "source_file": filename,
                            "scenario": scenario,
                            "domain": cells[1],
                            "rating_level": None,
                            "score_percent": score,
                            "record_type": "PUBLISHED_DOMAIN_SCORE",
                            "source_path": str(path)
                        })

df = pd.DataFrame(records)

output = OUT / "Table_52_CSAM_Normalized_Scores.csv"
df.to_csv(output, index=False, encoding="utf-8-sig")

print("=" * 65)
print("CSAM SCORE NORMALIZATION")
print("=" * 65)

if not df.empty:
    print("\nRECORD TYPES")
    print(df.groupby("record_type").size().to_string())

    print("\nSCENARIO COVERAGE")
    print(df.groupby("scenario").size().to_string())

    print("\nEXTRACTED SCORES")
    print(df.to_string(index=False))

print("\nOUTPUT:", output)
print("TOTAL RECORDS:", len(df))
print("NORMALIZATION COMPLETED")

