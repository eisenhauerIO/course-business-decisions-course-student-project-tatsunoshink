# Figure 3 specification and reproduction

Section 4 of [the notebook](../project.ipynb) gives the estimated equation and an executable example. These notes distinguish the [July 31 manuscript](../references/README.md) from choices needed to implement it.

## From the paper to the estimates

| Issue | Manuscript | Treatment in this project |
|---|---|---|
| Sample | Section 3.1 and Appendix A.1 allow different histories over January 1985 to February 2025. | Estimate G10 and EM10 separately using unweighted, complete country-month observations at each horizon. See [data coverage](data_sources.md). |
| Risk | Figure 1 and Eq. (1) use standardized log GPR. Table 1 illustrates changes around events. | Use the log level, subtract its mean and divide by the sample standard deviation across 482 unique months before merging countries. This gives each month equal weight. |
| Regimes | Page 12 reports 48 high months. Footnote 14 includes all exceedances. | Strictly exceeding the linearly interpolated 90th percentile gives 49 months in both vintages. The original vintage and percentile algorithm remain unknown. |
| Quotation | Appendix A.1 describes the dollar price of domestic currency but also labels the quote LC/USD. Table 1 reports depreciation with a negative sign. | Retain BIS local units per dollar. Measure cumulative changes in 100 times log exchange rates from the month before the news to each horizon. Positive values indicate depreciation. |
| Lag structure | Eq. (1) prints an unlagged control difference repeatedly and omits lagged GPR. | Follow the text on pp. 9-11. Include two lags each of exchange rate changes, GPR levels and the transformed controls. Only current GPR, the indicator and their interaction enter contemporaneously. |

Appendix A.1 lists raw measures without specifying every transformation. The full model uses monthly changes in mean VIX (index points) and the domestic minus US policy spread (percentage points). Monthly changes in 100 times log CPI and industrial production measure inflation and output growth. Differencing inflation again would measure acceleration.

[Panel construction](../scripts/panel.py) preserves missing calendar months before computing shifts. A row requires both exchange rate endpoints and every regressor at its actual date. A longer horizon can therefore change both the outcome and sample composition.

## Estimation and inference

[PanelOLS](../scripts/projections.py) absorbs country effects at each horizon from 0 to 12. Calendar effects would absorb the common GPR series. The lower slope is the GPR coefficient. The high slope adds the interaction coefficient, so its variance includes twice their covariance. The interaction tests whether slopes differ. Crossing the threshold also changes the intercept.

Figure 3 specifies Driscoll-Kraay inference with bandwidth 12. The implementation uses Bartlett weights, a residual degrees-of-freedom correction and two-sided normal critical values for pointwise 68% and 90% intervals. The paper leaves these details open. The bands do not test the entire path jointly.

## Reproducing the results

Use the [project environment](../README.md#installation-and-usage) in a separate checkout. Local testing used Python 3.12. Keep copies of the [baseline](../data/processed/downloads.csv) and [additional](../data/processed/recovery_downloads.csv) manifests. The notebook's full mode runs the ten scripts below. For a command-line rebuild, leave the notebook in default mode and run these commands from the repository root.

```sh
python scripts/download.py
python scripts/availability.py
python scripts/report.py
python scripts/recovery.py
python scripts/estimate.py
python scripts/verify.py
python scripts/robust.py
python scripts/robust_tables.py
python scripts/robust_plots.py
python scripts/check_robust.py
python -m pytest tests -q
ruff check .
ruff format --check .
python -m pytest --nbmake project.ipynb
```

First-time downloads require internet access. Reruns reuse verified files in `data/raw/`. Allow several minutes for estimation and avoid short notebook timeouts. The verification scripts independently recompute estimates and standard errors. The final notebook test reads the rebuilt results.

Compare SHA-256 hashes with the saved manifests. Revisions can change coverage and estimates, so check the narrative before interpreting a new run. Provider availability, rate limits and package versions can also affect reproduction.
