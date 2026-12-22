
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent

SOURCE = (
    BASE / "data" / "processed"
    / "CSMPA_maturity_assessment_input.csv"
)

OUTPUT_DIR = BASE / "data" / "processed"
REPORT_DIR = BASE / "results" / "reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

OUTPUT = (
    OUTPUT_DIR
    / "CSMPA_process_maturity_assessor_template.csv"
)

AUDIT = (
    REPORT_DIR
    / "CSMPA_Process_Maturity_Template_Audit.txt"
)


def main():

    print("=" * 70)
    print("CSMPA PROCESS MATURITY ASSESSMENT PREPARATION")
    print("=" * 70)

    if not SOURCE.exists():
        raise FileNotFoundError(
            f"Missing source: {SOURCE}"
        )

  df = pd.read_csv(SOURCE, dtype=str).fillna("")

    required = [
        "process_code",
        "process_name",
        "process_group",
        "process_description",
        "median",
        "iqr",
        "delphi_status"
    ]

    missing = [
        col for col in required
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing source columns: {missing}"
        )

    if df["process_code"].duplicated().any():
        raise ValueError(
            "Duplicate process codes detected"
        )

    if len(df) != 36:
        raise ValueError(
            f"Expected 36 processes, found {len(df)}"
        )

    # Preserve published Delphi statistics.
    df["delphi_median_reference"] = df["median"]
    df["delphi_iqr_reference"] = df["iqr"]

    # Assessor-entered fields.
    df["pm"] = ""
    df["pw"] = ""
    df["assessor"] = ""
    df["assessment_date"] = ""
    df["assessment_evidence"] = ""
    df["evidence_reference"] = ""

    df["assessment_status"] = "PENDING_ASSESSMENT"

    columns = [
        "process_code",
        "process_name",
        "process_group",
        "process_description",
        "median",
        "iqr",
        "delphi_status",
        "delphi_median_reference",
        "delphi_iqr_reference",
        "pm",
        "pw",
        "assessor",
        "assessment_date",
        "assessment_evidence",
        "evidence_reference",
        "assessment_status"
    ]

    df = df[columns]

    df.to_csv(
        OUTPUT,
        index=False,
        encoding="utf-8-sig"
    )

    # Audit completeness.
    audit_lines = [
        "CSMPA PROCESS MATURITY TEMPLATE AUDIT",
        "=" * 65,
        f"Total processes: {len(df)}",
        f"Strategic: {(df['process_group'] == 'Strategic').sum()}",
        f"Tactical: {(df['process_group'] == 'Tactical').sum()}",
        f"Operational: {(df['process_group'] == 'Operational').sum()}",
        "",
        "ASSESSMENT INPUT STATUS",
        "PM entered: 0",
        "PW entered: 0",
        "Assessor entered: 0",
        "Evidence entered: 0",
        "",
        "STATUS: TEMPLATE_READY_PENDING_REAL_ASSESSMENT",
        "",
        "IMPORTANT:",
        "- Delphi median is preserved as published evidence.",
        "- Delphi median is NOT substituted for PM.",
        "- PW is NOT automatically assigned.",
        "- No maturity scores were fabricated.",
        "",
        f"Output: {OUTPUT}"
    ]

    AUDIT.write_text(
        "\n".join(audit_lines),
        encoding="utf-8"
    )

    print("\nSOURCE VALIDATION")
    print("Original processes:", len(df))
    print("Unique processes:", df["process_code"].nunique())

    print("\nGROUP DISTRIBUTION")
    print(
        df.groupby("process_group")
        .size()
        .to_string()
    )

    print("\nASSESSMENT FIELDS")
    print("PM: Pending real assessment")
    print("PW: Pending documented weighting")
    print("Evidence: Pending")
    print("Assessor: Pending")

    print("\nOUTPUT:")
    print(OUTPUT)

    print("\nAUDIT:")
    print(AUDIT)

    print("\nNO ASSESSMENT VALUES FABRICATED.")
    print("PROCESS MATURITY TEMPLATE COMPLETED.")


if __name__ == "__main__":
    main()

