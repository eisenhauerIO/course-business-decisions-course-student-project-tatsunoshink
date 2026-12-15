# Four-model comparison

[Reproduction instructions](../../docs/methodology.md#reproducing-the-results) cover all scripts. These files use the original sources before the alternative data exercise.

M1 contains the GPR terms and lagged GPR and exchange rate changes. M2 adds financial controls, M3 adds inflation and M4 adds industrial production growth. Only M4 aims to replicate the full specification.

| File | Contents |
|---|---|
| [Responses](irf.csv) | Both regime slopes, standard errors and intervals by horizon |
| [Comparisons](comparison.csv) | Available and matched samples, including the [A, B and C comparison](../../docs/robustness.md#matched-observations) |
| [Samples](samples.csv) | Membership, high-risk months, row hashes and regression diagnostics |
| [Country counts](country_counts.csv) | Observations by economy, including zero counts |
| [Missing observations](missing.csv) | Missing inputs and losses at lag and lead boundaries |

The figures compare [models](models.png), [full controls](full_controls.png) and [sample and specification changes](decomposition.png).
