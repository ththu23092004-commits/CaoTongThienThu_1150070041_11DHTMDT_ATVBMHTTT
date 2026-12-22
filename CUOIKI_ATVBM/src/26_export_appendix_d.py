
import csv
from pathlib import Path

OUTPUT = Path(
    "data/processed/Appendix_D_Maturity_Levels.csv"
)

data = [
    [
        0,
        "Non-existent",
        "No process exists."
    ],
    [
        1,
        "Initial",
        "An unpredictable environment in which the process is ad hoc and case-by-case."
    ],
    [
        2,
        "Informal",
        "Similar processes and procedures exist, but there are no formal standardised procedures, no policy, and responsibility for the process is not clearly defined. There is a high degree of reliance on the knowledge of individuals and the sustainability of consistency is doubtful."
    ],
    [
        3,
        "Defined",
        "Processes are standardised and documented. It is left to the individuals to follow the processes and deviations are unlikely to be detected."
    ],
    [
        4,
        "Managed and Measurable",
        "Performance of the process is monitored and measured through-life and reported back to appropriate authorities within a clear governance framework."
    ],
    [
        5,
        "Optimized",
        "The process is refined through continuous improvement. There is an enterprise-wide, integrated, highly automated approach to monitoring and reporting, and the governance framework enables systemic understanding and communication of risks and opportunities. The process has high vitality and can adapt to changes in a cohesive, holistic manner, integrated and aligned with changing business activities."
    ]
]

columns = ["level", "maturity_name", "description"]

assert len(data) == 6
assert [row[0] for row in data] == list(range(6))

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
print("APPENDIX D - MATURITY LEVELS")
print("=" * 55)

for row in data:
    print(f"Level {row[0]}: {row[1]}")

print("\nTotal maturity levels:", len(data))
print("Output:", OUTPUT)
print("EXPORT COMPLETED")

