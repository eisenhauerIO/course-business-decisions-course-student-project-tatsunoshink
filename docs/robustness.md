# Figure 3 replication and robustness results

The [July 31 manuscript](../references/README.md) reports a high-risk G10 depreciation peaking at month four and limited early EM10 responses. These estimates reproduce the G10 timing under the baseline cutoff. Early EM10 appreciation and incomplete samples limit agreement. See [identification](identification.md) for why these are conditional associations.

## Design and denominators

The dependent variable is 100 times the log change in local currency per USD from month t−1 to t+h. Positive means depreciation. All results refer to a one-SD increase in log GPR within a regime. March 2025 GPR is standardized once using sample SD over 482 unique months, January 1985 to February 2025. The baseline indicator strictly exceeds the linear 90th percentile (49 months, manuscript 48). Every horizon uses country effects and no time effects, current standardized GPR, the indicator and their interaction, and two lags each of GPR and monthly FX log changes. The two full models also include two lags each of changes in mean VIX and domestic minus US policy spread, monthly log CPI inflation and log IP growth. See [measurement decisions](methodology.md).

M1 is a modified parsimonious benchmark. M4 is the closest IMF-based replication. Alt is a separate coverage exercise. No provider was chosen by estimated sign or fit. All counts below use the available sample. Dates are shock months, not outcome dates. Endpoints do not imply a balanced panel.

| Model | Group | Included economies | First at h=0 | N at 0 / 12 | Distinct high months at 0 / 12 |
|---|---|---|---|---:|---:|
| M1 | G10 | AU CA CH DE DK GB JP NO NZ SE | 1985-04 | 4790 / 4670 | 49 / 46 |
| M1 | EM10 | BR CL CO IL KR MX PH PL TH ZA | 1985-04 | 4790 / 4670 | 49 / 46 |
| M4 | G10 | CA DK JP NO SE | 1990-04 | 1434 / 1410 | 47 / 44 |
| M4 | EM10 | BR CO KR MX PL | 1998-04 | 1382 / 1370 | 39 / 36 |
| Alt | G10 | AU CA CH DE DK GB JP NO SE | 1990-04 | 3018 / 2922 | 47 / 44 |
| Alt | EM10 | BR CL CO IL KR MX PL | 1990-04 | 2489 / 2405 | 47 / 44 |

Last dates are February 2025 and February 2024 at h=0 and h=12. [Country spells](../outputs/robustness/periods.csv) show interruptions. Australia enters Alt for 39 dates from December 2017 to February 2021 with zero high months. It can affect shared controls, yet supplies no direct high-month observations. NZ, PH, TH and ZA have zero Alt observations. [Source audit](data_sources.md) documents remaining gaps.

### Substitutions in Alt

- Replace IMF policy rates for both sides of the spread with BIS policy series, including the US target midpoint. Instruments and transition dates differ. Germany uses its BIS domestic rate until December 1998 and BIS euro area policy rate from January 1999. Suppress the change spanning the handover so the institutional switch cannot generate a measured tightening. With two lags this removes February and March 1999.
- Use [OECD KEI](data_sources.md) monthly industry excluding construction throughout its available history, including calendar and seasonal adjustment. No within-country gap fills. For Australia only, OECD has no matching series. Retain IMF SA IP for its entire history to evaluate the [ABS monthly indicator](cpi_recovery.md), series A128478317T, throughout its own history. It mixes collection frequencies. No interpolation, headline splice or substitution of manufacturing alone. All other CPI series remain IMF. The Australian change cannot be identified on common rows because IMF CPI and IP do not overlap there.

## Magnitudes and uncertainty

Use Bartlett Driscoll–Kraay covariance with bandwidth 12 and residual degrees-of-freedom correction. The high slope sums main and interaction coefficients. Its variance adds both variances and twice the covariance. The two-sided normal tests and 68% and 90% bands are pointwise. Here significant means p < 0.10 unless specified. No adjustment for searching across horizons. All paths and p-values are in [irf.csv](../outputs/robustness/irf.csv).

![IMF and alternative responses](../outputs/robustness/sources.png)

| High regime at month 4 | M1 | M4 | Alt |
|---|---:|---:|---:|
| G10, estimate [90% interval] | 2.038 [1.046, 3.030] | 1.950 [0.611, 3.289] | 1.874 [0.723, 3.024] |
| EM10, estimate [90% interval] | −0.795 [−2.079, 0.489] | −1.763 [−3.540, 0.013] | −1.557 [−3.221, 0.108] |

G10 peaks at month four in each baseline. Both full estimates exclude zero there. The main slopes below or at the threshold are −0.335 and −0.753 (p=.502 and .154). The interaction tests for the difference between regimes yield p=.013 and .005. Impact significance is less stable (IMF p=.073, Alt p=.419). At month twelve neither high response differs significantly from zero. The original Table 1 magnitude of 2.12 has a conflicting sign convention. We retain the BIS orientation.

EM10 month-four high slopes and regime differences are insignificant (interaction p=.578 and .455 for M4 and Alt). Both full models show significant appreciation at month two (−1.971 and −1.728). At month twelve they show positive estimates of 1.535 and 1.481 with p=.346 and .415. The evidence for persistent depreciation is weak. Under the lower regime the two full models give no significant month-four response in either group. Isolated tests at other horizons warrant caution.

## Sources versus composition

At each horizon intersect the two full-model country-month sets. Refit both on the intersection, then expand Alt to its own sample. All IMF rows survive here. [Decomposition](../outputs/robustness/decomposition.csv) is additive up to rounding. At month four the G10 high slope moves from 1.950 to 1.957 with new controls on common rows, then to 1.874 on the expanded sample. EM10 moves from −1.763 to −1.769 to −1.557. Across all horizons the absolute common-row source change in high slopes stays below 0.018. Most of the month-four change comes from country and calendar coverage. This decomposition is path-dependent and does not isolate a single provider or test coefficient differences.

## Independent country exclusions

Remove one participating economy at a time without changing other rows or global shock definitions. The [influence table](../outputs/robustness/influence.csv) ranks omissions separately by model, group and regime using the largest absolute deviation over 13 horizons. Peak is the largest absolute response retaining its sign. Persistence is described by mean absolute response at months 9–12, with signed late mean and terminal response also reported. A sign flip can occur arbitrarily close to zero. The last significant horizon (−1 if none) is not a duration estimate.

- G10 high month-four estimates remain positive and pointwise significant in every omission. Ranges are 1.879–2.277 (M1), 1.675–2.492 (M4) and 1.713–2.219 (Alt). The largest high-path deviations come from AU in M1 (0.287), CA in M4 (0.624) and CA in Alt (0.346).
- Japan's maximum deviations are 0.176, 0.322 and 0.097 respectively. Switzerland's are 0.131 in M1 and 0.073 in Alt. Switzerland never enters M4. In Alt, excluding Japan or Switzerland produces no high-path sign reversals. Late absolute magnitude changes by +0.009 or −0.022. Different observation counts preclude interpreting ranks as intrinsic safe-haven status.
- Brazil ranks first for high-regime EM10 sensitivity in all three models (1.240, 1.584 and 1.485). At month four Alt changes from −1.557 to −0.071 (omission p=.922). Four horizons change sign and late absolute magnitude falls by 0.250. In M1 the month-four sign reverses to +0.305 (p=.629). Influence can reflect historical support and extreme movements. No formal significance test of omission differences is implied.
- In the lower regime CA ranks first in all G10 models. BR ranks first in M1 and M4 for EM10, while MX ranks first in Alt. Exclusion lines are neither confidence bands nor random draws.

## One-factor checks

Kodua et al. (2025, p. 12, footnote 13) already assess the 75th and 95th percentiles. The 85th and 95th percentile comparisons here extend that assessment. Country exclusions and matched samples are the primary independent extensions.

[Path summaries](../outputs/robustness/sensitivity.csv) and [sample ledger](../outputs/robustness/samples.csv) cover both groups and both regimes. Counts distinguish unique global high months, high months surviving selection and high country-months.

| G10 high at month four | M1 | M4 | Alt |
|---|---:|---:|---:|
| March, 90th, two lags | 2.038 | 1.950 | 1.874 |
| July vintage | 2.039 | 1.951 | 1.875 |
| 85th percentile | 1.408 | 0.892 | 1.087 |
| 95th percentile | 2.891 | 2.796 | 2.967 |
| One lag | 2.152 | 1.878 | 1.838 |
| Three lags | 1.853 | 1.706 | 1.721 |
| Last VIX close | N/A | 1.931 | 1.845 |

July recomputes standardization and the cutoff on the same window. The high-month set is unchanged. Last valid VIX close replaces the mean before differencing and lagging. M1 has no VIX. Varying lags changes all lag blocks together and can change boundary and gap observations. These changes preserve G10 month-four significance. The 85th, 90th and 95th percentiles assign 73, 49 and 25 months respectively. At the 85th the two full slopes are insignificant (p=.360 and .170), while at the 95th both are significant (p=.001 and .006). This is evidence of threshold sensitivity, not a criterion for selecting the most extreme threshold.

EM10 high paths change by as much as 1.578 under one lag in M1 and 1.014 under the 95th percentile in Alt. The July change stays below 0.004 in all high paths. The largest within VIF is 38.65 on the second inflation lag in the three-lag Alt EM10 case. Designs retain full rank, but individual lag estimates can be unstable. No specification was dropped based on significance.
