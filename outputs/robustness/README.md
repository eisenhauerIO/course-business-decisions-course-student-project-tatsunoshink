# Replication and sensitivity archive

Read the [results](../../docs/robustness.md) and [identification assessment](../../docs/identification.md). These files supplement the original [preliminary estimates](../preliminary/README.md).

## Reproduction

Use the project environment at the repository root. For a clean checkout first run the preliminary workflow and then the commands below. The recovery step requires network access on first use. Source files remain local. Check both manifests against the study snapshot before attributing differences to code.

```sh
python scripts/recovery.py
python scripts/robust.py
python scripts/robust_tables.py
python scripts/robust_plots.py
python scripts/check_robust.py
python -m pytest tests -q
```

The first three models here are M1, IMF M4 and alternative M4 (Alt). The data inputs are the local monthly panel, OECD KEI and ABS 648401. No estimator uses the July vintage outside the July case. Baseline means March, 90th percentile, two lags and mean VIX where relevant. Omission codes use the two-letter country keys in the panel.

- [samples.csv](samples.csv) has one row per fit with observations, countries, shock dates, high-month support, diagnostics and interaction tests. [periods.csv](periods.csv) reports baseline and matched country spells. For omissions remove the named country from the corresponding baseline spells.
- [irf.csv](irf.csv) contains the two within-regime slopes with standard errors, two-sided pointwise p-values and bands. Join to samples on model, group, case and h.
- [influence.csv](influence.csv) reports 46 omissions in both regimes. [sensitivity.csv](sensitivity.csv) summarizes the other paths. [decomposition.csv](decomposition.csv) reports the three additive steps from IMF to Alt.
- [Source comparison](sources.pdf) and [matched samples](matched.pdf). The plotting script also generates PNG copies. Only the PNGs used in the report and documentation are included here.

| Model | Country exclusion | Thresholds | Lags | Vintage and VIX |
|---|---|---|---|---|
| M1 | [PDF](loo_M1.pdf) | [PDF](threshold_M1.pdf) | [PDF](lags_M1.pdf) | [PDF](inputs_M1.pdf) |
| IMF M4 | [PDF](loo_M4.pdf) | [PDF](threshold_M4.pdf) | [PDF](lags_M4.pdf) | [PDF](inputs_M4.pdf) |
| Alt | [PDF](loo_Alt.pdf) | [PDF](threshold_Alt.pdf) | [PDF](lags_Alt.pdf) | [PDF](inputs_Alt.pdf) |

The numerical audit recomputes within slopes and monthly score covariances independently from PanelOLS. The 1,170 estimates cover 520 baseline and one-factor fits, 598 omission fits and 52 common-sample fits. Raw data and the example notebook are outside this results archive.
