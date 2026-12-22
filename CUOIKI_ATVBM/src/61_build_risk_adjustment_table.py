
from pathlib import Path
import pandas as pd

BASE = Path(__file__).resolve().parent.parent
TABLES = BASE / "results" / "tables"

print("=" * 65)
print("CSMPA MATURITY RISK ADJUSTMENT")
print("=" * 65)

# Exact values from Supplementary User Guide, Appendix, Table 1
data = [
    {"maturity_name": "Initial", "dr_percent": 200, "dr_factor": 2.00},
    {"maturity_name": "Informal", "dr_percent": 150, "dr_factor": 1.50},
    {"maturity_name": "Defined", "dr_percent": 100, "dr_factor": 1.00},
    {"maturity_name": "Managed", "dr_percent": 75, "dr_factor": 0.75},
    {"maturity_name": "Optimized", "dr_percent": 50, "dr_factor": 0.50},
]

df = pd.DataFrame(data)

output = TABLES / "Table_35_Maturity_Risk_Adjustment.csv"

df.to_csv(
    output,
    index=False,
    encoding="utf-8-sig"
)

print("\nRISK ADJUSTMENT TABLE")
print(df.to_string(index=False))

print("\nOUTPUT:")
print(output)

print("\nTotal maturity risk adjustment levels:", len(df))
print("Source: Supplementary User Guide, Appendix, Table 1")
print("No additional risk factors invented.")

print("\nRISK ADJUSTMENT TABLE COMPLETED")

