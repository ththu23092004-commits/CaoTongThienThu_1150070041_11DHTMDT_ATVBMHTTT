
import pandas as pd
from pathlib import Path

BASE = Path("data/processed")
OUTPUT = BASE / "CSMPA_delphi_validation.csv"
SUMMARY = BASE / "CSMPA_delphi_validation_summary.csv"

df = pd.read_csv(BASE / "Appendix_A_Delphi_Round3.csv")

df["median"] = pd.to_numeric(df["median"], errors="coerce")
df["iqr"] = pd.to_numeric(df["iqr"], errors="coerce")

df["median_pass"] = df["median"] >= 4
df["iqr_pass"] = df["iqr"] <= 1

df["validation_status"] = (
    df["median_pass"] & df["iqr_pass"]
).map({
    True: "ACCEPTED",
    False: "NEEDS_REVIEW"
})

df["validation_reason"] = df.apply(
    lambda row: (
        "Meets both criteria"
        if row["validation_status"] == "ACCEPTED"
        else "Does not meet one or both criteria"
    ),
    axis=1
)

df.to_csv(OUTPUT, index=False, encoding="utf-8-sig")

accepted = (df["validation_status"] == "ACCEPTED").sum()
review = len(df) - accepted

summary = pd.DataFrame([
    {
        "metric": "Total processes",
        "value": len(df)
    },
    {
        "metric": "Accepted processes",
        "value": accepted
    },
    {
        "metric": "Processes needing review",
        "value": review
    },
    {
        "metric": "Acceptance rate (%)",
        "value": round(accepted / len(df) * 100, 2)
    }
])

summary.to_csv(SUMMARY, index=False, encoding="utf-8-sig")

print("=" * 55)
print("CSMPA DELPHI VALIDATION")
print("=" * 55)
print("Total processes:", len(df))
print("Accepted:", accepted)
print("Needs review:", review)
print("Acceptance rate:", round(accepted / len(df) * 100, 2), "%")

print("\nVALIDATION DETAILS")
print(df[
    ["process_code", "median", "iqr", "validation_status"]
].to_string(index=False))

print("\nOUTPUTS:")
print(OUTPUT)
print(SUMMARY)
print("\nDELPHI VALIDATION COMPLETED")

