"""Construct lagged monthly series before any complete-case filtering."""

import numpy as np
import pandas as pd


def build_panel(data, codes, calendar, vix_last):
    if len(set(codes)) != 20 or not calendar.equals(
        pd.period_range("1985-01", "2025-02", freq="M")
    ):
        raise ValueError("Expected 20 economies on the complete study calendar")
    common = pd.DataFrame(
        {"vix": data["VIX"]["Global"], "vix_last": vix_last}, index=calendar
    )
    for vintage, suffix in [("202503", ""), ("202507", "_july")]:
        g = data[vintage]["Global"].reindex(calendar)
        if not (g > 0).all():
            raise ValueError("Missing or invalid GPR")
        log = np.log(g)
        z = (log - log.mean()) / log.std(ddof=1)
        high = (z > z.quantile(0.9)).astype(int)
        common["gpr_index" + suffix] = g
        common["gpr" + suffix] = z
        common["high" + suffix] = high
        common["interaction" + suffix] = z * high
    frames = {}
    for i, c in enumerate(codes):
        x = common.copy()
        x["group"] = "G10" if i < 10 else "EM10"
        for field, key in [
            ("fx", "XRU"),
            ("cpi", "CPI"),
            ("ip", "PI"),
            ("rate", "MFS_IR"),
            ("bis_rate", "CBPOL"),
        ]:
            x[field] = data[key][c]
        x["us_rate"] = data["MFS_IR"]["US"]
        x["bis_us_rate"] = data["CBPOL"]["US"]
        x["ecb_rate"] = data["CBPOL"]["XM"]
        if (x[["fx", "cpi", "ip"]] <= 0).any().any():
            raise ValueError(c)
        x["log_fx"] = 100 * np.log(x.fx)
        x["d_fx"] = x.log_fx.diff()
        x["spread"] = x.rate - x.us_rate
        x["d_spread"] = x.spread.diff()
        x["d_vix"] = x.vix.diff()
        x["inflation"] = 100 * np.log(x.cpi).diff()
        x["ip_growth"] = 100 * np.log(x.ip).diff()
        for col in [
            "gpr",
            "gpr_july",
            "d_fx",
            "d_vix",
            "d_spread",
            "inflation",
            "ip_growth",
        ]:
            for lag in (1, 2):
                x[f"{col}_l{lag}"] = x[col].shift(lag)
        for h in range(13):
            x[f"y{h}"] = x.log_fx.shift(-h) - x.log_fx.shift(1)
        frames[c] = x
    result = pd.concat(frames, names=["country", "month"])
    if not result.index.is_unique:
        raise ValueError("Duplicate country-month")
    return result
