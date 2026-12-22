
import csv
import re
from pathlib import Path
from openpyxl import load_workbook

SOURCE = Path(
    "data/raw/NIST_CSF2_Informative_References.xlsx"
)

OUTPUT = Path(
    "data/processed/NIST_CSF2_SP80053_crosswalk.csv"
)

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

workbook = load_workbook(
    SOURCE,
    read_only=True,
    data_only=True
)

sheet = workbook["CSF 2.0"]

results = []

for row in sheet.iter_rows(min_row=3, values_only=True):
    function, category, subcategory, examples, references = row

    if not subcategory:
        continue

    subcategory_text = str(subcategory).strip()

    # Extract CSF Subcategory ID
    csf_match = re.match(
        r"([A-Z]{2}\.[A-Z]{2}-\d+)",
        subcategory_text
    )

    if not csf_match:
        continue

    csf_code = csf_match.group(1)

    # Extract only SP 800-53 Rev 5.2.0 references
    reference_lines = str(references or "").splitlines()

    for line in reference_lines:
        line = line.strip()

        prefix = "SP 800-53 Rev 5.2.0:"

        if not line.startswith(prefix):
            continue

        control_code = line[len(prefix):].strip()

        if not control_code:
            continue

        results.append({
            "csf_subcategory": csf_code,
            "csf_description": subcategory_text,
            "sp80053_control": control_code,
            "reference_source": "NIST CSF 2.0 Reference Tool export"
        })

workbook.close()

# Export without removing repeated references
with OUTPUT.open(
    "w",
    encoding="utf-8-sig",
    newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "csf_subcategory",
            "csf_description",
            "sp80053_control",
            "reference_source"
        ]
    )

    writer.writeheader()
    writer.writerows(results)

unique_csf = len(set(
    row["csf_subcategory"] for row in results
))

unique_controls = len(set(
    row["sp80053_control"] for row in results
))

print("=" * 55)
print("NIST CSF TO SP 800-53 CROSSWALK")
print("=" * 55)
print("Total mapping records:", len(results))
print("Unique CSF subcategories:", unique_csf)
print("Unique SP 800-53 controls:", unique_controls)
print("Output:", OUTPUT)
print("EXTRACTION COMPLETED")

