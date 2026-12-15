"""Prespecified sensitivity checks. Run from the project root."""

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd
from download import countries
from projections import estimate
from scipy.stats import norm

OUT = Path("outputs/robustness")
MODELS = ["M1", "M4", "Alt"]
GROUPS = ["G10", "EM10"]
CASES = ["baseline", "July", "q85", "q95", "lag1", "lag3", "last_VIX"]
CODES = "AU CA CH DK DE GB JP NO NZ SE BR CL CO IL KR MX PH PL ZA TH".split()


def inputs():
    panel = pd.read_csv(
        "data/processed/monthly_panel.csv",
        parse_dates=["month"],
        index_col=["country", "month"],
    ).sort_index()
    dates = pd.date_range("1985-01", "2025-02", freq="MS")
    assert panel.index.equals(pd.MultiIndex.from_product([sorted(CODES), dates]))
    area, month = panel.index.get_level_values(0), panel.index.get_level_values(1)
    kei = pd.read_csv("data/raw/industrial_production/KEI.csv")
    assert kei.ADJUSTMENT.eq("Y").all() and kei.ACTIVITY.eq("BTE").all()
    kei["country"] = kei.REF_AREA.map(dict(zip(countries, CODES, strict=True)))
    kei["month"] = pd.to_datetime(kei.TIME_PERIOD, format="%Y-%m")
    ip = kei.dropna(subset=["country"]).set_index(["country", "month"]).OBS_VALUE
    panel["alt_ip"] = ip.reindex(panel.index).where(area != "AU", panel.ip)
    abs_data = pd.read_excel(
        "data/raw/cpi/648401.xlsx", sheet_name="Data1", header=None
    )
    assert abs_data.iloc[9, 1] == "A128478317T"
    aus = pd.Series(
        abs_data.iloc[10:, 1].to_numpy(float),
        index=pd.to_datetime(abs_data.iloc[10:, 0]),
    )
    panel["alt_cpi"] = panel.cpi.where(area != "AU", month.map(aus))
    panel["alt_rate"] = panel.bis_rate.where(
        ~((area == "DE") & (month >= "1999-01-01")), panel.ecb_rate
    )
    for col in ["ip", "cpi"]:
        v = panel["alt_" + col]
        assert v.dropna().gt(0).all()
        panel["alt_d_" + col] = 100 * np.log(v).groupby(level=0).diff()
    panel["alt_d_spread"] = (
        (panel.alt_rate - panel.bis_us_rate)
        .groupby(level=0)
        .diff()
        .mask((area == "DE") & (month == "1999-01-01"))
    )
    return panel


def design(panel, model, case):
    vintage = "gpr_july" if case == "July" else "gpr"
    q = {"q85": 0.85, "q95": 0.95}.get(case, 0.9)
    lags = {"lag1": 1, "lag3": 3}.get(case, 2)
    z = panel[vintage].unstack(0)
    assert z.nunique(axis=1).eq(1).all()
    threshold = z.iloc[:, 0].quantile(q)
    x = pd.DataFrame({"gpr": panel[vintage]})
    x["high"] = (x.gpr > threshold).astype(int)
    x["interaction"] = x.high * x.gpr
    history = {"gpr": x.gpr, "fx": panel.d_fx}
    if model != "M1":
        history["vix"] = (
            panel.vix_last.groupby(level=0).diff()
            if case == "last_VIX"
            else panel.d_vix
        )
        for name, old in [
            ("spread", "d_spread"),
            ("cpi", "inflation"),
            ("ip", "ip_growth"),
        ]:
            history[name] = panel["alt_d_" + name if model == "Alt" else old]
    for name, values in history.items():
        for lag in range(1, lags + 1):
            x[f"{name}_{lag}"] = values.groupby(level=0).shift(lag)
    return x, dict(
        vintage=vintage,
        quantile=q,
        cutoff=threshold,
        lags=lags,
        global_high=int((z.iloc[:, 0] > threshold).sum()),
    )


def fits(panel):
    baselines = {}
    for model in MODELS:
        for case in CASES:
            if model == "M1" and case == "last_VIX":
                continue
            x, meta = design(panel, model, case)
            if case == "baseline":
                baselines[model] = (x, meta)
            for group in GROUPS:
                valid = (panel.group == group) & x.notna().all(axis=1)
                for h in range(13):
                    y = panel[f"y{h}"]
                    mask = valid & y.notna()
                    yield model, group, h, case, meta, x[mask], y[mask]
                    if case == "baseline":
                        areas = panel.index.get_level_values(0)
                        for c in areas[mask].unique():
                            keep = mask & (areas != c)
                            yield model, group, h, "omit_" + c, meta, x[keep], y[keep]
    for group in GROUPS:
        common = panel.group == group
        for m in MODELS[1:]:
            common &= baselines[m][0].notna().all(axis=1)
        for h in range(13):
            y = panel[f"y{h}"]
            keep = common & y.notna()
            for model in MODELS[1:]:
                x, meta = baselines[model]
                yield model, group, h, "matched", meta, x[keep], y[keep]


def main():
    OUT.mkdir(exist_ok=True, parents=True)
    panel = inputs()
    samples, curves, spells = [], [], []
    for model, group, h, case, meta, x, y in fits(panel):
        key = dict(model=model, group=group, h=h, case=case)
        dates = x.index.get_level_values(1)
        areas = x.index.get_level_values(0)
        row = dict(
            **key,
            **meta,
            n=len(x),
            first=dates.min(),
            last=dates.max(),
            months=dates.nunique(),
            countries=" ".join(areas.unique()),
            high_months=dates[x.high == 1].nunique(),
            high_rows=int(x.high.sum()),
            sample_hash=hashlib.sha256(
                pd.util.hash_pandas_object(x.index).values.tobytes()
            ).hexdigest(),
        )
        if case in ("baseline", "matched"):
            for c, d in x.groupby(level=0):
                t = d.index.get_level_values(1).to_period("M")
                segments = np.split(t, np.flatnonzero(np.diff(t.asi8) != 1) + 1)
                spells.append(
                    dict(
                        **key,
                        country=c,
                        n=len(t),
                        high=int(d.high.sum()),
                        periods=" | ".join(f"{s[0]} to {s[-1]}" for s in segments),
                    )
                )
        for r in estimate(y, x, row):
            curves.append(
                dict(**key, **r, p_value=2 * norm.sf(abs(r["response"] / r["se"])))
            )
        row["interaction_p"] = 2 * norm.sf(
            abs(row["interaction"] / row["interaction_se"])
        )
        samples.append(row)
        if len(samples) % 200 == 0:
            print(len(samples), flush=True)
    for name, records in [("samples", samples), ("irf", curves), ("periods", spells)]:
        pd.DataFrame(records).to_csv(OUT / (name + ".csv"), index=False)
    print(len(samples))


if __name__ == "__main__":
    main()
