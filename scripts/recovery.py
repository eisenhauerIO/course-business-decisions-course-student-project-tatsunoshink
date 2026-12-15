"""Measure candidate coverage independently of all estimation samples."""

import pandas as pd
from download import countries, get, raw

files = {
    "industrial_production/KEI.csv": "https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_KEI@DF_KEI,4.0/.M.PRVM.IX.BTE..?startPeriod=1985-01&endPeriod=2025-02&dimensionAtObservation=AllDimensions",
    "cpi/648401.xlsx": "https://www.abs.gov.au/statistics/economy/price-indexes-and-inflation/monthly-consumer-price-index-indicator/feb-2025/648401.xlsx",
}
manifest = []
for name, url in files.items():
    info = get((name, url))
    manifest.append(
        dict(
            name=name,
            url=url,
            sha256=info["sha256"],
            retrieved=info.get("retrieved", info.get("utc")),
        )
    )
pd.DataFrame(manifest).to_csv("data/processed/recovery_downloads.csv", index=False)
kei = pd.read_csv(raw / "industrial_production/KEI.csv")
for col, value in dict(
    FREQ="M",
    MEASURE="PRVM",
    UNIT_MEASURE="IX",
    ACTIVITY="BTE",
    ADJUSTMENT="Y",
    TRANSFORMATION="_Z",
).items():
    assert kei[col].eq(value).all()
price = pd.read_excel(raw / "cpi/648401.xlsx", sheet_name="Data1", header=None)
assert price.iloc[9, 1] == "A128478317T"
calendar = pd.period_range("1985-01", "2025-02", freq="M")
rows = []


def check(country, key, series):
    assert series.index.is_unique
    v = series.reindex(calendar).dropna()
    rows.append(
        dict(
            country=country,
            series=key,
            first=v.first_valid_index(),
            last=v.last_valid_index(),
            months=len(v),
            missing=len(calendar) - len(v),
            internal_gaps=v.index.max().ordinal - v.index.min().ordinal + 1 - len(v)
            if len(v)
            else None,
        )
    )


for country in countries:
    d = kei[kei.REF_AREA == country]
    check(
        country,
        "OECD KEI PRVM IX BTE Y",
        d.set_index(pd.PeriodIndex(d.TIME_PERIOD, freq="M")).OBS_VALUE,
    )
check(
    "AUS",
    "ABS A128478317T",
    pd.Series(
        price.iloc[10:, 1].values,
        index=pd.to_datetime(price.iloc[10:, 0]).dt.to_period("M"),
    ),
)
pd.DataFrame(rows).to_csv("data/processed/recovery.csv", index=False)
