"""Export vector and raster figures from saved estimates."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import MaxNLocator
from robust import GROUPS, MODELS, OUT

ink = "#112F46"
red = "#BF4426"
teal = "#007C79"
blue = "#2661AF"
gold = "#AC710D"
violet = "#78509D"
labels = {"M4": "IMF controls", "Alt": "Alternative controls", "M1": "Parsimonious"}
plt.rcParams.update(
    {
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "text.color": ink,
        "xtick.color": ink,
        "ytick.color": ink,
        "pdf.fonttype": 42,
    }
)


def canvas(title, subtitle):
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.7), sharex=True, sharey=True)
    fig.subplots_adjust(
        top=0.76, bottom=0.15, left=0.085, right=0.972, hspace=0.31, wspace=0.13
    )
    fig.text(0.07, 0.945, title, weight="bold", fontsize=18)
    fig.text(0.07, 0.901, subtitle, fontsize=10)
    for i, regime in enumerate(["high", "normal"]):
        for j, g in enumerate(GROUPS):
            ax = axes[i, j]
            ax.set_title(
                g + "   /   " + ["High GPR", "At or below threshold"][i],
                loc="left",
                fontsize=11,
                weight="bold",
            )
            ax.set(xlim=(-0.1, 12.1), xticks=range(0, 13, 2))
            ax.yaxis.set_major_locator(MaxNLocator(5))
            ax.tick_params(length=0, pad=5)
            ax.grid(axis="y", color="#DFE6ED", linewidth=0.7)
            ax.axhline(0, color="#81919D", lw=1)
    fig.text(
        0.014, 0.46, "Cumulative FX response (log points)", rotation=90, va="center"
    )
    fig.text(0.52, 0.076, "Months after shock", ha="center")
    return fig, axes


def save(fig, axes, name, note):
    lines = {}
    for ax in axes.flat:
        handles, names = ax.get_legend_handles_labels()
        lines.update(dict(zip(names, handles, strict=True)))
    fig.legend(
        lines.values(),
        lines.keys(),
        loc="upper left",
        bbox_to_anchor=(0.06, 0.879),
        ncol=5,
        frameon=False,
        fontsize=9.5,
    )
    fig.text(0.07, 0.022, "Positive = depreciation against USD.  " + note, fontsize=9)
    for ext in ["pdf", "png"]:
        fig.savefig(OUT / (name + "." + ext), dpi=220)
    plt.close(fig)


def draw(r, name, title, subtitle, styles, note, bands=False, omit=False):
    fig, axes = canvas(title, subtitle)
    for i, regime in enumerate(["high", "normal"]):
        for j, g in enumerate(GROUPS):
            ax = axes[i, j]
            d = r[(r.group == g) & (r.regime == regime)]
            if omit:
                for case, path in d[d.case.str.startswith("omit_")].groupby("case"):
                    color = {"omit_JP": red, "omit_CH": teal}.get(case, "#A8B8C6")
                    label = {
                        "omit_JP": "Without Japan",
                        "omit_CH": "Without Switzerland",
                    }.get(case, "Other exclusions")
                    ax.plot(
                        path.h,
                        path.response,
                        color=color,
                        label=label,
                        lw=1.65 if color != "#A8B8C6" else 1.1,
                        zorder=3 if label != "Other exclusions" else 2,
                        ls="--" if case == "omit_CH" else "-",
                    )
            for model, case, label, color, style in styles:
                p = d[(d.model == model) & (d.case == case)]
                if p.empty:
                    continue
                if bands:
                    for lev in (90, 68):
                        ax.fill_between(
                            p.h,
                            p[f"lower{lev}"],
                            p[f"upper{lev}"],
                            color=color,
                            alpha=0.12,
                            lw=0,
                        )
                ax.plot(
                    p.h,
                    p.response,
                    label=label,
                    color=color,
                    ls=style,
                    lw=2.15,
                    zorder=4,
                )
    save(fig, axes, name, note)


def main():
    r = pd.read_csv(OUT / "irf.csv").sort_values("h")
    base = [
        ("M4", "baseline", "IMF", blue, "--"),
        ("Alt", "baseline", "Alternative", red, "-"),
    ]
    draw(
        r,
        "sources",
        "Exchange rate responses to global geopolitical risk",
        "Full controls   /   One standard deviation of log GPR   /   Country fixed effects",
        base,
        "Darker 68% and lighter 90% pointwise Driscoll–Kraay intervals.",
        bands=True,
    )
    draw(
        r,
        "matched",
        "Changing sources on common observations",
        "The two common-sample curves use identical country-month rows at each horizon.",
        base
        + [
            ("M4", "matched", "IMF, common", teal, ":"),
            ("Alt", "matched", "Alternative, common", violet, "-."),
        ],
        "Each model uses two lags. Common rows vary by horizon.",
    )
    for m in MODELS:
        d = r[r.model == m]
        draw(
            d,
            "loo_" + m,
            "One country excluded at a time",
            "One standard deviation of log GPR   /   " + labels[m],
            [(m, "baseline", "Baseline", ink, "-")],
            "Exclusion curves show sensitivity, not confidence intervals.",
            omit=True,
        )
        for name, title, opts in [
            ("threshold", "High-risk cutoff", [("q85", "85th"), ("q95", "95th")]),
            ("lags", "Lag length", [("lag1", "One lag"), ("lag3", "Three lags")]),
            (
                "inputs",
                "Input definitions",
                [("July", "July GPR")]
                + ([("last_VIX", "Last VIX close")] if m != "M1" else []),
            ),
        ]:
            styles = [(m, "baseline", "March GPR, 90th, two lags", ink, "-")] + [
                (m, k, label, c, s)
                for (k, label), c, s in zip(opts, [red, teal], ["--", "-."])
            ]
            draw(
                d,
                name + "_" + m,
                title + "   /   " + labels[m],
                "One assumption changed per curve. The response is evaluated within each regime.",
                styles,
                "One SD of log GPR. The baseline uses the mean VIX close where applicable.",
            )


if __name__ == "__main__":
    main()
