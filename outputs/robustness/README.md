# Replication and sensitivity archive

See the [comparison definitions](../../docs/robustness.md) and [reproduction instructions](../../docs/methodology.md#reproducing-the-results). Join estimates to sample records by model, group, case and horizon (`h`). Omission labels use two-letter country codes.

- [samples.csv](samples.csv) has one row per fit with observations, countries, shock dates, high-month support, diagnostics and interaction tests. [periods.csv](periods.csv) reports baseline and matched country spells. For omissions remove the named country from the corresponding baseline spells.
- [irf.csv](irf.csv) contains the two within-regime slopes with standard errors, two-sided pointwise p-values and bands.
- [influence.csv](influence.csv) reports 46 omissions in both regimes. [sensitivity.csv](sensitivity.csv) summarizes the other paths. [decomposition.csv](decomposition.csv) reports the three additive steps from IMF to Alt.
- [Source comparison](sources.pdf) and [matched samples](matched.pdf).

| Model | Country exclusion | Thresholds | Lags | Vintage and VIX |
|---|---|---|---|---|
| M1 | [PDF](loo_M1.pdf) | [PDF](threshold_M1.pdf) | [PDF](lags_M1.pdf) | [PDF](inputs_M1.pdf) |
| IMF M4 | [PDF](loo_M4.pdf) | [PDF](threshold_M4.pdf) | [PDF](lags_M4.pdf) | [PDF](inputs_M4.pdf) |
| Alt | [PDF](loo_Alt.pdf) | [PDF](threshold_Alt.pdf) | [PDF](lags_Alt.pdf) | [PDF](inputs_Alt.pdf) |
