
import csv
from pathlib import Path
from collections import Counter

OUTPUT = Path(
    "data/processed/Appendix_A_Delphi_Round3.csv"
)

# Original values transcribed from Appendix A, Table A1
data = [
    ["SP.1", "Executive Governance", 4.8, 5, 5, 0.42, 0],
    ["SP.2", "Cybersecurity Planning", 4.4, 4.5, 5, 0.70, 1],
    ["SP.3", "CSMS Review", 4.1, 4, 4, 0.32, 0],
    ["SP.4", "ESA Maintenance", 3.9, 4, 4, 0.74, 0.75],
    ["SP.5", "Information Sharing", 3.8, 4, 4, 0.79, 1],
    ["SP.6", "Cybersecurity Reporting", 4.7, 5, 5, 0.48, 0.75],

    ["TP.1", "Security Policy Management", 3.7, 4, 4, 0.48, 0.75],
    ["TP.2", "Security Resources Management", 4.4, 4, 4, 0.52, 1],
    ["TP.3", "Security Process Management", 4.3, 4, 4, 0.67, 1],
    ["TP.4", "Cyber Risk Management", 4.7, 5, 5, 0.48, 0.75],
    ["TP.5", "Supply Chain Management", 4.6, 5, 5, 0.52, 1],
    ["TP.6", "Technology Assets Security Records", 4.2, 4, 4, 0.42, 0],
    ["TP.7", "Acquisition Management of Security Products/Services", 3.9, 4, 4, 0.57, 0],
    ["TP.8", "Security Design and Delivery", 4.3, 4, 4, 0.67, 1],
    ["TP.9", "Cybersecurity Audits", 4.7, 5, 5, 0.48, 0.75],
    ["TP.10", "Identity and Access Management", 4.5, 4.5, 5, 0.53, 1],
    ["TP.11", "Awareness and Competence Training", 4.1, 4, 4, 0.74, 0.75],

    ["OP.1", "Security Monitoring", 5, 5, 5, 0.00, 0],
    ["OP.2", "Incident Response", 4.9, 5, 5, 0.32, 0],
    ["OP.3", "Malware Protection", 4.7, 5, 5, 0.48, 0.75],
    ["OP.4", "Identity Administration", 4.8, 5, 5, 0.42, 0],
    ["OP.5", "Access Administration", 4.5, 4.5, 5, 0.53, 1],
    ["OP.6", "Privilege Administration", 4.8, 5, 5, 0.42, 0],
    ["OP.7", "Network Zoning", 4.3, 4, 4, 0.67, 1],
    ["OP.8", "Security Systems Operation", 4.7, 5, 5, 0.48, 0.75],
    ["OP.9", "Vulnerability Management", 4.6, 5, 5, 0.52, 1],
    ["OP.10", "Media Sanitisation", 3.9, 4, 4, 0.74, 0.75],
    ["OP.11", "System Hardening", 4.6, 5, 5, 0.52, 1],
    ["OP.12", "Data Forensics", 4.1, 4, 4, 0.74, 0.75],
    ["OP.13", "Maintain Threat Intelligence", 4.3, 4, 4, 0.48, 0.75],
    ["OP.14", "Personnel Administration", 3.7, 4, 4, 0.67, 1],
    ["OP.15", "Certificate Administration", 4.5, 5, 5, 0.71, 1],
    ["OP.16", "Third Party Remote Access", 4.8, 5, 5, 0.42, 0],
    ["OP.17", "Backup and Recovery", 4.7, 5, 5, 0.48, 0.75],
    ["OP.18", "Change Control", 4.8, 5, 5, 0.63, 0],
    ["OP.19", "Data Protection", 4.6, 5, 5, 0.52, 1],
]

columns = [
    "process_code",
    "process_name",
    "mean",
    "median",
    "mode",
    "standard_deviation",
    "iqr"
]

# Validate data before export
assert len(data) == 36, "Expected exactly 36 processes"

codes = [row[0] for row in data]
assert len(codes) == len(set(codes)), "Duplicate process codes"

groups = Counter(code.split(".")[0] for code in codes)

assert groups["SP"] == 6
assert groups["TP"] == 11
assert groups["OP"] == 19

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

with OUTPUT.open(
    "w",
    encoding="utf-8-sig",
    newline=""
) as f:
    writer = csv.writer(f)
    writer.writerow(columns)
    writer.writerows(data)

print("=" * 55)
print("APPENDIX A - DELPHI ROUND 3")
print("=" * 55)

print("Total processes:", len(data))
print("Strategic:", groups["SP"])
print("Tactical:", groups["TP"])
print("Operational:", groups["OP"])

print("\nStatistical columns:")
for column in columns[2:]:
    print("-", column)

print("\nDuplicate codes:", len(codes) - len(set(codes)))
print("Output:", OUTPUT)
print("\nEXPORT COMPLETED")

