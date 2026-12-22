
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

BASE = Path("data/processed")
OUTPUT = Path("results/figures")

OUTPUT.mkdir(parents=True, exist_ok=True)

# ==========================================
# GLOBAL RESEARCH FIGURE SETTINGS
# ==========================================

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.titlesize": 15,
    "axes.labelsize": 12,
    "xtick.labelsize": 11,
    "ytick.labelsize": 11,
    "figure.dpi": 120,
    "savefig.dpi": 300,
    "axes.spines.top": False,
    "axes.spines.right": False
})


def save_figure(fig, filename):
    path = OUTPUT / filename

    fig.savefig(
        path,
        dpi=300,
        bbox_inches="tight",
        facecolor="white"
    )

    plt.close(fig)

    print("EXPORTED:", path)


# ==========================================
# FIGURE 1: PROCESS MAPPING COVERAGE
# ==========================================

df = pd.read_csv(
    BASE / "CSMPA_process_coverage_final.csv"
)

df["active_mapping_records"] = pd.to_numeric(
    df["active_mapping_records"],
    errors="raise"
)

total_processes = len(df)

mapped = int(
    (df["active_mapping_records"] > 0).sum()
)

unmapped = total_processes - mapped

if total_processes == 0:
    raise ValueError("Process dataset is empty.")

values = [mapped, unmapped]
labels = ["Mapped", "Unmapped"]

percentages = [
    value / total_processes * 100
    for value in values
]

fig, ax = plt.subplots(figsize=(8, 5.5))

bars = ax.bar(
    labels,
    values,
    width=0.55
)

for bar, value, percentage in zip(
    bars, values, percentages
):
    ax.annotate(
        f"{value} ({percentage:.2f}%)",
        xy=(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height()
        ),
        xytext=(0, 8),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontsize=11,
        fontweight="bold"
    )

ax.set_title(
    "CSMPA Process Mapping Coverage",
    pad=18,
    fontweight="bold"
)

ax.set_ylabel("Number of Processes")
ax.set_xlabel("Mapping Status")

ax.set_ylim(0, max(values) * 1.22)

ax.set_yticks(
    range(0, max(values) + 5, 5)
)

ax.grid(
    axis="y",
    linestyle="--",
    alpha=0.3
)

ax.set_axisbelow(True)

fig.tight_layout()

save_figure(
    fig,
    "Figure_1_Process_Coverage_FINAL.png"
)


# ==========================================
# FIGURE 2: GROUP CROSSWALK MATCH RATE
# ==========================================

groups = pd.read_csv(
    BASE / "CSMPA_group_coverage_final.csv"
)

groups["crosswalk_match_rate"] = pd.to_numeric(
    groups["crosswalk_match_rate"],
    errors="raise"
)

group_order = [
    "Strategic",
    "Tactical",
    "Operational"
]

groups["process_group"] = pd.Categorical(
    groups["process_group"],
    categories=group_order,
    ordered=True
)

groups = groups.sort_values(
    "process_group"
)

if groups["crosswalk_match_rate"].isna().any():
    raise ValueError("Missing group match rate.")

fig, ax = plt.subplots(figsize=(9, 5.5))

bars = ax.bar(
    groups["process_group"].astype(str),
    groups["crosswalk_match_rate"],
    width=0.55
)

for bar, value in zip(
    bars,
    groups["crosswalk_match_rate"]
):
    ax.annotate(
        f"{value:.2f}%",
        xy=(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height()
        ),
        xytext=(0, 8),
        textcoords="offset points",
        ha="center",
        va="bottom",
        fontsize=11,
        fontweight="bold"
    )

ax.set_title(
    "Crosswalk Match Rate by Process Group",
    pad=18,
    fontweight="bold"
)

ax.set_ylabel("Match Rate (%)")
ax.set_xlabel("Process Group")

ax.set_ylim(0, 112)
ax.set_yticks(range(0, 101, 10))

ax.grid(
    axis="y",
    linestyle="--",
    alpha=0.3
)

ax.set_axisbelow(True)

fig.tight_layout()

save_figure(
    fig,
    "Figure_2_Group_Crosswalk_FINAL.png"
)


# ==========================================
# FIGURE 3: FINAL NIST CROSSWALK AUDIT
# ==========================================

audit = pd.read_csv(
    BASE / "CSMPA_final_mapping_summary.csv"
)

audit["reference_count"] = pd.to_numeric(
    audit["reference_count"],
    errors="raise"
)

status_labels = {
    "FOUND_IN_NIST_CROSSWALK":
        "Found in NIST Crosswalk",

    "VALID_CONTROL_NOT_IN_CROSSWALK":
        "Valid Control Outside Crosswalk",

    "CONTROL_NOT_FOUND_IN_INVENTORY":
        "Control Not Found in Inventory"
}

status_order = list(status_labels.keys())

audit = (
    audit.set_index("audit_status")
    .reindex(status_order, fill_value=0)
    .rename_axis("audit_status")
    .reset_index()
)

audit["reference_count"] = (
    audit["reference_count"].fillna(0)
)

total_references = int(
    audit["reference_count"].sum()
)

if total_references == 0:
    raise ValueError("Audit dataset is empty.")

audit["percentage"] = (
    audit["reference_count"]
    / total_references * 100
)

display_labels = [
    status_labels[status]
    for status in audit["audit_status"]
]

fig, ax = plt.subplots(figsize=(10, 5.8))

bars = ax.barh(
    display_labels,
    audit["reference_count"],
    height=0.55
)

for bar, count, percentage in zip(
    bars,
    audit["reference_count"],
    audit["percentage"]
):
    ax.annotate(
        f"{int(count):,} ({percentage:.2f}%)",
        xy=(
            bar.get_width(),
            bar.get_y() + bar.get_height() / 2
        ),
        xytext=(8, 0),
        textcoords="offset points",
        ha="left",
        va="center",
        fontsize=10,
        fontweight="bold"
    )

ax.set_title(
    "Final NIST Crosswalk Audit",
    pad=18,
    fontweight="bold"
)

ax.set_xlabel("Number of Control References")

max_count = max(
    audit["reference_count"].max(),
    1
)

ax.set_xlim(0, max_count * 1.30)

ax.grid(
    axis="x",
    linestyle="--",
    alpha=0.3
)

ax.set_axisbelow(True)

ax.invert_yaxis()

fig.tight_layout()

save_figure(
    fig,
    "Figure_3_Crosswalk_Audit_FINAL.png"
)


# ==========================================
# FINAL SUMMARY
# ==========================================

print("\n" + "=" * 60)
print("FINAL RESEARCH FIGURES GENERATED")
print("=" * 60)

print("\nFIGURE 1")
print("Mapped:", mapped)
print("Unmapped:", unmapped)
print("Total:", total_processes)

print("\nFIGURE 2")

for _, row in groups.iterrows():
    print(
        row["process_group"],
        ":",
        f'{row["crosswalk_match_rate"]:.2f}%'
    )

print("\nFIGURE 3")

for _, row in audit.iterrows():
    print(
        row["audit_status"],
        ":",
        int(row["reference_count"]),
        f'({row["percentage"]:.2f}%)'
    )

print("\nTOTAL FINAL FIGURES: 3")
print("OUTPUT DIRECTORY:", OUTPUT)
print("\nGENERATION COMPLETED")
