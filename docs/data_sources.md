# Data sources and availability

The [July 31 working paper](../references/README.md) covers January 1985 through February 2025. The project uses the public releases retrieved December 13, 2026 Pacific time (December 14 UTC). The [baseline](../data/processed/downloads.csv) and [additional](../data/processed/recovery_downloads.csv) manifests record download URLs, timestamps and checksums.

## Series used in the IMF full model

| Variable | Source and selection |
|---|---|
| Geopolitical risk | Caldara and Iacoviello (2022), [Recent Global GPR](https://www.matteoiacoviello.com/gpr.htm). Select the monthly GPR column in the March 2025 [archive](https://github.com/iacoviel/iacoviel.github.io/tree/master/gpr_archive_files) workbook. July 2025 is the alternative vintage. |
| Exchange rates | [Bank for International Settlements (BIS)](https://data.bis.org/topics/XRU), XRU, monthly nominal bilateral rates, end of period (`M:country:currency:E`), local currency per US dollar. |
| VIX | [Cboe via FRED](https://fred.stlouisfed.org/series/VIXCLS), VIXCLS, daily close in index points. Average available closes without filling holidays. |
| Policy rates | [International Monetary Fund (IMF), MFS Interest Rate](https://data.imf.org/en/Datasets/MFS_IR), monthly monetary policy-related rate, annual percent. Domestic and US rates use the same source. |
| Consumer prices | [IMF CPI](https://data.imf.org/Datasets/CPI), monthly national all-items index. |
| Industrial production | [IMF Production Indexes](https://data.imf.org/en/Datasets/PI), monthly seasonally adjusted industrial production index. |

The [IMF catalogue](https://api.imf.org/external/sdmx/3.0/structure/dataflow/IMF.STA) identifies the following counterparts to former IFS indicators. An IFS flag confirms the series family but cannot establish the authors' vintage. The keys follow the country prefix.

| Former indicator | Flow and version | Key |
|---|---|---|
| FPOLM_PA | MFS_IR 9.0.0 | `MFS166_RT_PT_A_PT.M` |
| PCPI_IX | CPI 5.0.0 | `CPI._T.IX.M` |
| AIP_SA_IX | PI 2.0.0 | `IND.SA_IX.M` |

## What limits the sample?

The [series inventory](../data/processed/series.csv) gives country keys, dates and gaps. [Coverage](../data/processed/coverage.csv) counts available months, while [estimation periods](../outputs/robustness/periods.csv) account for transformations, lags and leads. A gap can interrupt a country's participation or prevent it from entering altogether.

- Both [GPR vintages](../data/processed/vintage_checks.csv) and all 20 exchange rates span the study window. BIS reports earlier German marks in euro equivalents and adjusts for [currency reforms](https://data.bis.org/faq). No additional conversion was applied.
- VIXCLS starts in January 1990. Differencing and lagging delay the first possible full-model observation to April 1990. No earlier proxy was added.
- The IMF policy query lacks Germany and the UK. Japan has gaps. Appendix A mentions commercial supplements, but the authors' Refinitiv and Bloomberg series and dates were unavailable.
- The IMF industrial production query covers 13 economies. [New Zealand's headline CPI](https://www.stats.govt.nz/indicators/consumers-price-index-cpi/) was quarterly during the study period. [Selected monthly prices](https://www.stats.govt.nz/methods/selected-price-indexes-review-2024/) cover only part of the basket. No quarterly data were interpolated.

## Alternative full model

**Monetary policy.** [BIS central bank policy rates](https://data.bis.org/topics/CBPOL) replace both sides of the spread throughout. The US series uses the target midpoint during the estimation period. Germany switches to the euro area rate in January 1999. Omitting the change across the switch prevents a change in institutions from appearing as a rate shock. [Instrument notes](../data/processed/bis_metadata.csv) document changes in national definitions.

**Production.** [OECD Key Short-Term Economic Indicators](https://data-explorer.oecd.org/vis?df%5Bag%5D=OECD.SDD.STES&df%5Bid%5D=DSD_KEI%40DF_KEI&dq=.M.PRVM.IX.BTE..) provides monthly production volume for industry excluding construction, adjusted for seasonality and working days (2015 = 100). This adds Switzerland, Chile and Israel. Coverage and adjustment methods differ from IMF production. For [New Zealand](https://www.stats.govt.nz/information-releases/business-financial-data-september-2026-quarter/), [the Philippines](https://psa.gov.ph/statistics/manufacturing/seasonally-adjusted-production-index/stat-tables), [South Africa](https://www.statssa.gov.za/?PPN=P3041.2&SCH=74364&page_id=1856) and [Thailand](https://www.bot.or.th/content/dam/bot/documents/en/thai-economy/state-of-thai-economy/monthly-report/macro-2026-10-press.pdf#page=4), the national alternatives reviewed measured quarterly sales or individual sectors. None supplied a comparable monthly aggregate for this exercise.

**Australia.** IMF monthly CPI starts in April 2024, after IMF production ends in January 2021. The alternative retains IMF production throughout and uses the [ABS February 2025 monthly CPI indicator](https://www.abs.gov.au/statistics/economy/price-indexes-and-inflation/monthly-consumer-price-index-indicator/feb-2025), Table 1, `648401.xlsx`, series A128478317T. This all-groups index covers eight capital cities from September 2017 and [mixes collection frequencies](https://www.abs.gov.au/statistics/detailed-methodology-information/concepts-sources-methods/consumer-price-index-concepts-sources-and-methods/2025/historical-background-and-evolution-monthly-cpi). It is never spliced onto the complete monthly CPI.

## Access and redistribution

Keep raw downloads local. Cite Caldara and Iacoviello (2022), the GPR site and download date. No general GPR redistribution license was assumed. Cboe marks VIXCLS as copyrighted on FRED. Retrieve directly and obtain appropriate permission before redistributing. [BIS terms](https://www.bis.org/about/legal/permitted-use-statistics) require attribution and prohibit misleading use. Source of the XRU and CBPOL data and compilation notes: Bank for International Settlements. [IMF statistical terms](https://www.imf.org/en/about/copyright-and-terms) require accurate attribution and disclosure of material transformations. Source: International Monetary Fund, CPI, Production Indexes and MFS Interest Rate, linked above. The diagnostic files report coverage and metadata. No proprietary provider observations are distributed.

The local panel contains provider observations and is excluded from Git. Credit OECD and ABS for the alternative series and consult the linked releases before reuse. See the [reproduction guide](methodology.md#reproducing-the-results) to rebuild the panel.
