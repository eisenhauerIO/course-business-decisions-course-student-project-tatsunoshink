"""Inventory raw observations and count eligible shock dates without fitting models."""

import csv
import io
import json
import re
import tarfile
import zipfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from download import countries, get, raw, urls
from panel import build_panel

out = Path("data/processed")
out.mkdir(exist_ok=True)
codes = "AU CA CH DK DE GB JP NO NZ SE BR CL CO IL KR MX PH PL ZA TH".split()
mapping = dict(zip(countries + ["USA"], codes + ["US"], strict=True))
calendar = pd.period_range("1985-01", "2025-02", freq="M")
inventory = []
schemas = {}
data = {}
manifest = [get(item) for item in urls.items()]
pd.DataFrame(manifest).to_csv(out / "downloads.csv", index=False)


def record(kind, area, key, s):
    if area in data.get(kind, {}):
        raise ValueError(f"Multiple series for {kind} {area}")
    s = s.sort_index()
    dup = s.index.duplicated().sum()
    if dup:
        raise ValueError((key, dup))
    clean = s.dropna()
    frame = s.reindex(calendar)
    data.setdefault(kind, {})[area] = frame
    valid = frame.dropna()
    inventory.append(
        dict(
            variable=kind,
            area=area,
            key=key,
            first=clean.first_valid_index(),
            last=clean.last_valid_index(),
            reported_rows=len(s),
            null_rows=s.isna().sum(),
            duplicates=dup,
            first_in_window=valid.first_valid_index(),
            last_in_window=valid.last_valid_index(),
            available=len(valid),
            missing=frame.isna().sum(),
            internal_gaps=len(frame.loc[valid.index.min() : valid.index.max()])
            - len(valid)
            if len(valid)
            else None,
        )
    )


def schema(name, rows, cols):
    schemas[name] = dict(rows=rows, columns=len(cols), fields=list(cols))


with tarfile.open(raw / "gpr/gpr_vintages_2025.tar.xz") as t:
    for month in ["202503", "202507"]:
        name = f"data_gpr_export_{month}.xls"
        content = t.extractfile(name).read()
        path = raw / "gpr" / name
        if not path.exists():
            path.write_bytes(content)
        if path.read_bytes() != content:
            raise ValueError(name)
        df = pd.read_excel(io.BytesIO(content))
        schema(name, len(df), df.columns)
        record(month, "Global", "GPR", df.set_index(df.month.dt.to_period("M")).GPR)
a, b = [data[m]["Global"] for m in ["202503", "202507"]]


def high(v):
    log = np.log(v.where(v > 0))
    z = (log - log.mean()) / log.std()
    return z > z.quantile(0.90)


pd.DataFrame({"revised": a.ne(b), "regime_changed": high(a).ne(high(b))}).to_csv(
    out / "vintage_checks.csv"
)
print(
    "GPR common, changed, max absolute revision, high months",
    (a * b).count(),
    (a != b).sum(),
    (a - b).abs().max(),
    [high(v).sum() for v in (a, b)],
)

metadata = []
for folder, flow in [("exchange_rates", "XRU"), ("policy_rates", "CBPOL")]:
    name = f"WS_{flow}_csv_col.zip"
    with zipfile.ZipFile(raw / folder / name) as z:
        reader = csv.reader(io.TextIOWrapper(z.open(z.namelist()[0]), encoding="utf8"))
        header = next(reader)
        split = header.index("Series") + 1
        pos = [i for i, col in enumerate(header) if re.fullmatch(r"\d{4}-\d{2}", col)]
        dates = pd.PeriodIndex([header[i] for i in pos], freq="M")
        for count, row in enumerate(reader, 1):
            if row[0] != "M" or row[2] not in codes + ["XM", "US"]:
                continue
            if flow == "XRU" and row[6] != "E":
                continue
            info = dict(zip(header[:split], row[:split], strict=True))
            if flow == "XRU" and (
                info["UNIT_MULT"] != "0"
                or info["Collection"] != "End of period"
                or "against USD" not in info["TITLE"]
            ):
                raise ValueError(info)
            metadata.append(info)
            s = pd.Series(
                [float(row[i]) if row[i] else np.nan for i in pos], index=dates
            )
            record(
                flow,
                row[2],
                info["Series"],
                s.loc[s.first_valid_index() : s.last_valid_index()],
            )
        schema(name, count, header[:split])
        schemas[name].update(
            columns=len(header),
            date_columns=len(header) - split,
            monthly_columns=len(pos),
            date_header="Mixed frequencies after Series",
        )
pd.DataFrame(metadata).to_csv(out / "bis_metadata.csv", index=False)
fx = data["XRU"]
print("DE-XM max since euro", (fx["DE"] - fx["XM"]).loc["1999-01":].abs().max())
print(
    "Largest FX monthly factor by country",
    {c: round(np.exp(np.log(fx[c]).diff().abs().max()), 2) for c in codes},
)

v = pd.read_csv(raw / "vix/VIXCLS.csv", parse_dates=["observation_date"])
schema("VIXCLS.csv", len(v), v.columns)
daily = v.set_index("observation_date").VIXCLS.sort_index()
assert daily.index.is_unique
print("VIX", daily.first_valid_index(), daily.last_valid_index(), daily.isna().sum())
monthly = daily.groupby(daily.index.to_period("M")).agg(
    ["mean", "last", "size", "count"]
)
monthly[["size", "count"]].to_csv(out / "vix_daily_counts.csv")
assert monthly["mean"].notna().equals(monthly["last"].notna())
record("VIX", "Global", "VIXCLS monthly mean", monthly["mean"])

for folder, flow in [
    ("policy_rates", "MFS_IR"),
    ("industrial_production", "PI"),
    ("cpi", "CPI"),
]:
    df = pd.read_csv(raw / folder / (flow + ".csv"))
    schema(flow + ".csv", len(df), df.columns)
    assert df.IFS_FLAG.all() and df.FREQUENCY.eq("M").all()
    assert df.SCALE.eq(0).all()
    if flow == "CPI":
        assert (
            df.INDEX_TYPE.eq("CPI").all()
            and df.COICOP_1999.eq("_T").all()
            and df.TYPE_OF_TRANSFORMATION.eq("IX").all()
        )
    elif flow == "PI":
        assert (
            df.PRODUCTION_INDEX.eq("IND").all()
            and df.TYPE_OF_TRANSFORMATION.eq("SA_IX").all()
        )
    else:
        assert df.INDICATOR.eq("MFS166_RT_PT_A_PT").all()
    df.index = pd.PeriodIndex(df.TIME_PERIOD.str.replace("-M", "-"), freq="M")
    for iso, area in mapping.items():
        if area == "US" and flow != "MFS_IR":
            continue
        sub = df[df.COUNTRY == iso]
        key = urls[folder + "/" + flow + ".csv"].split("/")[-1].split(".", 1)[1]
        record(flow, area, iso + "." + key, sub.OBS_VALUE)
        schemas[flow + ".csv"].setdefault("reference_periods", {})[area] = (
            sub.REFERENCE_PERIOD.dropna().unique().tolist()
            if "REFERENCE_PERIOD" in df
            else []
        )
(out / "schemas.json").write_text(json.dumps(schemas, indent=2))
build_panel(data, codes, calendar, monthly["last"]).to_csv(out / "monthly_panel.csv")
inv = pd.DataFrame(inventory)
inv.to_csv(out / "series.csv", index=False)
coverage = inv.pivot(index="area", columns="variable", values="available").reindex(
    codes
)[["XRU", "MFS_IR", "CBPOL", "CPI", "PI"]]
coverage["GPR"] = a.count()
coverage["VIX"] = data["VIX"]["Global"].count()


def lagged(s):
    return s.shift(1).notna() & s.shift(2).notna()


def logs(s):
    return 100 * np.log(s.where(s > 0))


def stats(mask):
    dates = mask.index[mask]
    starts = mask.index[mask & ~mask.shift(1, fill_value=False)]
    ends = mask.index[mask & ~mask.shift(-1, fill_value=False)]
    return dict(
        intervals=" | ".join(f"{x} to {y}" for x, y in zip(starts, ends, strict=True)),
        first=dates.min() if len(dates) else None,
        last=dates.max() if len(dates) else None,
        months=len(dates),
    )


samples = []
by_country = []
for policy in ["MFS_IR", "CBPOL", "CBPOL_ECB"]:
    rates = data[policy.removesuffix("_ECB")]
    for group, areas in [("G10", codes[:10]), ("EM10", codes[10:])]:
        masks = {}
        for c in areas:
            rate = rates[c]
            if policy == "CBPOL_ECB" and c == "DE":
                rate = rate.where(calendar < "1999-01", rates["XM"])
            e = logs(fx[c])
            ok = logs(a).notna() & lagged(logs(a))
            for w in [
                e.diff(),
                logs(data["PI"][c]).diff(),
                logs(data["CPI"][c]).diff(),
                (rate - rates["US"]).diff(),
                data["VIX"]["Global"].diff(),
            ]:
                ok &= lagged(w)
            masks[c] = ok & e.shift(1).notna()
        for h in range(13):
            eligible = pd.DataFrame(
                {c: masks[c] & logs(fx[c]).shift(-h).notna() for c in areas}
            )
            for c in areas:
                by_country.append(
                    dict(policy=policy, group=group, h=h, area=c, **stats(eligible[c]))
                )
                if h == 0:
                    coverage.loc[c, policy + " h0"] = eligible[c].sum()
            n = eligible.sum(axis=1)
            samples.append(
                dict(
                    policy=policy,
                    group=group,
                    h=h,
                    **stats(n > 0),
                    country_months=n.sum(),
                    economies=eligible.any().sum(),
                    all_ten_months=(n == 10).sum(),
                    at_least_two=(n >= 2).sum(),
                    max_concurrent=n.max(),
                    months_with_high_gpr=((n > 0) & high(a)).sum(),
                )
            )
summary = pd.DataFrame(samples)
summary.to_csv(out / "samples.csv", index=False)
pd.DataFrame(by_country).to_csv(out / "country_samples.csv", index=False)
coverage = coverage.astype(int)
coverage.to_csv(out / "coverage.csv")
print(coverage.to_string(), summary.query("h in [0,12]").to_string(index=False))
fig, ax = plt.subplots(figsize=(11, 8), layout="constrained")
ax.imshow(coverage, cmap="Blues", vmin=0, vmax=len(calendar), aspect="auto")
for (i, j), value in np.ndenumerate(coverage.values):
    ax.text(
        j,
        i,
        str(value),
        ha="center",
        va="center",
        color="white" if value > 270 else "#162b45",
    )
ax.set_xticks(
    range(len(coverage.columns)),
    [
        "FX",
        "IMF rate",
        "BIS rate",
        "CPI",
        "SA IP",
        "GPR",
        "VIX",
        "IMF",
        "BIS",
        "BIS + ECB",
    ],
)
ax.xaxis.tick_top()
ax.set_yticks(range(20), countries)
ax.axhline(9.5, color="black")
ax.axvline(6.5, color="black")
ax.set_title(
    "Available months, Jan 1985 to Feb 2025     |     Eligible shock months at h = 0",
    pad=18,
)
ax.set_xlabel(
    "G10 above the line, EM10 below. Rightmost columns vary the policy rate source.\nSources: Caldara & Iacoviello, BIS, IMF, Cboe via FRED. Counts by the student project."
)
fig.savefig(out / "coverage.png", dpi=160)
