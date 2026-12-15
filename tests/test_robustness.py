"""Check reported design invariants without requiring redistributable raw files."""

from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scripts.projections import response

ROOT = Path("outputs/robustness")


def test_high_contrast_includes_covariance():
    params = pd.Series({"gpr": 1.0, "interaction": -2.0})
    cov = pd.DataFrame([[4, -1], [-1, 2]], columns=params.index, index=params.index)
    r = response(params, cov, "high")
    assert r["response"] == -1 and r["se"] == 2


@pytest.fixture
def samples():
    return pd.read_csv(ROOT / "samples.csv")


def test_composition(samples):
    for _, frame in samples.groupby(["group", "h"]):
        pair = frame[frame.case == "matched"]
        assert len(pair) == 2 and pair.sample_hash.nunique() == 1
        assert pair.high_months.nunique() == 1
        for _, d in frame.groupby("model"):
            baseline = d[d.case == "baseline"].iloc[0]
            omitted = d[d.case.str.startswith("omit_")]
            countries = set(baseline.countries.split())
            assert set(omitted.case.str[5:]) == countries
            assert omitted.n.sum() == baseline.n * (len(countries) - 1)
            for row in omitted.itertuples():
                assert set(row.countries.split()) == countries - {row.case[5:]}
                assert row.cutoff == baseline.cutoff
            assert (
                d[d.case.isin(["q85", "q95", "July", "baseline"])].sample_hash.nunique()
                == 1
            )


def test_intervals_and_paths(samples):
    r = pd.read_csv(ROOT / "irf.csv")
    assert len(r) == 2 * len(samples)
    assert (
        r.groupby(["model", "group", "case", "regime"])
        .h.apply(lambda s: sorted(s) == list(range(13)))
        .all()
    )
    assert (r.lower90 < r.lower68).all() and (r.upper90 > r.upper68).all()
    assert ((r.p_value < 0.1) == ((r.lower90 > 0) | (r.upper90 < 0))).all()
    d = pd.read_csv(ROOT / "decomposition.csv")
    np.testing.assert_allclose(
        d.total, d.restrict_imf + d.switch_sources + d.expand_alt, atol=1e-10
    )
