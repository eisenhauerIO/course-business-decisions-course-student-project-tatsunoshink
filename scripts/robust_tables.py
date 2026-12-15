"""Summaries use signed responses, with no smoothing or sign reversal."""

import numpy as np
import pandas as pd
from robust import OUT


def path_stats(d):
    b = d.response.to_numpy()
    significant = (d.p_value < 0.1).to_numpy()
    peak = int(abs(b).argmax())
    return dict(
        peak_h=peak,
        signed_peak=b[peak],
        peak_magnitude=abs(b[peak]),
        impact=b[0],
        month4=b[4],
        month12=b[12],
        positive_horizons=(b > 0).sum(),
        significant90=significant.sum(),
        last_significant90=np.where(significant)[0][-1] if significant.any() else -1,
        late_mean=b[9:].mean(),
        late_absolute=abs(b[9:]).mean(),
    )


def summarize():
    r = pd.read_csv(OUT / "irf.csv").sort_values("h")
    keys = ["group", "model", "regime"]
    ref = r[r.case == "baseline"].set_index(keys + ["h"]).response.sort_index()
    summaries = []
    for (group, model, regime, case), d in r.groupby(keys + ["case"]):
        b = ref.loc[(group, model, regime)].sort_index().to_numpy()
        z = d.response.to_numpy()
        diff = z - b
        assert d.h.tolist() == list(range(13))
        row = dict(
            group=group,
            model=model,
            regime=regime,
            case=case,
            **path_stats(d),
            max_abs_deviation=abs(diff).max(),
            deviation_h=abs(diff).argmax(),
            peak_magnitude_change=abs(z).max() - abs(b).max(),
            sign_flips=(z * b < 0).sum(),
            flip_horizons=" ".join(map(str, np.where(z * b < 0)[0])),
            late_absolute_change=abs(z[9:]).mean() - abs(b[9:]).mean(),
            change_h12=diff[-1],
        )
        summaries.append(row)
    stats = pd.DataFrame(summaries)
    loo = stats[stats.case.str.startswith("omit_")].copy()
    loo["excluded"] = loo.case.str[-2:]
    loo["rank_by_deviation"] = loo.groupby(keys).max_abs_deviation.rank(
        ascending=False, method="min"
    )
    loo.sort_values(keys + ["rank_by_deviation"]).to_csv(
        OUT / "influence.csv", index=False
    )
    stats[~stats.case.str.startswith("omit_")].to_csv(
        OUT / "sensitivity.csv", index=False
    )
    z = r[(r.model != "M1") & r.case.isin(["baseline", "matched"])].copy()
    z["label"] = z.model + "_" + z.case
    wide = z.pivot(index=["group", "regime", "h"], columns="label", values="response")
    wide["restrict_imf"] = wide.M4_matched - wide.M4_baseline
    wide["switch_sources"] = wide.Alt_matched - wide.M4_matched
    wide["expand_alt"] = wide.Alt_baseline - wide.Alt_matched
    wide["total"] = wide.Alt_baseline - wide.M4_baseline
    np.testing.assert_allclose(
        wide.total,
        wide.restrict_imf + wide.switch_sources + wide.expand_alt,
        atol=1e-10,
    )
    wide.to_csv(OUT / "decomposition.csv")


if __name__ == "__main__":
    summarize()
