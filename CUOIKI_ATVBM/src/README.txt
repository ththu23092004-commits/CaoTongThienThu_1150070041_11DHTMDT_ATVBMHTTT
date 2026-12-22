CSMPA REPRODUCTION COMPLETION PACK
===================================

Copy the two Python scripts from src/ into your project's src/ folder.

Run in PowerShell from the project root:
  python src/81_reconcile_nist_crosswalk.py
  python src/82_build_reproduction_status_report.py

What this pack does:
- Reconciles the 740 NIST CSF 2.0 -> SP 800-53 reference rows against the existing 737-row validated crosswalk.
- Separates exact procedure matches from controls that exist in the inventory but have no assessment procedure.
- Produces an evidence-based reproduction status report.
- Does NOT invent PM, PW, BR, RR, DT, IR, CW, services, or control-attribute links.
- Keeps NIST CSF 2.0 / SP 800-53 / NVD / Enterprise Inventory as supplementary extensions, not original paper results.

Important:
A successful formula unit test is verification of code behavior only, not empirical reproduction.
The original paper and Supplementary User Guide do not provide respondent-level Delphi answers or a complete real-organization assessment dataset. Therefore empirical scores depending on those inputs must remain NOT_CALCULABLE unless a traceable assessment source is supplied.
