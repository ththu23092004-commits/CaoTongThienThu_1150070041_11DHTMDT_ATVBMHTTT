
import json
import csv
import re
from pathlib import Path

OUTPUT = Path("data/processed")
OUTPUT.mkdir(parents=True, exist_ok=True)

FILES = {
    "NIST_SP800_53": Path(
        "data/raw/oscal-content/nist.gov/SP800-53/rev5/json/"
        "NIST_SP-800-53_rev5_catalog.json"
    ),
    "NIST_CSF_2": Path(
        "data/raw/oscal-content/nist.gov/CSF/v2.0/json/"
        "NIST_CSF_v2.0_catalog.json"
    )
}


def extract_inventory(catalog, standard):
    records = []

    def walk_groups(groups, parent=None):
        for group in groups:
            group_id = group.get("id", "")

            records.append({
                "standard": standard,
                "id": group_id,
                "title": group.get("title", ""),
                "type": "group",
                "parent": parent or ""
            })

            walk_groups(group.get("groups", []), group_id)
            walk_controls(group.get("controls", []), group_id)

    def walk_controls(controls, parent=None):
        for control in controls:
            control_id = control.get("id", "")
            title = control.get("title", "")

            if standard == "NIST_SP800_53":
                item_type = (
                    "enhancement"
                    if re.search(r"\.\d+$", control_id)
                    else "base_control"
                )
            else:
                item_type = (
                    "subcategory"
                    if re.search(r"-\d+$", control_id)
                    else "category"
                )

            records.append({
                "standard": standard,
                "id": control_id,
                "title": title,
                "type": item_type,
                "parent": parent or ""
            })

            walk_controls(control.get("controls", []), control_id)

    walk_groups(catalog.get("groups", []))
    walk_controls(catalog.get("controls", []))

    return records


for name, path in FILES.items():
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    catalog = data["catalog"]
    records = extract_inventory(catalog, name)

    output_file = OUTPUT / f"{name}_inventory.csv"

    with output_file.open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "standard", "id", "title", "type", "parent"
            ]
        )
        writer.writeheader()
        writer.writerows(records)

    print("\nDataset:", name)
    print("Total records:", len(records))
    print("Output:", output_file)

    for item_type in sorted(set(r["type"] for r in records)):
        count = sum(
            1 for r in records if r["type"] == item_type
        )
        print(item_type, ":", count)

print("\nEXPORT COMPLETED")

