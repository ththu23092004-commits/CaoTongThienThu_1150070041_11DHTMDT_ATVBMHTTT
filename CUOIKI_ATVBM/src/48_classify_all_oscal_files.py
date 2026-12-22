
import json
import xml.etree.ElementTree as ET
import hashlib
from pathlib import Path
import pandas as pd

BASE = Path("data/raw/oscal-content")
OUTPUT = Path("data/processed")
OUTPUT.mkdir(parents=True, exist_ok=True)

MODEL_TYPES = {
    "catalog": "Catalog",
    "profile": "Profile",
    "component-definition": "Component Definition",
    "system-security-plan": "System Security Plan",
    "assessment-plan": "Assessment Plan",
    "assessment-results": "Assessment Results",
    "plan-of-action-and-milestones": "POA&M"
}

def classify_json(data):
    if not isinstance(data, dict):
        return "UNKNOWN"

    for key in data:
        if key in MODEL_TYPES:
            return MODEL_TYPES[key]

    return "UNKNOWN"

def classify_xml(path):
    try:
        root = ET.parse(path).getroot()
        tag = root.tag.split("}")[-1]

        if tag in MODEL_TYPES:
            return MODEL_TYPES[tag]

        return "UNKNOWN"
    except Exception:
        return "READ_ERROR"

def classify_yaml(content):
    for key, model in MODEL_TYPES.items():
        if key + ":" in content:
            return model
    return "UNKNOWN"

def get_hash(path):
    h = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)

    return h.hexdigest()

print("=" * 65)
print("OSCAL COMPLETE REPOSITORY CLASSIFICATION")
print("=" * 65)

records = []

for path in BASE.rglob("*"):
    if not path.is_file():
        continue

    if path.suffix.lower() not in [".json", ".xml", ".yaml", ".yml"]:
        continue

    try:
        ext = path.suffix.lower()
        content = path.read_text(encoding="utf-8-sig")

        if ext == ".json":
            model = classify_json(json.loads(content))

        elif ext == ".xml":
            model = classify_xml(path)

        else:
            model = classify_yaml(content)

        records.append({
            "file_name": path.name,
            "relative_path": str(path.relative_to(BASE)),
            "extension": ext,
            "model_type": model,
            "file_size": path.stat().st_size,
            "sha256": get_hash(path),
            "status": "READ_OK"
        })

    except Exception as e:
        records.append({
            "file_name": path.name,
            "relative_path": str(path.relative_to(BASE)),
            "extension": path.suffix.lower(),
            "model_type": "UNKNOWN",
            "file_size": path.stat().st_size,
            "sha256": "",
            "status": str(e)
        })

df = pd.DataFrame(records)

df.to_csv(
    OUTPUT / "CSMPA_OSCAL_complete_inventory.csv",
    index=False,
    encoding="utf-8-sig"
)

print("\nTOTAL FILES:", len(df))

print("\nMODEL CLASSIFICATION:")
print(
    df.groupby("model_type")
    .size()
    .sort_values(ascending=False)
    .to_string()
)

print("\nFORMAT DISTRIBUTION:")
print(df.groupby("extension").size().to_string())

print("\nUNIQUE FILE CONTENTS:", df["sha256"].nunique())

print("\nASSESSMENT RESULTS FILES:")
assessment = df[
    df["model_type"] == "Assessment Results"
]

if len(assessment):
    print(
        assessment[
            ["file_name", "extension", "relative_path"]
        ].to_string(index=False)
    )
else:
    print("No Assessment Results identified.")

print("\nOUTPUT:")
print(OUTPUT / "CSMPA_OSCAL_complete_inventory.csv")

print("\nCLASSIFICATION COMPLETED")

