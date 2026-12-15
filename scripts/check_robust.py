"""Independent within regression and calendar HAC cross-check for every fit."""

import numpy as np
import pandas as pd
from robust import OUT, fits, inputs
from scipy.stats import norm


def check():
    ids = ["model", "group", "h", "case"]
    rows = pd.read_csv(OUT / "samples.csv").set_index(ids)
    curves = pd.read_csv(OUT / "irf.csv").set_index(ids + ["regime"])
    assert rows.index.is_unique and curves.index.is_unique
    assert len(curves) == 2 * len(rows)
    assert rows["rank"].eq(rows.k).all() and rows.calendar_gaps.eq(0).all()
    for level in (68, 90):
        for side, sign in [("lower", -1), ("upper", 1)]:
            np.testing.assert_allclose(
                curves[side + str(level)],
                curves.response + sign * norm.ppf(0.5 + level / 200) * curves.se,
                atol=1e-10,
            )
    old = pd.read_csv("outputs/preliminary/irf.csv")
    base = curves.reset_index().query("case=='baseline' and model!='Alt'")
    compare = base.merge(
        old, on=["group", "model", "h", "regime"], validate="one_to_one"
    )
    assert len(compare) == 104
    np.testing.assert_allclose(
        compare[["response_x", "se_x"]], compare[["response_y", "se_y"]], atol=1e-9
    )
    panel = inputs()
    baseline = {}
    errors = []
    for model, group, h, case, meta, x, y in fits(panel):
        k = model, group, h, case
        item = rows.loc[k]
        assert item.n == len(x)
        if case == "baseline":
            baseline[k[:3]] = x
        if case.startswith("omit_"):
            expected = baseline[k[:3]].drop(case[-2:], level=0)
            pd.testing.assert_frame_equal(x, expected)
        if case == "matched":
            both = baseline["M4", group, h].index.intersection(
                baseline["Alt", group, h].index
            )
            assert x.index.equals(both)
        z = x.assign(y=y)
        z = z - z.groupby(level=0).transform("mean")
        a = z.iloc[:, :-1].to_numpy()
        b = np.linalg.lstsq(a, z.y, rcond=None)[0]
        u = z.y.to_numpy() - a @ b
        scores = (
            pd.DataFrame(a * u[:, None], index=x.index)
            .groupby(level=1)
            .sum()
            .to_numpy()
        )
        meat = scores.T @ scores
        for lag in range(1, 13):
            part = scores[lag:].T @ scores[:-lag]
            meat += (1 - lag / 13) * (part + part.T)
        bread = np.linalg.inv(a.T @ a)
        v = (
            bread
            @ meat
            @ bread
            * len(a)
            / (len(a) - len(b) - x.index.get_level_values(0).nunique())
        )
        for label, names in [("normal", ["gpr"]), ("high", ["gpr", "interaction"])]:
            idx = x.columns.get_indexer(names)
            assert (idx >= 0).all()
            r = curves.loc[(*k, label)]
            errors.append(
                [
                    abs(r.response - b[idx].sum()),
                    abs(r.se - np.sqrt(v[np.ix_(idx, idx)].sum())),
                ]
            )
    assert len(errors) == len(curves) and np.max(errors) < 1e-8
    print(
        "Verified",
        len(rows),
        "fits. Max coefficient and SE differences:",
        np.max(errors, axis=0),
    )


if __name__ == "__main__":
    check()
