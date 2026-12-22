
import csv
from pathlib import Path

OUTPUT = Path("data/processed/CSMPA_standards_mapping.csv")
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

# Values transcribed from Appendix C, Table C1.
# Empty values mean no mapping was listed in the source table.

rows = [
    ["SP.1", "Executive Governance", "Strategic", "", "", "GV.OV; GV.RR", ""],
    ["SP.2", "Cybersecurity Planning", "Strategic", "SSP-2; SSP-6", "", "", ""],
    ["SP.3", "Cybersecurity Management System Review", "Strategic", "GP-3", "11", "", "APO13.01/3"],
    ["SP.4", "ESA Maintenance", "Strategic", "TSP-3; TSP-6", "2", "PR.IR", ""],
    ["SP.5", "Information Sharing", "Strategic", "", "8.3", "RS.CO", ""],
    ["SP.6", "Cybersecurity Reporting", "Strategic", "SSP-1", "", "", ""],

    ["TP.1", "Security Policy Management", "Tactical", "", "1", "GV.PO", ""],
    ["TP.2", "Security Resources Management", "Tactical", "SSP-4; TSP-2", "", "GV.RR", ""],
    ["TP.3", "Security Process Management", "Tactical", "TSP-4", "12", "ID.IM", ""],
    ["TP.4", "Cyber Risk Management", "Tactical", "", "3; 4", "ID.RA; GV.RM", "APO13.02"],
    ["TP.5", "Supply Chain Management", "Tactical", "", "6", "GV.SC", ""],
    ["TP.6", "Technology Assets Security Records", "Tactical", "OSP-3", "", "", ""],
    ["TP.7", "Acquisition Management of Security Products/Services", "Tactical", "OSP-2", "", "", ""],
    ["TP.8", "Security Design and Delivery", "Tactical", "OSP-8", "5", "PR.PS", ""],
    ["TP.9", "Cybersecurity Audits", "Tactical", "GP-2; OSP-19; OSP-21", "10", "", ""],
    ["TP.10", "Identity and Access Management", "Tactical", "", "", "PR.AA", ""],
    ["TP.11", "Awareness and Competence Training", "Tactical", "TSP-9; TSP-11", "7", "PR.AT", ""],

    ["OP.1", "Security Monitoring", "Operational", "TSP-14; OSP-22; OSP-23; OSP-28", "8", "DE.AE; DE.CM", "DSS05.07"],
    ["OP.2", "Incident Response", "Operational", "OSP-24", "", "RS.MA; RS.CO; RS.MI; RS.AN; RC.RP; RC.CO", ""],
    ["OP.3", "Malware Protection", "Operational", "OSP-17", "", "", "DSS05.01"],
    ["OP.4", "Identity Administration", "Operational", "OSP-12", "", "PR.AA", "DSS05.04"],
    ["OP.5", "Access Administration", "Operational", "OSP-11", "", "PR.AA", "DSS05.04"],
    ["OP.6", "Privilege Administration", "Operational", "", "", "PR.AA", "DSS05.04"],
    ["OP.7", "Network Zoning", "Operational", "OSP-16", "", "", "DSS05.02"],
    ["OP.8", "Security Systems Operation", "Operational", "", "", "PR.PS", "DSS05.03"],
    ["OP.9", "Vulnerability Management", "Operational", "", "", "ID.RA", ""],
    ["OP.10", "Media Sanitisation", "Operational", "OSP-6", "", "", ""],
    ["OP.11", "System Hardening", "Operational", "OSP-7", "", "", ""],
    ["OP.12", "Data Forensics", "Operational", "OSP-25", "", "RS.AN", ""],
    ["OP.13", "Threat Intelligence Maintenance", "Operational", "", "", "ID.RA", ""],
    ["OP.14", "Personnel Administration", "Operational", "TSP-7; TSP-8; TSP-10", "", "", ""],
    ["OP.15", "Certificate Administration", "Operational", "", "", "", "DSS05.03"],
    ["OP.16", "Third Party Remote Access", "Operational", "", "", "PR.AA", ""],
    ["OP.17", "Backup and Recovery", "Operational", "OSP-10", "", "PR.DS; RC.RP", "DSS04.07"],
    ["OP.18", "Change Control", "Operational", "OSP-4; OSP-9", "9", "ID.RA", ""],
    ["OP.19", "Data Protection", "Operational", "", "", "PR.DS", ""],
]

columns = [
    "process_code",
    "process_name",
    "process_group",
    "ISM3",
    "ISO_27022",
    "NIST_CSF",
    "COBIT"
]

assert len(rows) == 36
assert len({row[0] for row in rows}) == 36

with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(columns)
    writer.writerows(rows)

print("STANDARDS MAPPING EXPORTED")
print("Total processes:", len(rows))
print("Strategic:", sum(r[2] == "Strategic" for r in rows))
print("Tactical:", sum(r[2] == "Tactical" for r in rows))
print("Operational:", sum(r[2] == "Operational" for r in rows))
print("Output:", OUTPUT)

