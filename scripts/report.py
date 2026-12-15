"""Display helpers and reproducible descriptive exhibits for the report."""

import subprocess
import sys
from io import BytesIO
from pathlib import Path

import pandas as pd
from IPython.display import Image, display
from matplotlib.figure import Figure

OUT = Path("outputs/robustness")
DATA = Path("data/processed")
NAVY = "#123653"
RUST = "#bd4426"


def rebuild():
    """Explicit opt-in only. Regenerate outputs in the current checkout."""
    for step in (
        "download",
        "availability",
        "report",
        "recovery",
        "estimate",
        "verify",
        "robust",
        "robust_tables",
        "robust_plots",
        "check_robust",
    ):
        print(f"Running {step}", flush=True)
        subprocess.run([sys.executable, f"scripts/{step}.py"], check=True)


BLUE = "#20649b"


def descriptive():
    """Compute summaries before regression selection. Keep global series monthly."""
    p = pd.read_csv(DATA / "monthly_panel.csv", parse_dates=["month"])
    assert not p.duplicated(["country", "month"]).any()
    assert (
        p.groupby("month")[["gpr", "gpr_index", "high", "d_vix"]]
        .nunique(dropna=False)
        .eq(1)
        .all()
        .all()
    )
    g = p.drop_duplicates("month").sort_values("month")
    assert len(g) == 482
    values = {"Recent GPR (index)": g.gpr_index, "Log GPR (SD)": g.gpr}
    for group in ["G10", "EM10"]:
        values[group + " monthly FX change (log points)"] = p.loc[
            p.group == group, "d_fx"
        ]
    values.update(
        {
            "VIX change (index points)": g.d_vix,
            "Policy spread change (percentage points)": p.d_spread,
            "CPI inflation (log points)": p.inflation,
            "IP growth (log points)": p.ip_growth,
        }
    )
    table = pd.DataFrame({label: v.describe() for label, v in values.items()}).T
    table[["count", "mean", "std", "min", "50%", "max"]].to_csv(
        DATA / "descriptive.csv", index_label="Series"
    )
    fig = Figure(figsize=(10, 3.25), layout="constrained")
    ax = fig.subplots()
    q = g.gpr.quantile(0.9)
    assert g.high.eq(g.gpr.gt(q)).all()
    peaks = g[g.high == 1]
    ax.plot(g.month, g.gpr, color=BLUE, lw=1.05)
    ax.scatter(peaks.month, peaks.gpr, s=12, color=RUST, zorder=4)
    ax.axhline(q, ls="--", color=RUST, lw=1, label="90th percentile")
    ax.axhline(0, color="#8899a6", lw=0.6)
    for year in [1990, 2001, 2003, 2022]:
        row = g.loc[g.loc[g.month.dt.year == year, "gpr"].idxmax()]
        ax.annotate(
            row.month.strftime("%b %Y"),
            (row.month, row.gpr),
            xytext=(0, 9),
            textcoords="offset points",
            ha="center",
            fontsize=9,
            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.5},
            color=NAVY,
        )
    ax.set(ylabel="Standardized log GPR", ylim=(-3, 6))
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.legend(loc="upper right", frameon=False)
    ax.margins(x=0.02)
    fig.savefig(DATA / "gpr_history.png", dpi=165)


def table(frame):
    display(
        frame.style.format(precision=3, na_rep="—").set_table_styles(
            [
                {
                    "selector": "th",
                    "props": "background-color:#163952;color:white;padding:6px 9px;text-align:left;",
                },
                {
                    "selector": "td",
                    "props": "padding:5px 9px;text-align:right;border-bottom:1px solid #a1b4c5;",
                },
            ]
        )
    )


def irf_plot(curves):
    """Rebuild the two panels from estimates with pointwise uncertainty."""
    fig = Figure(figsize=(10.5, 4.1))
    axes = fig.subplots(1, 2, sharey=True)
    for ax, group in zip(axes, ["G10", "EM10"], strict=True):
        for regime, color, style, label in [
            ("normal", BLUE, "--", "At or below cutoff"),
            ("high", RUST, "-", "High GPR"),
        ]:
            path = curves[
                (curves.group == group) & (curves.regime == regime)
            ].sort_values("h")
            assert path.h.tolist() == list(range(13))
            for level in (90, 68):
                ax.fill_between(
                    path.h,
                    path[f"lower{level}"],
                    path[f"upper{level}"],
                    color=color,
                    alpha=0.15,
                    lw=0,
                )
            ax.plot(path.h, path.response, style, lw=2, color=color, label=label)
        ax.set(
            title=group + "  ·  5 economies",
            xlabel="Months after news",
            xticks=range(0, 13, 2),
            xlim=(0, 12),
        )
        ax.axhline(0, color=NAVY, lw=0.7)
        ax.spines[["top", "right"]].set_visible(False)
    axes[0].set_ylabel("Cumulative FX response (log points)")
    fig.legend(
        *axes[0].get_legend_handles_labels(), loc="upper center", ncol=2, frameon=False
    )
    fig.subplots_adjust(top=0.80, bottom=0.17, left=0.08, right=0.98)
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=160)
    display(
        Image(
            data=buf.getvalue(),
            width=970,
            alt="IMF full model. High-risk G10 depreciation peaks after four months. EM10 shows early appreciation and an uncertain later response.",
        )
    )


def scenario_table(irf):
    rows = irf.query(
        "group=='G10' and h==4 and regime=='high' and model in ['M4','Alt']"
    )
    cases = ["baseline", "July", "lag1", "lag3", "last_VIX"]
    return (
        rows[rows.case.isin(cases)]
        .pivot(index="case", columns="model", values=["response", "p_value"])
        .loc[cases]
    )


if __name__ == "__main__":
    descriptive()
