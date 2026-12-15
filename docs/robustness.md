# Interpreting the robustness checks

Section 6 of [the notebook](../project.ipynb) presents the findings. The [results archive](../outputs/robustness/README.md) lists the files behind each comparison.

## Which observations enter?

M1 uses the risk terms and lagged GPR and exchange rate changes. M4 adds the IMF-based controls. Alt uses the [alternative sources](data_sources.md#alternative-full-model). The table counts country-month observations and distinct high-risk months at impact and at month 12. Dates refer to the news month.

| Model | Group | Included economies | First at h=0 | N at 0 / 12 | Distinct high months at 0 / 12 |
|---|---|---|---|---:|---:|
| M1 | G10 | AU CA CH DE DK GB JP NO NZ SE | 1985-04 | 4790 / 4670 | 49 / 46 |
| M1 | EM10 | BR CL CO IL KR MX PH PL TH ZA | 1985-04 | 4790 / 4670 | 49 / 46 |
| M4 | G10 | CA DK JP NO SE | 1990-04 | 1434 / 1410 | 47 / 44 |
| M4 | EM10 | BR CO KR MX PL | 1998-04 | 1382 / 1370 | 39 / 36 |
| Alt | G10 | AU CA CH DE DK GB JP NO SE | 1990-04 | 3018 / 2922 | 47 / 44 |
| Alt | EM10 | BR CL CO IL KR MX PL | 1990-04 | 2489 / 2405 | 47 / 44 |

The last possible news dates are February 2025 at impact and February 2024 at month 12. [Country histories](../outputs/robustness/periods.csv) can contain gaps. Australia's 39 impact observations in Alt contain no high-risk months. They can influence the common control coefficients but provide no direct high-risk observations.

## Matched observations

Two comparisons separate changes in sample composition from changes in specification.

1. [Adding controls](../outputs/preliminary/comparison.csv). Compare M1 on all its rows (A) with M1 restricted to M4 rows (B). Then compare B with M4 (C). B minus A measures the change associated with membership and dates. C minus B holds those observations fixed.
2. [Switching sources](../outputs/robustness/decomposition.csv). At each horizon restrict M4 and Alt to their common rows, switch sources there, then expand Alt to its available sample. All M4 rows survive the intersection. The [full-sample responses](../outputs/robustness/sources.png) combine both changes. The decomposition depends on this order and cannot isolate individual providers.

Neither comparison is a statistical test of the difference between estimates.

## Country influence

Remove one participating economy at a time. Keep all remaining baseline rows at each horizon, the GPR scale, cutoff and [estimation method](methodology.md) fixed. Refit all coefficients and the covariance matrix. Countries without observations have no measurable influence in that model.

The [influence table](../outputs/robustness/influence.csv) ranks exclusions by the largest absolute change from baseline over horizons 0-12 within each model, group and regime. The signed peak retains the sign of the largest absolute response. The mean absolute response over months 9-12 summarizes persistence. The last significant horizon is a pointwise result, not a duration estimate. Sign reversals can occur close to zero. Exclusion curves are not confidence bands.

## Other sensitivity checks

Each [scenario](../outputs/robustness/sensitivity.csv) changes one baseline choice.

- Recompute standardization and the cutoff with the July GPR vintage over the same window.
- Replace the 90th percentile with the 85th or 95th. This extends the authors' 75th and 95th percentile checks (p. 12, footnote 13).
- Change all lag blocks from two to one or three months. This can change eligible rows near gaps and sample boundaries.
- In full models, use the last valid VIX close instead of the monthly mean before differencing.

The [sample records](../outputs/robustness/samples.csv) distinguish global high-risk months, eligible high-risk months and high-risk country-months. Multiple currencies observed in a month share the same news.
