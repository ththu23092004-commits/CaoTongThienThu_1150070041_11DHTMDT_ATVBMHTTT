
import json
import re
import pandas as pd
from pathlib import Path
from collections import Counter

BASE = Path("data/raw/oscal-content/examples/ar/json")
OUTPUT = Path("data/processed")

OUTPUT.mkdir(parents=True, exist_ok=True)

def count_key(obj, key):
    count = 0

    if isinstance(obj, dict):
        for k, value in obj.items():
            if k == key:
                if isinstance(value, list):
                    count += len(value)
                else:
                    count += 1
            count += count_key(value, key)

    elif isinstance(obj, list):
        for item in obj:
            count += count_key(item, key)

    return count

def extract_control_ids(obj):
    ids = set()

    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in ("control-id", "control_id"):
                if isinstance(value, str):
                    ids.add(value)

            ids.update(extract_control_ids(value))

    elif isinstance(obj, list):
        for item in obj:
            ids.update(extract_control_ids(item))

    return ids

def extract_root(data):
    if "assessment-results" in data:
        return data["assessment-results"]
    return data

print("=" * 65)
print("OSCAL ASSESSMENT DATA INSPECTION")
print("=" * 65)

if not BASE.exists():
    raise FileNotFoundError(f"Directory not found: {BASE}")

files = sorted(BASE.glob("*.json"))

if not files:
    raise SystemExit("No JSON assessment files found.")

summary = []
control_records = []

for file in files:
    try:
        with open(file, "r", encoding="utf-8-sig") as f:
            data = json.load(f)

        root = extract_root(data)

        counts = {
            "results": count_key(root, "results"),
            "observations": count_key(root, "observations"),
            "risks": count_key(root, "risks"),
            "findings": count_key(root, "findings"),
            "reviewed_controls": count_key(root, "reviewed-controls"),
            "assessment_assets": count_key(root, "assessment-assets")
        }

        control_ids = extract_control_ids(root)

        for control_id in sorted(control_ids):
            control_records.append({
                "source_file": file.name,
                "control_id": control_id
            })

        summary.append({
            "source_file": file.name,
            "root_keys": ", ".join(root.keys())
                if isinstance(root, dict) else "",
            **counts,
            "unique_control_ids": len(control_ids),
            "inspection_status": "READ_OK"
        })

        print(f"\nFILE: {file.name}")
        print("Results:", counts["results"])
        print("Observations:", counts["observations"])
        print("Risks:", counts["risks"])
        print("Findings:", counts["findings"])
        print("Reviewed controls:", counts["reviewed_controls"])
        print("Unique control IDs:", len(control_ids))

    except Exception as e:
        summary.append({
            "source_file": file.name,
            "inspection_status": f"ERROR: {e}"
        })
        print("\nERROR:", file.name, e)

summary_df = pd.DataFrame(summary)
summary_df.to_csv(
    OUTPUT / "CSMPA_OSCAL_assessment_inspection.csv",
    index=False,
    encoding="utf-8-sig"
)

controls_df = pd.DataFrame(
    control_records,
    columns=["source_file", "control_id"]
)

controls_df.to_csv(
    OUTPUT / "CSMPA_OSCAL_control_references.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\n" + "=" * 65)
print("INSPECTION COMPLETED")
print("=" * 65)

print("Files inspected:", len(files))
print("Successfully read:", 
      (summary_df["inspection_status"] == "READ_OK").sum())
print("Unique file-control records:", len(controls_df))

print("\nOUTPUT:")
print("data/processed/CSMPA_OSCAL_assessment_inspection.csv")
print("data/processed/CSMPA_OSCAL_control_references.csv")

