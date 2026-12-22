
import csv
from pathlib import Path
from collections import Counter

MAPPING = Path("data/processed/CSMPA_standards_mapping.csv")
AUDIT = Path("data/processed/CSMPA_CSF_mapping_audit.csv")

with MAPPING.open(encoding="utf-8-sig", newline="") as f:
    processes = list(csv.DictReader(f))

with AUDIT.open(encoding="utf-8-sig", newline="") as f:
    audit = list(csv.DictReader(f))

type_counts = Counter(row["csf_type"] for row in audit)
process_counts = Counter(row["process_code"] for row in audit)

print("=" * 55)
print("CSMPA - NIST CSF MAPPING COVERAGE")
print("=" * 55)

print("\n1. CSF node types:")
for name, count in type_counts.items():
    print(name, ":", count)

mapped = len(process_counts)
unmapped = len(processes) - mapped

print("\n2. Process coverage:")
print("Total processes:", len(processes))
print("Mapped processes:", mapped)
print("Unmapped processes:", unmapped)

if processes:
    print("Coverage: {:.2f}%".format(
        mapped / len(processes) * 100
    ))

print("\n3. Mapping count by process:")

for process in processes:
    code = process["code"] if "code" in process else process["process_code"]
    count = process_counts.get(code, 0)
    print(code, "-", process["process_name"], ":", count)

print("\n4. Processes without CSF mapping:")

for process in processes:
    code = process.get("process_code", process.get("code", ""))
    if process_counts.get(code, 0) == 0:
        print(code, "-", process.get("process_name", process.get("name", "")))

print("\nCOVERAGE ANALYSIS COMPLETED")

