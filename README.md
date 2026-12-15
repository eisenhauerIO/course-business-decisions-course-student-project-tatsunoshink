# Exchange Rate Responses to Geopolitical Risk

*A Replication and Robustness Analysis of Cross-Country Evidence*


By Tatsunoshin Kobayashi
## Project Overview and Research Questions

How do currencies respond to rising geopolitical risk (GPR)? This [ECON 481 project](project.ipynb) asks whether public data reproduce Figure 3 of Kodua, Toraman and Zheng (2025), "Exchange Rate Responses to Geopolitical Risk and Trade Policy Uncertainty: Cross-Country Evidence". How much do the results depend on which countries enter the sample and how high risk is defined?

## Key Findings

The following results describe the high-risk regime.

- **Partial replication.** The estimated G10 depreciation peaks after four months, as in the paper. A one-standard-deviation increase in log GPR is associated with 1.95 log points of depreciation in the IMF-based model. Both full models show EM10 appreciation at month two, unlike the paper's muted early response.
- **Country influence.** At month four, the pointwise 90% G10 confidence interval stays above zero after every [single-country exclusion](outputs/robustness/irf.csv). Brazil has the [largest influence](outputs/robustness/influence.csv) on the high-risk EM10 response path in all three models tested. Excluding it moves the alternative model's four-month estimate from -1.56 to -0.07 log points.
- **Matched samples.** In both groups, expanding country and month coverage changes the four-month estimate more than switching data sources on [identical observations](outputs/robustness/decomposition.csv).
- **Threshold sensitivity.** At the 85th, 90th and 95th percentile cutoffs, the IMF-based G10 estimates at month four are 0.89, 1.95 and 2.80 log points. Only the latter two are significant at the 10% level.

## Empirical Methodology

Monthly panel local projections estimate cumulative exchange rate changes over horizons of 0 to 12 months. Rates are local currency per US dollar, so positive values indicate depreciation. Country fixed effects account for persistent differences across economies. An interaction lets the GPR slope differ above the 90th percentile.

Baseline models include two lags of GPR and exchange rate changes. Full models add two lags each of VIX changes, changes in the domestic-US policy rate spread, inflation and industrial production growth. Inference uses Driscoll-Kraay standard errors. Country exclusions and matched samples are the main extensions. The threshold exercise extends the authors' own check in footnote 13.

## Data Sources

The baseline uses Caldara and Iacoviello's March 2025 GPR vintage, BIS end-of-month exchange rates, Cboe VIX via FRED and IMF policy rates, CPI and industrial production. The alternative uses BIS policy rates, OECD production where available and Australia's ABS monthly CPI indicator.

See [data sources and access conditions](docs/data_sources.md) for series identifiers, coverage and redistribution limits.

## Notebook Structure

Sections 1-4 introduce the paper, data and methods. Sections 5-6 present the replication and robustness checks. Sections 7-9 cover identification, conclusions and references. The appendix provides supporting tables.

## Repository Structure

| Location | Purpose |
|---|---|
| [project.ipynb](project.ipynb) | Main report and executable analysis |
| [scripts/](scripts/) and [tests/](tests/) | Data preparation, estimation, figures and numerical checks |
| [data/processed/](data/processed/) | Download manifests, [coverage](data/processed/coverage.csv) and summaries |
| [Preliminary results](outputs/preliminary/README.md) and [robustness results](outputs/robustness/README.md) | Model comparisons, estimates, sample records and figures |
| [docs/](docs/) and [references/](references/) | [Methods](docs/methodology.md), [robustness checks](docs/robustness.md) and manuscript details |

## Installation and Usage

From the repository root, run

```sh
micromamba create -y -f environment.yml
micromamba activate projects-student-template
jupyter lab
```

Open `project.ipynb` and run all cells. The default (`RUN_FULL_REPLICATION = False`) uses saved results offline without refitting regressions.

## Full Empirical Reproduction

In a fresh checkout, set `RUN_FULL_REPLICATION = True`, restart the kernel and run all cells. This downloads missing data and overwrites generated results. See the [reproduction guide](docs/methodology.md#reproducing-the-results) for commands and verification.

## Limitations

The authors' exact estimation rows, data vintage and commercial supplements were unavailable. Missing observations remain missing, so some countries drop out entirely. The estimates describe dynamic conditional associations and cannot establish causal effects.

## References and Acknowledgments

Kodua, N., S. Y. Toraman and J. Zheng (2025). *[Exchange Rate Responses to Geopolitical Risk and Trade Policy Uncertainty: Cross-Country Evidence](references/README.md).* July 31 working paper.
