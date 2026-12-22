
import csv
from pathlib import Path
from collections import Counter

BASE = Path("data/processed")

FILES = {
    "ACTIVE": BASE / "CSMPA_mapping_active.csv",
    "LIFECYCLE": BASE / "CSMPA_lifecycle_aware_mapping.csv"
}


def read_csv(path):
    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))


for name, path in FILES.items():

    if not path.exists():
        raise FileNotFoundError(path)

    rows = read_csv(path)

    processes = set()
    subcategories = set()
    controls = set()
    decisions = Counter()
    origins = Counter()

    for row in rows:

        if name == "ACTIVE":
            processes.add(row["process_code"])
            subcategories.add(row["subcategory_code"])

            decisions[row["review_decision"] or "EMPTY"] += 1

            control_values = row["sp80053_controls"].split(";")

            for control in control_values:
                control = control.strip()
                if control:
                    controls.add(control)

        else:
            processes.add(row["process_code"])

            if row["effective_subcategory"]:
                subcategories.add(row["effective_subcategory"])

            origins[row["mapping_origin"]] += 1
            decisions[row["review_status"] or "EMPTY"] += 1

            control_values = row["sp80053_controls"].split(";")

            for control in control_values:
                control = control.strip()
                if control:
                    controls.add(control)

    print("\n" + "=" * 60)
    print(name, "MAPPING AUDIT")
    print("=" * 60)

    print("Total records:", len(rows))
    print("Unique processes:", len(processes))
    print("Unique CSF subcategories:", len(subcategories))
    print("Unique SP800-53 controls:", len(controls))

    print("\nReview decisions:")
    for key, value in decisions.items():
        print(key, ":", value)

    if name == "LIFECYCLE":
        print("\nMapping origins:")
        for key, value in origins.items():
            print(key, ":", value)

    print("\nAUDIT COMPLETED")

