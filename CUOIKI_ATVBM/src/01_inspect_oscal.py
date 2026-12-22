
import json
from pathlib import Path

FILES = {
    "NIST SP 800-53": Path(
        "data/raw/oscal-content/nist.gov/SP800-53/rev5/json/"
        "NIST_SP-800-53_rev5_catalog.json"
    ),
    "NIST CSF 2.0": Path(
        "data/raw/oscal-content/nist.gov/CSF/v2.0/json/"
        "NIST_CSF_v2.0_catalog.json"
    )
}


def inspect_catalog(catalog):
    group_count = 0
    control_count = 0
    groups = []
    control_samples = []

    def walk_groups(items):
        nonlocal group_count, control_count

        for group in items:
            group_count += 1
            groups.append({
                "id": group.get("id"),
                "title": group.get("title")
            })

            walk_controls(group.get("controls", []))
            walk_groups(group.get("groups", []))

    def walk_controls(items):
        nonlocal control_count

        for control in items:
            control_count += 1

            if len(control_samples) < 15:
                control_samples.append({
                    "id": control.get("id"),
                    "title": control.get("title")
                })

            walk_controls(control.get("controls", []))

    walk_groups(catalog.get("groups", []))
    walk_controls(catalog.get("controls", []))

    return group_count, control_count, groups, control_samples


for name, path in FILES.items():
    print("\n" + "=" * 60)
    print(name)
    print("=" * 60)

    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    catalog = data["catalog"]
    metadata = catalog.get("metadata", {})

    group_count, control_count, groups, samples = (
        inspect_catalog(catalog)
    )

    print("Version:", metadata.get("version"))
    print("Total groups:", group_count)
    print("Total controls:", control_count)

    print("\nGroups:")
    for group in groups:
        print(group["id"], "-", group["title"])

    print("\nControl samples:")
    for control in samples:
        print(control["id"], "-", control["title"])
