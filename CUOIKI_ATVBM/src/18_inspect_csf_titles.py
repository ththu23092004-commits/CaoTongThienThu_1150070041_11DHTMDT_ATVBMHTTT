
import json
from pathlib import Path

FILE = Path(
    "data/raw/oscal-content/nist.gov/CSF/v2.0/json/"
    "NIST_CSF_v2.0_catalog.json"
)

TARGETS = {"DE.AE-01", "PR.AA-01", "ID.RA-01"}

with FILE.open("r", encoding="utf-8") as f:
    data = json.load(f)


def search(obj):
    if isinstance(obj, dict):
        if obj.get("id") in TARGETS:
            print("\nFOUND:", obj["id"])
            print(json.dumps(
                obj,
                ensure_ascii=False,
                indent=2
            ))

        for value in obj.values():
            search(value)

    elif isinstance(obj, list):
        for item in obj:
            search(item)


print("INSPECTING ORIGINAL NIST CSF CATALOG")
search(data)
print("\nINSPECTION COMPLETED")

