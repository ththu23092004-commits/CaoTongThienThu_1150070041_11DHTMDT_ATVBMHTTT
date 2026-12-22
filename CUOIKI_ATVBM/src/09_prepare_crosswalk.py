
import csv
from pathlib import Path

BASE = Path("data/processed")

FILES = {
    "processes": BASE / "CSMPA_36_processes.csv",
    "mapping": BASE / "CSMPA_standards_mapping.csv",
    "csf": BASE / "cleaned/NIST_CSF_2_inventory.csv",
    "sp80053": BASE / "cleaned/NIST_SP800_53_inventory.csv"
}

def load_csv(path):
    with path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as f:
        return list(csv.DictReader(f))

processes = load_csv(FILES["processes"])
mappings = load_csv(FILES["mapping"])
csf = load_csv(FILES["csf"])
sp80053 = load_csv(FILES["sp80053"])

csf_lookup = {r["id"]: r for r in csf}
sp_lookup = {r["id"]: r for r in sp80053}

mapping_lookup = {
    r["process_code"]: r for r in mappings
}

output = []

for process in processes:
    code = process["code"]
    mapping = mapping_lookup[code]

    csf_codes = [
        x.strip()
        for x in mapping["NIST_CSF"].split(";")
        if x.strip()
    ]

    for csf_code in csf_codes:
        csf_record = csf_lookup.get(csf_code)

        output.append({
            "process_code": code,
            "process_name": process["name"],
            "csf_code": csf_code,
            "csf_title": (
                csf_record["title"] if csf_record else ""
            ),
            "csf_found": bool(csf_record),
            "sp80053_code": "",
            "sp80053_title": "",
            "mapping_status": "NOT_YET_MAPPED"
        })

destination = BASE / "crosswalk_candidates.csv"

with destination.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(
        f,
        fieldnames=list(output[0].keys())
    )
    writer.writeheader()
    writer.writerows(output)

print("CROSSWALK PREPARATION COMPLETED")
print("Process count:", len(processes))
print("CSF references:", len(output))
print("CSF references found:",
      sum(r["csf_found"] for r in output))
print("SP800-53 mappings: 0 (not yet established)")
print("Output:", destination)

