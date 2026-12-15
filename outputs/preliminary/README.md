# Preliminary monthly local projections

From the repository root with the project environment active, run

```sh
python scripts/download.py
python scripts/availability.py
python scripts/estimate.py
python scripts/verify.py
```

The second step builds `data/processed/monthly_panel.csv` locally. Its 20 economies and 482 months include missing observations. The file is excluded from Git because it contains provider data. See the [data audit](../../docs/data_sources.md) and [paper specification](../../docs/methodology.md). The proposed monthly transformations are provisional. No recovered alternative is part of these fits.

- Use March 2025 Recent GPR. Standardize log levels once across unique months with sample SD. Strictly exceed the linearly interpolated 90th percentile for 49 high months, one more than reported. July is retained separately. No restandardization after filtering.
- Fit separate unweighted country fixed effects regressions at horizons 0 through 12 with no time effects. Time effects would absorb the common shock. The response is 100 times the difference between log local units per USD at t+h and t−1. Positive means depreciation. Results are log points, approximately percent for small changes.
- M1 includes current GPR, high indicator and their interaction, plus two lags of GPR and FX log changes. M2 adds lags 1 and 2 of changes in monthly mean VIX and the IMF domestic minus US policy spread. M3 adds two lags of monthly CPI log growth. M4 adds two lags of monthly SA industrial production log growth. Both growth measures are multiplied by 100. Lagged controls allow contemporaneous adjustment to the shock. M1–M3 are modified specifications. M4 is the closest feasible replication with incomplete membership and no commercial rate fills.
- The normal response is the GPR slope. The high response adds the interaction slope, including twice the covariance in the variance. Driscoll–Kraay inference uses Bartlett weights through 12 months, debiased residual degrees of freedom including absorbed effects and pointwise normal 68% and 90% intervals. No simultaneous bands or difference tests.
- [Sample diagnostics](samples.csv) contain row hashes, group membership, excluded countries, high-regime support, within rank, standardized condition numbers, maximum variance inflation factors and errors. [Country counts](country_counts.csv) include zeros. [Missing cells](missing.csv) include lag and lead boundaries. A pooled month gap triggers an error to avoid treating nonadjacent months as consecutive for inference.
- [IRFs](irf.csv) contain both regimes and intervals. [Comparisons](comparison.csv) separate the change from M1 on available rows (A) to M1 on M4 rows (B) from adding controls on identical rows (C minus B). B minus A reflects country and calendar composition together. Neither difference identifies a causal effect of sample selection. Other model comparisons may change both rows and controls.
- [Verification](../../scripts/verify.py) independently demeans each design, estimates slopes by least squares, aggregates residual scores by calendar month and recomputes the Bartlett covariance. It checks all contrasts, matched row hashes and agreement with the earlier availability assessment.

## Reading the first results

M4 uses CA, DK, JP, NO and SE in G10 and BR, CO, KR, MX and PL in EM10. Other countries contribute no observations. Even participating countries have different histories. For example, Japan has two distinct impact spells separated by missing rates. Australia's M3 participation ends before longer horizons become feasible.

G10 high-regime M4 peaks at month 4 at 1.95 log points. EM10 at month 12 changes from −0.46 in A to 1.66 in B and 1.54 in C. Its M4 90% interval includes zero. The point estimate reversal is mostly associated with sample selection. It does not establish significance of the difference. The largest within VIF is 6.85 on the interaction. Correlated nonlinear regressors can inflate uncertainty even with full rank.
