
from pathlib import Path
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from matplotlib.colors import ListedColormap
import textwrap

BASE = Path(__file__).resolve().parent.parent
TABLES = BASE / "results" / "tables"
FIGURES = BASE / "results" / "figures"

FIGURES.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 14,
    "axes.labelsize": 11,
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white"
})

print("=" * 70)
print("CSMPA REPRODUCTION FIGURES")
print("=" * 70)

# ==================================================
# LOAD VERIFIED DATA
# ==================================================

mapping = pd.read_csv(
    TABLES / "Table_30_Standards_Crosswalk_Reproduced.csv",
    dtype=str
).fillna("")

delphi = pd.read_csv(
    TABLES / "Appendix_A1_Original_Reference.csv"
)

validation = pd.read_csv(
    TABLES / "Table_45_Original_Appendices_Validation.csv"
)

tests = pd.read_csv(
    TABLES / "Table_44_CSMPA_Formula_Verification.csv"
)

groups = ["Strategic", "Tactical", "Operational"]

colors = {
    "Strategic": "#244A73",
    "Tactical": "#287D8E",
    "Operational": "#47865C"
}

generated = []


def save_figure(fig, filename):
    path = FIGURES / filename

    fig.savefig(
        path,
        dpi=300,
        bbox_inches="tight",
        pad_inches=0.2
    )

    plt.close(fig)
    generated.append(filename)
    print("CREATED:", filename)


# ==================================================
# FIGURE 1
# HIERARCHICAL PROCESS MODEL
# ==================================================

fig, ax = plt.subplots(figsize=(17, 16))

ax.set_xlim(0, 17)
ax.set_ylim(0, 17)
ax.axis("off")

ax.text(
    8.5, 16.5,
    "Cybersecurity Management Process Model",
    ha="center",
    fontsize=21,
    fontweight="bold"
)

ax.text(
    8.5, 15.95,
    "CSMPA - 36 Cybersecurity Processes",
    ha="center",
    fontsize=13,
    color="#475569"
)

for i, group in enumerate(groups):

    x = 0.3 + i * 5.6

    subset = mapping[
        mapping["process_group"] == group
    ].reset_index(drop=True)

    header = FancyBboxPatch(
        (x, 14.8), 5.2, 0.75,
        boxstyle="round,pad=0.04",
        facecolor=colors[group],
        edgecolor="none"
    )

    ax.add_patch(header)

    ax.text(
        x + 2.6, 15.17,
        f"{group} ({len(subset)})",
        ha="center",
        va="center",
        color="white",
        fontsize=14,
        fontweight="bold"
    )

    for j, row in subset.iterrows():

        y = 14.0 - j * 0.72

        rect = FancyBboxPatch(
            (x, y),
            5.2, 0.62,
            boxstyle="round,pad=0.03",
            facecolor="#F1F5F9",
            edgecolor=colors[group],
            linewidth=0.8
        )

        ax.add_patch(rect)

        label = (
            row["process_code"]
            + "  "
            + row["process_name"]
        )

        label = textwrap.fill(label, width=49)

        ax.text(
            x + 0.15,
            y + 0.31,
            label,
            ha="left",
            va="center",
            fontsize=8.5
        )

ax.text(
    8.5, 0.3,
    "Source: Liu et al. (2025), Appendix B. "
    "Reconstructed three-tier process structure.",
    ha="center",
    fontsize=9,
    color="#64748B"
)

save_figure(
    fig,
    "Figure_01_CSMPA_Hierarchical_Model.png"
)


# ==================================================
# FIGURE 2
# DELPHI ROUND 3
# ==================================================

df = mapping[
    ["process_code", "process_name", "process_group"]
].merge(
    delphi,
    on="process_code",
    how="inner",
    validate="one_to_one"
)

fig, ax = plt.subplots(figsize=(14, 16))

labels = (
    df["process_code"]
    + " - "
    + df["process_name"]
)

bar_colors = [
    colors.get(group, "#64748B")
    for group in df["process_group"]
]

ax.barh(
    range(len(df)),
    df["mean"],
    color=bar_colors,
    alpha=0.88
)

ax.set_yticks(range(len(df)))
ax.set_yticklabels(labels, fontsize=9)
ax.invert_yaxis()

ax.set_xlim(0, 5.5)

ax.set_xlabel("Published mean Delphi score")
ax.set_title("Delphi Round 3 - Published Mean Scores")

ax.grid(
    axis="x",
    linestyle="--",
    alpha=0.25
)

for i, score in enumerate(df["mean"]):
    ax.text(
        score + 0.05,
        i,
        f"{score:.1f}",
        va="center",
        fontsize=9
    )

fig.tight_layout()

save_figure(
    fig,
    "Figure_02_Delphi_Round3_Mean_Scores.png"
)


# ==================================================
# FIGURE 3
# STANDARDS MAPPING HEATMAP
# ==================================================

standards = [
    "ISM3",
    "ISO_27022",
    "NIST_CSF",
    "COBIT"
]

matrix = mapping[standards].apply(
    lambda column: column.str.strip().ne("").astype(int)
)

fig, ax = plt.subplots(figsize=(8, 13))

cmap = ListedColormap([
    "#E2E8F0",
    "#287D8E"
])

ax.imshow(
    matrix.to_numpy(),
    aspect="auto",
    cmap=cmap,
    vmin=0,
    vmax=1
)

ax.set_xticks(range(4))

ax.set_xticklabels([
    "ISM3",
    "ISO 27022",
    "NIST CSF",
    "COBIT"
])

ax.set_yticks(range(len(mapping)))

ax.set_yticklabels(
    mapping["process_code"]
)

ax.set_title(
    "CSMPA Standards Mapping - Appendix C1"
)

for row in range(len(matrix)):
    for col in range(len(standards)):

        value = matrix.iloc[row, col]

        ax.text(
            col, row,
            "1" if value else "-",
            ha="center",
            va="center",
            fontsize=9,
            color="white" if value else "#94A3B8"
        )

fig.tight_layout()

save_figure(
    fig,
    "Figure_03_Standards_Mapping_Heatmap.png"
)


# ==================================================
# FIGURE 4
# STANDARDS COVERAGE
# ==================================================

coverage = matrix.sum()
percent = coverage / len(mapping) * 100

fig, ax = plt.subplots(figsize=(10, 6))

names = [
    "ISM3",
    "ISO 27022",
    "NIST CSF",
    "COBIT"
]

bars = ax.bar(
    names,
    percent,
    color=[
        "#244A73",
        "#287D8E",
        "#47865C",
        "#7768A6"
    ],
    width=0.6
)

ax.set_ylim(0, 100)

ax.set_ylabel("Mapped processes (%)")

ax.set_title(
    "Coverage of Four Cybersecurity Standards"
)

ax.grid(
    axis="y",
    alpha=0.25,
    linestyle="--"
)

for bar, count, value in zip(
    bars, coverage, percent
):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 2,
        f"{count}/36\n{value:.2f}%",
        ha="center",
        fontsize=11
    )

fig.tight_layout()

save_figure(
    fig,
    "Figure_04_Standards_Coverage.png"
)


# ==================================================
# FIGURE 5
# APPENDIX VALIDATION
# ==================================================

summary = (
    validation.assign(
        matched=validation["status"].eq("MATCH")
    )
    .groupby("appendix")
    .agg(
        total=("status", "size"),
        matched=("matched", "sum")
    )
    .reindex(["A1", "C1", "D1"])
)

fig, ax = plt.subplots(figsize=(10, 6))

bars = ax.bar(
    summary.index,
    summary["matched"],
    color=["#244A73", "#287D8E", "#47865C"],
    width=0.55
)

ax.set_ylabel("Matched fields")
ax.set_title("Validation Against Original Appendices")

ax.set_ylim(
    0,
    summary["total"].max() * 1.2
)

for bar, matched, total in zip(
    bars,
    summary["matched"],
    summary["total"]
):

    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 3,
        f"{matched}/{total}",
        ha="center",
        fontweight="bold"
    )

ax.grid(
    axis="y",
    linestyle="--",
    alpha=0.25
)

fig.tight_layout()

save_figure(
    fig,
    "Figure_05_Appendices_Validation.png"
)


# ==================================================
# FIGURE 6
# FORMULA UNIT TESTS
# ==================================================

passed = int(
    tests["status"].eq("PASS").sum()
)

failed = len(tests) - passed

fig, ax = plt.subplots(figsize=(9, 5))

bars = ax.bar(
    ["Passed", "Failed"],
    [passed, failed],
    color=["#47865C", "#C75050"],
    width=0.5
)

ax.set_ylim(0, max(len(tests), 1) * 1.25)

ax.set_ylabel("Number of tests")

ax.set_title(
    "CSMPA Formula Verification - Synthetic Unit Tests"
)

for bar, value in zip(
    bars, [passed, failed]
):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        value + 0.5,
        str(value),
        ha="center",
        fontsize=14,
        fontweight="bold"
    )

fig.tight_layout()

save_figure(
    fig,
    "Figure_06_Formula_Verification.png"
)


# ==================================================
# FINAL SUMMARY
# ==================================================

print("\n" + "=" * 70)
print("FIGURE GENERATION SUMMARY")
print("=" * 70)

print("Total figures generated:", len(generated))

for filename in generated:
    print(filename)

print("\nOUTPUT DIRECTORY:")
print(FIGURES)

print("\nNo empirical assessment values fabricated.")
print("Figures are reconstructed or supplementary analyses.")
print("FIGURE GENERATION COMPLETED")

