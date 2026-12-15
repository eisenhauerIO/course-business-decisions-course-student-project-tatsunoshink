"""Cross-check saved local projections with within OLS and monthly score sums."""

from pathlib import Path

import numpy as np
import pandas as pd
from projections import regressors

root = Path("outputs/preliminary")
p = pd.read_csv(
    "data/processed/monthly_panel.csv",
    parse_dates=["month"],
    index_col=["country", "month"],
).sort_index()
s = pd.read_csv(root / "samples.csv")
r = pd.read_csv(root / "irf.csv")
assert len(s) == 130 and len(r) == 260 and s.error.isna().all()
assert (s["rank"] == s.k).all() and s.calendar_gaps.eq(0).all()
assert p.index.is_unique and len(p) == 9640
for _, frame in p.groupby(level=0):
    assert frame.index.get_level_values("month").equals(
        pd.date_range("1985-01", "2025-02", freq="MS")
    )
    np.testing.assert_allclose(frame.y0, frame.d_fx, equal_nan=True)
    np.testing.assert_allclose(
        frame.y12,
        frame.log_fx.shift(-12) - frame.log_fx.shift(),
        atol=1e-10,
        equal_nan=True,
    )
    assert frame.high.sum() == 49
audit = (
    pd.read_csv("data/processed/samples.csv")
    .query("policy=='MFS_IR'")
    .set_index(["group", "h"])
)
for (group, h), rows in s.groupby(["group", "h"]):
    models = rows.set_index("model")
    assert models.loc["M4", "sample_id"] == models.loc["M1_matched", "sample_id"]
    assert models.loc["M4", "n"] == audit.loc[(group, h), "country_months"]
    g = p[p.group == group]
    for m in models.index:
        cols = regressors(m)
        y = f"y{h}"
        sample = g.dropna(subset=[y, *regressors("M4" if m == "M1_matched" else m)])
        assert len(sample) == models.loc[m, "n"]
        z = sample[[y, *cols]]
        z = z - z.groupby(level=0).transform("mean")
        x = z[cols].to_numpy()
        beta = np.linalg.lstsq(x, z[y], rcond=None)[0]
        scores = (
            pd.DataFrame(x * (z[y].to_numpy() - x @ beta)[:, None], index=z.index)
            .groupby(level=1)
            .sum()
            .to_numpy()
        )
        meat = scores.T @ scores
        for lag in range(1, 13):
            cross = scores[lag:].T @ scores[:-lag]
            meat += (1 - lag / 13) * (cross + cross.T)
        bread = np.linalg.inv(x.T @ x)
        cov = (
            bread
            @ meat
            @ bread
            * len(x)
            / (len(x) - len(cols) - sample.index.get_level_values(0).nunique())
        )
        rows_r = r[(r.group == group) & (r.h == h) & (r.model == m)].set_index("regime")
        for label, k in [("normal", 1), ("high", 2)]:
            np.testing.assert_allclose(
                [beta[:k].sum(), np.sqrt(cov[:k, :k].sum())],
                rows_r.loc[label, ["response", "se"]].to_numpy(dtype=float),
                atol=1e-8,
            )
print("Verified all 130 fits and 260 response and standard error pairs.")
