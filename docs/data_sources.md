# Figure 3 data assessment

## Recovery and estimation update

The subsequent [alternative full model](robustness.md) uses the separate OECD and ABS candidates plus BIS policy rates. The original IMF estimates remain unchanged.

Run `python scripts/recovery.py` to audit additional candidates independently. [Candidate coverage](../data/processed/recovery.csv) and [download provenance](../data/processed/recovery_downloads.csv) refer to the December 13, 2026 Pacific snapshot. No observations from these files enter the [initial estimates](../outputs/preliminary/README.md).

- [OECD Key short-term economic indicators](https://data-explorer.oecd.org/vis?df%5Bag%5D=OECD.SDD.STES&df%5Bid%5D=DSD_KEI%40DF_KEI&dq=.M.PRVM.IX.BTE..) flow 4.0, monthly production volume, industry excluding construction, index 2015, calendar and seasonally adjusted. The original KEI.csv has 19,319 rows including other economies. Within the study window 15 target economies have observations. Among the seven missing IMF series, Switzerland (October 2010), Chile (April 1991) and Israel (January 1990) run continuously to February 2025. NZ, PH, ZA and TH are still absent. Check national industry scope, working-day adjustments, provisional flags, revisions and growth-rate overlaps before any sensitivity exercise. A different index base cancels in log changes only under constant rescaling. Avoid joining two providers in levels.
- [ABS and Stats NZ comparison](cpi_recovery.md). The downloaded ABS 648401.xlsx Data1 column B, series A128478317T, contains 90 valid monthly observations from September 2017 to February 2025. It is the historical indicator, with mixed collection frequencies. Keep separate from official full monthly CPI.
- [IMF IFS access](https://data.imf.org/en/news/accessing%20international%20financial%20statistics). The IMF.STA catalogue used for this audit lists January, February, April and May 2026 PI vintages. No corresponding 2025 PI vintage was identified in that catalogue. Historic observations in a newer release cannot establish the publication vintage. [National production series screening](national_series.md) covers other routes.

The [July 31, 2025 manuscript](../references/README.md), Section 3.1 and Appendix A.1 (PDF page 26), defines the maximum window of January 1985 through February 2025. See [methodology](methodology.md) for the proposed transformations. The public files support a partial replication. Neither group has a single month with all ten economies eligible.

## Reproduce the audit

From the repository root with the project Python 3.12 environment active, run

```sh
python scripts/download.py
python scripts/availability.py
```

The first command reads seven public resources and preserves their bytes under `data/raw/` with UTC timestamps, request URLs and SHA-256 sidecars. The second verifies the cache, downloads any absent inputs, extracts two unchanged Excel files, and writes a local monthly panel and observational diagnostics to `data/processed/`. No regression is fitted by these two commands. Existing raw files without matching provenance fail verification. Use a separate checkout for a fresh vintage and compare manifests before accepting revisions.

Downloaded December 13, 2026 Pacific time (December 14 UTC). [Manifest](../data/processed/downloads.csv) contains exact URLs and checksums. [Schemas](../data/processed/schemas.json) gives column names, dimensions and IMF reference periods. The two wide BIS files use dated columns after Series. [Series audit](../data/processed/series.csv) gives actual identifiers, full first and last valid dates, null rows, window counts, gaps and duplicate counts. No duplicate selected series-date pairs were found. Missing counts include unavailable history and tails. Null rows differ from absent dates. BIS row counts in the series audit span first through last valid month. Empty requested keys mean no series returned. US and XM are comparison series outside the 20 economies.

## Raw files and acquisition filters

| Folder and file under data/raw | Dimensions | Selection and units |
|---|---:|---|
| gpr/gpr_vintages_2025.tar.xz | Two selected workbooks | [Caldara and Iacoviello](https://www.matteoiacoviello.com/gpr.htm), [archive](https://github.com/iacoviel/iacoviel.github.io/tree/master/gpr_archive_files). Monthly Recent global GPR index, columns month and GPR |
| gpr/data_gpr_export_202503.xls | 1,502 × 115 | January 1985 to February 2025 for GPR |
| gpr/data_gpr_export_202507.xls | 1,506 × 115 | January 1985 to June 2025 for GPR |
| exchange_rates/WS_XRU_csv_col.zip | 1,234 × 33,534 | [BIS bulk CSV](https://data.bis.org/bulkdownload), Bilateral exchange rates, monthly M, end of period E, nominal local units per USD |
| vix/VIXCLS.csv | 9,638 × 2 | [Cboe via FRED](https://fred.stlouisfed.org/series/VIXCLS), daily close, index points, NSA, observation_date and VIXCLS |
| policy_rates/MFS_IR.csv | 7,313 × 21 | [IMF MFS Interest Rate](https://data.imf.org/en/Datasets/MFS_IR), monetary policy-related rate, percent per annum, monthly |
| policy_rates/WS_CBPOL_csv_col.zip | 98 × 30,923 | [BIS bulk CSV](https://data.bis.org/bulkdownload), Central bank policy rates, monthly percent per annum, alternative |
| cpi/CPI.csv | 16,221 × 22 | [IMF CPI](https://data.imf.org/Datasets/CPI), monthly all-items CPI level, national reference bases |
| industrial_production/PI.csv | 7,399 × 21 | [IMF Production Indexes](https://data.imf.org/en/Datasets/PI), monthly seasonally adjusted industrial production level, country-specific bases |

**IMF crosswalk.** The [IMF.STA SDMX catalogue](https://api.imf.org/external/sdmx/3.0/structure/dataflow/IMF.STA) and each flow's dimension codelists were checked. The responses all carry IFS_FLAG=True. These are concept matches. A flag does not certify equality with the authors' data vintage or proprietary supplements. Use ISO3 country prefixes in the order listed in the [download script](../scripts/download.py). The manifest requests SDMX CSV 2.0 via the Accept header. Keep all observation dates. Relevant fields include COUNTRY, FREQUENCY, TIME_PERIOD, OBS_VALUE, STATUS and IFS_FLAG.

| Former IFS | Flow version returned | Key after country | Interpretation |
|---|---|---|---|
| FPOLM_PA | MFS_IR 9.0.0 | MFS166_RT_PT_A_PT.M | 18 panel economies plus USA. DEU and GBR absent. Six B status flags retained across AUS, JPN, MEX, NOR and ZAF. |
| PCPI_IX | CPI 5.0.0 | CPI._T.IX.M | National CPI, all items, index. 19 economies. NZL absent. Exclude 3,048 blank observations from coverage. |
| AIP_SA_IX | PI 2.0.0 | IND.SA_IX.M | Industrial production, SA index. 13 economies. Manufacturing alone is a different series. |

## Checks and departures from the manuscript

- **GPR.** Both files have 482 positive observations inside the window. [Vintage comparison](../data/processed/vintage_checks.csv) shows ten revisions from February 2024 through February 2025. The largest absolute difference is 6.2691 points in February 2025. March is the first requested release covering the manuscript endpoint and is used for this audit. July is the manuscript-month comparison. The authors' vintage is unknown. Standardizing monthly log levels over the window and applying a strict exceedance of the linearly interpolated 90th percentile gives the same 49 dates in both files. Page 12 reports 48. No threshold was tuned.
- **FX.** All 20 series have 482 months (9,640 observations). BIS M:country:currency:E uses local currency per USD, so a higher quote means depreciation. The manuscript's negative Table 1 sign remains unresolved. [BIS explains legacy adjustments](https://data.bis.org/faq). M:DE:EUR:E expresses earlier DEM quotes in euro equivalents using the fixed conversion factor. It equals M:XM:EUR:E throughout January 1999 to February 2025. No additional splice or rescaling. Check reform histories particularly for BRL, MXN, PLN and ILS. BIS already reports current units. Across all 20 the largest adjacent-month ratio in either direction was about 1.73, in Brazil. No thousandfold step appeared. This is a continuity check, not an independent reconstruction of each conversion.
- **VIX.** January 2, 1990 through December 10, 2026, with 302 empty values in dated rows and zero duplicate dates. [Daily counts](../data/processed/vix_daily_counts.csv) distinguish recorded dates from valid closes. No weekend or holiday imputation. Mean of available closes and last valid close cover the same 422 study months. Mean is provisional because Appendix A gives no aggregation rule. The first 60 months of the maximum window have no VIXCLS. Two lags of a first difference require three previous levels, making April 1990 the earliest possible shock. No earlier volatility proxy was appended.
- **Policy.** IMF is evaluated alone. Refinitiv and Bloomberg gap fills are unavailable from the manuscript. Reproduction would require licensed access, exact author tickers, rate definitions, dates and source priority. No guesses were used. [BIS instrument notes](../data/processed/bis_metadata.csv) record national changes. All 20 countries and the US have some BIS history. Japan has 116 internal missing BIS months and 40 in IMF. The Philippines has 10 internal BIS gaps. Zero and negative rates are retained. BIS US changes from the effective funds rate to the target midpoint in December 1985. Germany's repo series ends December 1998. A separate CBPOL_ECB scenario explicitly assigns XM from January 1999 to Germany only. XM changes from main refinancing to the deposit facility in September 2024. Both BIS scenarios use BIS for the US too. Neither fills individual IMF gaps.
- **Prices and activity.** Monthly Australian CPI starts April 2024, after its SA industrial production ends in January 2021. NZ lacks both series. Switzerland, Chile, Israel, the Philippines, South Africa and Thailand also lack this SA industrial series. Some available series end before the study endpoint. No quarterly conversion, seasonal adjustment, substitution or interpolation was performed. The current releases include later revisions. Seek author files before treating these omissions as part of the original design.

## Eligible shock dates

[Country coverage](../data/processed/coverage.csv) and [heatmap](../data/processed/coverage.png) count months. [Country intervals](../data/processed/country_samples.csv) preserve disjoint spells. [Group samples](../data/processed/samples.csv) report all 13 horizons. An eligible month below requires at least one economy with all inputs. Sample size is in country-months. A country can enter or exit during a span. These figures describe feasible estimation rows under the stated assumptions, without asserting that they equal the authors' observations.

| Rate source | Group | Economies ever eligible | Impact dates | Impact N | Month 12 dates | Month 12 N |
|---|---|---:|---|---:|---|---:|
| IMF | G10 | 5 | 1990-04 to 2025-02 | 1,434 | 1990-04 to 2024-02 | 1,410 |
| IMF | EM10 | 5 | 1998-04 to 2025-02 | 1,382 | 1998-04 to 2024-02 | 1,370 |
| BIS national | G10 | 7 | 1990-04 to 2025-02 | 2,215 | 1990-04 to 2024-02 | 2,179 |
| BIS with ECB for Germany | G10 | 7 | 1990-04 to 2025-02 | 2,528 | 1990-04 to 2024-02 | 2,480 |
| Either BIS case | EM10 | 5 | 1990-04 to 2025-02 | 1,542 | 1990-04 to 2024-02 | 1,530 |

Reindex to a complete monthly calendar before shifting. Require positive FX at t−1 and t+h, current standardized log GPR and its two lags. Require lags 1 and 2 of monthly changes in 100 times log FX, CPI and IP, the domestic minus US rate spread and VIX. This allows the last usable shock to be one month after the last control level. It prevents future FX beyond February 2025 from extending the sample. Standardization does not affect availability. No contemporaneous controls are required.

The IMF impact panels contain CA, DK, JP, NO, SE and BR, CO, KR, MX, PL respectively. BIS adds DE and GB. The BIS national G10 panel has at most six countries simultaneously. Adding XM raises that maximum to seven. No configuration has ten. An omission of a country with zero rows would mechanically reproduce the same estimates. Resolve coverage or explicitly redefine and label the estimand before leave-one-out work.

## Access and redistribution

Keep raw downloads local. Cite Caldara and Iacoviello (2022), the GPR site and download date. No general GPR redistribution license was assumed. Cboe marks VIXCLS as copyrighted on FRED. Retrieve directly and obtain appropriate permission before redistributing. [BIS terms](https://www.bis.org/about/legal/permitted-use-statistics) require attribution and prohibit misleading use. Source of the XRU and CBPOL data and compilation notes: Bank for International Settlements. [IMF statistical terms](https://www.imf.org/en/about/copyright-and-terms) require accurate attribution and disclosure of material transformations. Source: International Monetary Fund, CPI, Production Indexes and MFS Interest Rate, linked above. The diagnostic files report coverage and metadata. No proprietary provider observations are distributed.
