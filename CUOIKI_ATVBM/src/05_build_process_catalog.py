
import csv
from pathlib import Path

OUTPUT = Path("data/processed/CSMPA_36_processes.csv")
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

processes = [
    # STRATEGIC: 6 processes
    {
        "code": "SP.1",
        "name": "Executive Governance",
        "group": "Strategic",
        "description": "The roles, responsibilities and authorities for cybersecurity are defined and approved and governance is exercised over the cybersecurity program."
    },
    {
        "code": "SP.2",
        "name": "Cybersecurity Planning",
        "group": "Strategic",
        "description": "The cybersecurity strategy and framework are regularly updated and drive the development of annual security plans and associated budgets."
    },
    {
        "code": "SP.3",
        "name": "Cybersecurity Management System (CSMS) Review",
        "group": "Strategic",
        "description": "The performance of the CSMS is measured, reviewed, and maintained regularly."
    },
    {
        "code": "SP.4",
        "name": "Enterprise Security Architecture (ESA) Maintenance",
        "group": "Strategic",
        "description": "The ESA is validated against business requirements, and security enhancements are identified and captured in an uplift program. The Security Reference Architecture is updated regularly."
    },
    {
        "code": "SP.5",
        "name": "Information Sharing",
        "group": "Strategic",
        "description": "The strategic sharing of security information (e.g., incidents) externally with industry and government groups is conducted in line with agreed-upon policies and procedures."
    },
    {
        "code": "SP.6",
        "name": "Cybersecurity Reporting",
        "group": "Strategic",
        "description": "Progress on the cybersecurity plans and the security posture are reported to the Executive regularly. The performance of cybersecurity, including its maturity and effectiveness, is also reported to the Executive on a regular basis."
    },

    # TACTICAL: 11 processes
    {
        "code": "TP.1",
        "name": "Security Policy Management",
        "group": "Tactical",
        "description": "Security policies and supporting guidelines, standards, and procedures are developed, implemented, and regularly updated."
    },
    {
        "code": "TP.2",
        "name": "Security Resources Management",
        "group": "Tactical",
        "description": "The financial and personnel resources of the cybersecurity program are managed."
    },
    {
        "code": "TP.3",
        "name": "Security Process Management",
        "group": "Tactical",
        "description": "Security processes are established, communicated to the appropriate personnel, monitored to ensure they meet agreed service levels, and improved to address any shortfalls."
    },
    {
        "code": "TP.4",
        "name": "Cyber Risk Management",
        "group": "Tactical",
        "description": "Risks associated with cyber threats and vulnerabilities are identified, assessed, and mitigated. Ensure that security risk is integrated with technology risk and is appropriately reflected in operational risk."
    },
    {
        "code": "TP.5",
        "name": "Supply Chain Management",
        "group": "Tactical",
        "description": "The security status of third-party suppliers is regularly assessed against security requirements (e.g., through surveys), and the risks they pose are identified, prioritized, and mitigated."
    },
    {
        "code": "TP.6",
        "name": "Technology Assets Security Records",
        "group": "Tactical",
        "description": "Technology assets are properly categorized and registered for ownership. Security information in the IT asset inventory is regularly maintained and validated through reviews."
    },
    {
        "code": "TP.7",
        "name": "Acquisition Management of Security Products/Services",
        "group": "Tactical",
        "description": "Manage, communicate, and monitor the acquisition of security products and services, ensuring compliance with the annual security plan."
    },
    {
        "code": "TP.8",
        "name": "Security Design and Delivery",
        "group": "Tactical",
        "description": "Conduct project reviews and audits to check for security compliance in design and delivery. Ensure that IT assets delivered by projects meet the minimum security baseline."
    },
    {
        "code": "TP.9",
        "name": "Cybersecurity Audits",
        "group": "Tactical",
        "description": "Carry out operational process audits to check control effectiveness, including annual sample controls testing, penetration testing, and unannounced testing exercises (red team)."
    },
    {
        "code": "TP.10",
        "name": "Identity and Access Management (IAM)",
        "group": "Tactical",
        "description": "Develop and regularly maintain the IAM strategy. Ensure IAM operations are effective."
    },
    {
        "code": "TP.11",
        "name": "Awareness and Competence Training",
        "group": "Tactical",
        "description": "Conduct regular cybersecurity awareness training for all users, such as phishing simulations and posters. Continuously improve the professional skills of security personnel through competence training."
    },

    # OPERATIONAL: 19 processes
    {
        "code": "OP.1",
        "name": "Security Monitoring",
        "group": "Operational",
        "description": "Continuously monitor, detect, and analyze an organization's IT systems, networks, and data to identify actual and potential malicious activities."
    },
    {
        "code": "OP.2",
        "name": "Incident Response",
        "group": "Operational",
        "description": "Appropriately respond to and address unforeseen incidents and service outages to restore normal operations. Establish, maintain and regularly exercise the incident response plan."
    },
    {
        "code": "OP.3",
        "name": "Malware Protection",
        "group": "Operational",
        "description": "Systems are protected using firewalls, antivirus, and intrusion detection system (IDS) products with up-to-date malware signatures."
    },
    {
        "code": "OP.4",
        "name": "Identity Administration",
        "group": "Operational",
        "description": "Manage the provisioning and de-provisioning of user accounts and carry out regular validation of user accounts."
    },
    {
        "code": "OP.5",
        "name": "Access Administration",
        "group": "Operational",
        "description": "Manage the issuing and removal of authorizations for users to access systems and information, and regularly review access permissions."
    },
    {
        "code": "OP.6",
        "name": "Privilege Administration",
        "group": "Operational",
        "description": "Manage and regularly review the granting and withdrawal of privileges for the administrative operation of applications and systems."
    },
    {
        "code": "OP.7",
        "name": "Network Zoning",
        "group": "Operational",
        "description": "Deploy and maintain the network zoning design, and regularly validate its integrity (e.g., checking firewall rules)."
    },
    {
        "code": "OP.8",
        "name": "Security Systems Operation",
        "group": "Operational",
        "description": "Operate and regularly maintain security systems to ensure their effective functioning. This includes routine physical, environmental, and other operational activities."
    },
    {
        "code": "OP.9",
        "name": "Vulnerability Management",
        "group": "Operational",
        "description": "Identify, validate, and record vulnerabilities. Test and apply patches in a timely manner."
    },
    {
        "code": "OP.10",
        "name": "Media Sanitisation",
        "group": "Operational",
        "description": "Manage, execute and review electronic sanitization procedures to ensure the removal of data from media scheduled for disposal."
    },
    {
        "code": "OP.11",
        "name": "System Hardening",
        "group": "Operational",
        "description": "Harden the security of systems, applications, and infrastructure by, for example, removing unnecessary services and shutting down unneeded ports. Ensure that system hardening complies with vendor-recommended practices and industry best practices."
    },
    {
        "code": "OP.12",
        "name": "Data Forensics",
        "group": "Operational",
        "description": "Enforce forensic procedures to collect evidence in the event of a breach when there is the possibility that the breach could lead to a formal investigation or prosecution."
    },
    {
        "code": "OP.13",
        "name": "Maintain Threat Intelligence",
        "group": "Operational",
        "description": "Manage threat sources and feeds of indicators of compromise."
    },
    {
        "code": "OP.14",
        "name": "Personnel Administration",
        "group": "Operational",
        "description": "Conduct background checks prior to employment where appropriate and update them throughout employment."
    },
    {
        "code": "OP.15",
        "name": "Certificate Administration",
        "group": "Operational",
        "description": "Cryptographic certificates are managed through their lifecycle, revoked when no longer valid or compromised, and replaced prior to expiry."
    },
    {
        "code": "OP.16",
        "name": "Third Party Remote Access",
        "group": "Operational",
        "description": "Third party remote access is managed, including integration with ticket-based provisioning of credentials, session recording, and sample review as appropriate."
    },
    {
        "code": "OP.17",
        "name": "Backup and Recovery",
        "group": "Operational",
        "description": "Create, store, test and maintain backups of data, and restore them in the event of data loss, system failure or other disruptions."
    },
    {
        "code": "OP.18",
        "name": "Change Control",
        "group": "Operational",
        "description": "All production technology, including cloud services, is subject to change control, with security considered as part of the change approval procedure."
    },
    {
        "code": "OP.19",
        "name": "Data Protection",
        "group": "Operational",
        "description": "Classify, store, and handle data to ensure adequate protection in storage and in transit."
    }
]

# Validate process counts
counts = {
    group: sum(1 for p in processes if p["group"] == group)
    for group in ["Strategic", "Tactical", "Operational"]
}

assert len(processes) == 36, "Incorrect total process count"
assert counts["Strategic"] == 6
assert counts["Tactical"] == 11
assert counts["Operational"] == 19

codes = [p["code"] for p in processes]
assert len(codes) == len(set(codes)), "Duplicate process codes"

# Export CSV
with OUTPUT.open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=["code", "name", "group", "description"]
    )
    writer.writeheader()
    writer.writerows(processes)

print("CSMPA PROCESS CATALOG CREATED")
print("Total processes:", len(processes))

for group, count in counts.items():
    print(group, ":", count)

print("Duplicate codes: 0")
print("Output:", OUTPUT)

