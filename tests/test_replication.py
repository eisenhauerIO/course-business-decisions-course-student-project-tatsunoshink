"""Audit the submitted snapshot without raw or licensed inputs."""

import numpy as np
import pandas as pd
from scipy.stats import norm

from scripts.projections import regressors
from scripts.report import OUT


def test_full_specification():
    variables = ["gpr", "d_fx", "d_vix", "d_spread", "inflation", "ip_growth"]
    expected = [f"{name}_l{lag}" for name in variables for lag in (1, 2)]
    assert regressors("M4") == ["gpr", "interaction", "high", *expected]
    assert regressors("M1") == regressors("M4")[:7]


def test_all_contrasts_and_normal_inference():
    keys = ["model", "case", "group", "h"]
    ledger = pd.read_csv(OUT / "samples.csv").set_index(keys).sort_index()
    paths = pd.read_csv(OUT / "irf.csv")
    normal, high = [
        paths[paths.regime == label].set_index(keys).sort_index()
        for label in ("normal", "high")
    ]
    assert high.index.equals(ledger.index) and normal.index.equals(ledger.index)
    np.testing.assert_allclose(
        high.response, normal.response + ledger.interaction, atol=1e-10
    )
    np.testing.assert_allclose(
        high.se**2,
        normal.se**2 + ledger.interaction_se**2 + 2 * ledger.cov_main_interaction,
        atol=1e-10,
    )
    for df in (normal, high):
        np.testing.assert_allclose(
            df.p_value, 2 * norm.sf(abs(df.response / df.se)), atol=1e-10
        )
        for level in [68, 90]:
            w = norm.ppf(0.5 + level / 200) * df.se
            np.testing.assert_allclose(df[f"lower{level}"], df.response - w, atol=1e-10)
            np.testing.assert_allclose(df[f"upper{level}"], df.response + w, atol=1e-10)
    np.testing.assert_allclose(
        ledger.interaction_p,
        2 * norm.sf(abs(ledger.interaction / ledger.interaction_se)),
        atol=1e-10,
    )


def test_sample_comparison():
    audit = pd.read_csv("outputs/preliminary/samples.csv")
    hashes = audit.pivot(index=["group", "h"], columns="model", values="sample_id")
    assert hashes.M4.equals(hashes.M1_matched)
    table = pd.read_csv("outputs/preliminary/comparison.csv")
    ref = pd.read_csv("outputs/preliminary/irf.csv").pivot(
        index=["group", "h", "regime"], columns="model", values="response"
    )
    for m in ["M1", "M1_matched", "M2", "M3", "M4"]:
        np.testing.assert_allclose(
            table.set_index(["group", "h", "regime"])[m].sort_index(),
            ref[m].sort_index(),
        )
