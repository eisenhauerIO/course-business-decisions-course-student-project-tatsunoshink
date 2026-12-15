"""Monthly local projections with horizon-specific common sample comparisons."""

import hashlib
from statistics import NormalDist

import numpy as np
import pandas as pd
from linearmodels.panel import PanelOLS

MODELS = ["M1", "M2", "M3", "M4", "M1_matched"]


def regressors(model):
    added = {
        "M1": [],
        "M1_matched": [],
        "M2": ["d_vix", "d_spread"],
        "M3": ["d_vix", "d_spread", "inflation"],
        "M4": ["d_vix", "d_spread", "inflation", "ip_growth"],
    }
    return ["gpr", "interaction", "high"] + [
        f"{var}_l{lag}" for var in ["gpr", "d_fx", *added[model]] for lag in (1, 2)
    ]


def response(params, cov, regime):
    names = ["gpr", "interaction"]
    w = np.array([1.0, float(regime == "high")])
    effect = float(w @ params.loc[names].to_numpy())
    variance = float(w @ cov.loc[names, names].to_numpy() @ w)
    if variance <= 0 or not np.isfinite(variance + effect):
        raise ValueError("Invalid response or contrast variance")
    se = np.sqrt(variance)
    result = dict(regime=regime, response=effect, se=se)
    for level in [68, 90]:
        half = NormalDist().inv_cdf(0.5 + level / 200) * se
        result[f"lower{level}"] = effect - half
        result[f"upper{level}"] = effect + half
    return result


def estimate(y, x, diagnostics):
    # Within-country variation determines identification after absorbing country means.
    within = x - x.groupby(level="country").transform("mean")
    scaled = within / within.std().replace(0, 1)
    rank = np.linalg.matrix_rank(scaled)
    dates = x.index.get_level_values("month").unique().sort_values()
    diagnostics.update(
        rank=rank,
        k=x.shape[1],
        condition=np.linalg.cond(scaled),
        calendar_gaps=len(pd.date_range(dates.min(), dates.max(), freq="MS"))
        - len(dates),
    )
    if rank < x.shape[1] or diagnostics["calendar_gaps"]:
        raise ValueError("Rank deficiency or gaps in pooled calendar")
    vif = np.diag(np.linalg.inv(within.corr().to_numpy()))
    diagnostics.update(max_vif=vif.max(), max_vif_term=x.columns[vif.argmax()])
    fit = PanelOLS(y, x, entity_effects=True, time_effects=False).fit(
        cov_type="kernel", kernel="bartlett", bandwidth=12, debiased=True
    )
    if fit.nobs != len(y) or not fit.resids.index.equals(x.index):
        raise ValueError("Estimator changed the sample")
    cov = fit.cov
    diagnostics.update(
        within_r2=fit.rsquared_within,
        interaction=fit.params.interaction,
        interaction_se=fit.std_errors.interaction,
        cov_main_interaction=cov.loc["gpr", "interaction"],
    )
    return [response(fit.params, cov, r) for r in ("normal", "high")]


def run_group(panel, group):
    frame = panel[panel.group == group].sort_index()
    if not frame.index.is_unique or len(frame) != 4820:
        raise ValueError(group)
    results, summary, counts = [], [], []
    for h in range(13):
        y = f"y{h}"
        full = frame.dropna(subset=[y, *regressors("M4")]).index
        for model in MODELS:
            key = dict(group=group, h=h, model=model)
            columns = regressors(model)
            sample = (
                frame.loc[full]
                if model == "M1_matched"
                else frame.dropna(subset=[y, *columns])
            )
            if model in ("M4", "M1_matched") and not sample.index.equals(full):
                raise ValueError("Unmatched observations")
            n = (
                sample.groupby(level="country")
                .size()
                .reindex(
                    frame.index.levels[0].intersection(frame.index.get_level_values(0)),
                    fill_value=0,
                )
            )
            for c, num in n.items():
                counts.append(dict(**key, country=c, n=num))
            dates = sample.index.get_level_values("month")
            diagnostic = dict(
                **key,
                n=len(sample),
                first=dates.min(),
                last=dates.max(),
                countries=" ".join(n[n > 0].index),
                excluded=" ".join(n[n == 0].index),
                economies=(n > 0).sum(),
                high_rows=sample.high.sum(),
                high_months=dates[sample.high == 1].nunique(),
                sample_id=hashlib.sha256(
                    sample.index.to_frame(index=False)
                    .to_csv(index=False, lineterminator="\n")
                    .encode()
                ).hexdigest(),
                error="",
            )
            try:
                for r in estimate(sample[y], sample[columns], diagnostic):
                    results.append(dict(**key, **r))
            except (
                ValueError,
                ArithmeticError,
                np.linalg.LinAlgError,
                RuntimeError,
            ) as exc:
                diagnostic["error"] = str(exc)
            summary.append(diagnostic)
    return results, summary, counts
