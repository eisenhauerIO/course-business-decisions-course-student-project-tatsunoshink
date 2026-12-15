"""Run from the repository root after scripts/availability.py."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from projections import run_group


def main():
    out = Path("outputs/preliminary")
    out.mkdir(parents=True, exist_ok=True)
    panel = pd.read_csv(
        "data/processed/monthly_panel.csv",
        parse_dates=["month"],
        index_col=["country", "month"],
    )
    panel.isna().groupby(level="country").sum().to_csv(out / "missing.csv")
    jobs = [run_group(panel, g) for g in ["G10", "EM10"]]
    irf, summary, counts = [pd.DataFrame(jobs[0][i] + jobs[1][i]) for i in range(3)]
    for name, df in zip(
        ["irf", "samples", "country_counts"], [irf, summary, counts], strict=True
    ):
        df.to_csv(out / (name + ".csv"), index=False)
    if summary.error.ne("").any():
        raise RuntimeError(
            summary[summary.error.ne("")][["group", "h", "model", "error"]]
            .head()
            .to_string()
        )
    wide = irf.pivot(index=["group", "regime", "h"], columns="model", values="response")
    wide["sample_B_minus_A"] = wide.M1_matched - wide.M1
    wide["controls_C_minus_B"] = wide.M4 - wide.M1_matched
    wide.to_csv(out / "comparison.csv")
    for name in ["full_controls", "models", "decomposition"]:
        plot(irf, out, name)


def plot(irf, out, name):
    baseline = name == "full_controls"
    fig, axes = plt.subplots(
        1 if baseline else 2,
        2,
        figsize=(12, 5 if baseline else 8),
        squeeze=False,
        sharey=True,
    )
    colors = ["#2365a1", "#d66828", "#008474", "#6d438c"]
    labels = {
        "models": ["M1", "M2", "M3", "M4"],
        "decomposition": ["M1", "M1_matched", "M4"],
    }
    titles = {
        "full_controls": "M4   /   Global GPR responses with all controls",
        "models": "Models 1–4   /   Each model uses its available sample",
        "decomposition": "Sample composition and additional controls",
    }
    for j, group in enumerate(["G10", "EM10"]):
        for i, regime in enumerate(["normal", "high"]):
            ax = axes[0 if baseline else i, j]
            d = irf[(irf.group == group) & (irf.regime == regime)]
            reg = ["Below or at threshold", "High GPR"][i]
            if baseline:
                r = d[d.model == "M4"]
                for level in [90, 68]:
                    ax.fill_between(
                        r.h,
                        r[f"lower{level}"],
                        r[f"upper{level}"],
                        color=colors[i],
                        alpha=0.13,
                    )
                ax.plot(
                    r.h,
                    r.response,
                    color=colors[i],
                    ls=["--", "-"][i],
                    lw=2.3,
                    label=reg,
                )
            else:
                for k, m in enumerate(labels[name]):
                    r = d[d.model == m]
                    label = (
                        m
                        if name == "models"
                        else ["A  M1 available", "B  M1 on M4 rows", "C  M4"][k]
                    )
                    ax.plot(
                        r.h,
                        r.response,
                        color=colors[k],
                        label=label,
                        ls=["--", "-.", ":", "-"][
                            k if name == "models" else [0, 1, 3][k]
                        ],
                        lw=2.2,
                    )
            ax.set_title(
                group
                + ("  ·  5 contributing economies" if baseline else "  ·  " + reg),
                loc="left",
            )
    for ax in axes.flat:
        ax.axhline(0, color="#354155", lw=0.9)
        ax.grid(axis="y", alpha=0.2)
        ax.set(xticks=range(0, 13, 2), xlabel="Months after shock", xlim=(0, 12))
        ax.spines[["top", "right"]].set_visible(False)
    fig.suptitle(titles[name], x=0.075, ha="left", fontsize=16, fontweight="bold")
    fig.supylabel("Cumulative response (100 × log change)", fontsize=11)
    fig.legend(
        *axes[0, 0].get_legend_handles_labels(),
        loc="upper left",
        bbox_to_anchor=(0.065, 0.93 if baseline else 0.95),
        ncol=4,
        frameon=False,
    )
    fig.subplots_adjust(
        left=0.08,
        right=0.98,
        bottom=0.21 if baseline else 0.14,
        top=0.78 if baseline else 0.85,
        hspace=0.48,
    )
    fig.text(
        0.075,
        0.035,
        "Preliminary   |   One SD of log GPR. Positive = local depreciation against USD."
        + (
            "   Darker 68% and lighter 90% pointwise bands."
            if baseline
            else "   IMF policy rates. Modified specifications M1–M3."
        ),
    )
    fig.savefig(out / (name + ".png"), dpi=155)
    plt.close(fig)


if __name__ == "__main__":
    main()
