
import csv
from pathlib import Path

BASE = Path("data/processed")

INPUT = BASE / "CSMPA_missing_mapping_candidates.csv"
OUTPUT = BASE / "CSMPA_semantic_review_summary.csv"

decisions = {
    "SP.2": {
        "preferred": "GV.OV-01; GV.OV-02",
        "decision": "NEEDS_REVIEW",
        "reason": "Strategic planning alignment; candidates do not fully cover annual planning and budgeting."
    },
    "SP.3": {
        "preferred": "GV.OV-03",
        "decision": "NEEDS_REVIEW",
        "reason": "Related to cybersecurity performance evaluation, but scope is narrower than CSMS review."
    },
    "SP.6": {
        "preferred": "GV.OV-03",
        "decision": "NEEDS_REVIEW",
        "reason": "Related to performance evaluation but does not explicitly cover executive reporting."
    },
    "TP.6": {
        "preferred": "",
        "decision": "REJECT",
        "reason": "Candidates do not directly represent asset ownership and security inventory maintenance."
    },
    "TP.7": {
        "preferred": "ID.RA-09; ID.RA-10; GV.SC-07",
        "decision": "NEEDS_REVIEW",
        "reason": "Related to acquisition and supplier assessment but incomplete for security product acquisition management."
    },
    "TP.9": {
        "preferred": "ID.IM-02",
        "decision": "NEEDS_REVIEW",
        "reason": "Related to security tests but does not fully cover audit and control effectiveness."
    },
    "OP.3": {
        "preferred": "",
        "decision": "REJECT",
        "reason": "Candidates do not directly represent malware prevention and protection."
    },
    "OP.7": {
        "preferred": "ID.AM-03; DE.CM-01",
        "decision": "NEEDS_REVIEW",
        "reason": "Related to network flows and monitoring but incomplete for network zoning and firewall validation."
    },
    "OP.10": {
        "preferred": "",
        "decision": "REJECT",
        "reason": "Candidates do not directly represent secure media sanitization."
    },
    "OP.11": {
        "preferred": "PR.PS-01",
        "decision": "NEEDS_REVIEW",
        "reason": "Configuration management is relevant but does not fully establish system hardening."
    },
    "OP.14": {
        "preferred": "",
        "decision": "REJECT",
        "reason": "Candidates do not represent personnel background checks and personnel administration."
    },
    "OP.15": {
        "preferred": "PR.PS-02; PR.PS-03",
        "decision": "NEEDS_REVIEW",
        "reason": "Related to software and hardware lifecycle but not certificate lifecycle administration."
    }
}

with INPUT.open(
    encoding="utf-8-sig", newline=""
) as f:
    candidates = list(csv.DictReader(f))

results = []

for code, item in decisions.items():

    selected = [
        row for row in candidates
        if row["process_code"] == code
    ]

    if not selected:
        continue

    results.append({
        "process_code": code,
        "process_name": selected[0]["process_name"],
        "candidate_count": len(selected),
        "preferred_candidates": item["preferred"],
        "decision": item["decision"],
        "reason": item["reason"],
        "review_basis": "Preliminary manual semantic assessment",
        "expert_validation": "NOT_PERFORMED"
    })

fields = list(results[0].keys())

with OUTPUT.open(
    "w", encoding="utf-8-sig", newline=""
) as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(results)

print("=" * 60)
print("SEMANTIC REVIEW SUMMARY")
print("=" * 60)

print("Processes reviewed:", len(results))
print("Total candidates:", len(candidates))

for status in ["NEEDS_REVIEW", "REJECT"]:
    count = sum(
        row["decision"] == status
        for row in results
    )
    print(status, ":", count)

print("\nEXPERT VALIDATION: NOT PERFORMED")
print("Output:", OUTPUT)
print("SUMMARY COMPLETED")

