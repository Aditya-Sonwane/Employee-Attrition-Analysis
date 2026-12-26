"""Small helper functions shared by the notebook (paths, chart style, a few statistics)."""

import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.ticker import FuncFormatter  # noqa: F401  (re-exported for the notebook)
from scipy import stats
from statsmodels.stats.proportion import proportion_confint

# ---------------------------------------------------------------- paths
ROOT = Path(__file__).resolve().parents[1]
RAW_FILE = ROOT / "data" / "raw" / "hr_employee_attrition_simulated.csv"
CLEAN_FILE = ROOT / "data" / "processed" / "hr_employee_clean.csv"
FIG_DIR = ROOT / "outputs" / "figures"
TABLE_DIR = ROOT / "outputs" / "tables"

# ---------------------------------------------------------------- colours
BLUE = "#257de0"     # employees who stayed / main colour
ORANGE = "#f47230"   # employees who left / attention
GREY = "#b8b8b8"
INK = "#191919"
INK_SOFT = "#666666"
GRID = "#e6e6e6"
DIVERGING = LinearSegmentedColormap.from_list("blue_orange", [BLUE, "#f2f2f2", ORANGE])


def set_style():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 150,
        "figure.facecolor": "white", "axes.facecolor": "white",
        "axes.edgecolor": GRID, "axes.labelcolor": INK_SOFT,
        "axes.titlecolor": INK, "axes.titlesize": 13, "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "axes.axisbelow": True,
        "grid.color": GRID, "grid.linewidth": 0.8,
        "xtick.color": INK_SOFT, "ytick.color": INK_SOFT,
        "text.color": INK, "font.size": 10, "legend.frameon": False,
    })


def save_fig(name):
    """Save the current figure into outputs/figures and show it."""
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        plt.tight_layout()
    plt.savefig(FIG_DIR / f"{name}.png", bbox_inches="tight")
    plt.show()


def save_table(df, name):
    TABLE_DIR.mkdir(parents=True, exist_ok=True)
    df.to_csv(TABLE_DIR / f"{name}.csv")


def hbar(ax, labels, values, label_fmt=None, colors=None, height=0.62):
    """Horizontal bars, first item on top, value label at the end of each bar."""
    labels, values = list(labels), list(values)
    colors = colors if colors is not None else [BLUE] * len(values)
    y = np.arange(len(values))[::-1]
    ax.barh(y, values, color=colors, height=height)
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    label_fmt = label_fmt or (lambda v: f"{v:,.0f}")
    top = max(values) if values else 1
    for yi, v in zip(y, values):
        ax.text(v + top * 0.01, yi, label_fmt(v), va="center", fontsize=9, color=INK_SOFT, zorder=5,
                bbox=dict(facecolor="white", edgecolor="none", pad=1))
    ax.set_xlim(0, top * 1.25)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:,.0f}"))
    ax.grid(axis="y", visible=False)
    return ax


# ---------------------------------------------------------------- statistics
def rate_table(df, by, flag="left", min_n=1):
    """Attrition rate per group with a 95% Wilson confidence interval."""
    g = df.groupby(by, observed=True)[flag].agg(headcount="size", leavers="sum")
    g = g[g["headcount"] >= min_n].copy()
    ci = [proportion_confint(k, n, method="wilson") for k, n in zip(g["leavers"], g["headcount"])]
    g["rate_%"] = g["leavers"] / g["headcount"] * 100
    g["ci_low_%"] = [c[0] * 100 for c in ci]
    g["ci_high_%"] = [c[1] * 100 for c in ci]
    return g


def cramers_v(table):
    """Strength of association between two categorical variables (0 = none, 1 = perfect)."""
    chi2 = stats.chi2_contingency(table, correction=False)[0]
    n = np.asarray(table).sum()
    k = min(np.asarray(table).shape) - 1
    return float(np.sqrt(chi2 / (n * k)))


def cohens_d(a, b):
    """Difference in means in units of the pooled standard deviation."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    pooled = np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / (len(a) + len(b) - 2))
    return float((a.mean() - b.mean()) / pooled)


def auc_from_groups(values_left, values_stay):
    """Chance that a random leaver has a higher value than a random stayer (0.5 = no difference)."""
    u = stats.mannwhitneyu(values_left, values_stay, alternative="two-sided").statistic
    return float(u / (len(values_left) * len(values_stay)))
