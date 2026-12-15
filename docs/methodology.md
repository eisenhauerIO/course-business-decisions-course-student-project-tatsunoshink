# Replicating Figure 3 and assessing country influence

Source: Kodua, Toraman and Zheng, [July 31, 2025 manuscript](../references/README.md). References below use printed pages, with Appendix A.1 on PDF page 26. [Data inventory](data_sources.md). This protocol distinguishes the published notation, student decisions and open choices. See the [preliminary implementation](../outputs/preliminary/README.md) for the choices actually evaluated.

## Paper specification

**Panel.** Section 3.1, p. 9 and Appendix A.1 give a maximum monthly window of January 1985 through February 2025 (482 months). Estimate each group separately. Country coverage varies with available financial and macroeconomic data. No country-by-country start dates or final observation counts are specified there. Earlier exchange rate regimes may be less flexible (footnote 10).

| Figure 3 panel | Economies |
|---|---|
| (a) G10 | Australia, Canada, Switzerland, Denmark, Germany, United Kingdom, Japan, Norway, New Zealand, Sweden |
| (b) EM10 | Brazil, Chile, Colombia, Israel, South Korea, Mexico, Philippines, Poland, South Africa, Thailand |

**Shock.** Figure 1 (p. 5), Eq. (1) (p. 10) and Section 4.1 (pp. 12–13) imply the following definitions for the Recent global GPR index $G_t$.

$$
g_t=\frac{\ln G_t-\overline{\ln G}}{s_{\ln G}},\qquad
D_t=\mathbf{1}\{g_t>Q_{0.90}(g)\},\qquad I_t=g_tD_t.
$$

The shock is a standardized log level. Table 1's event spikes use changes in that level for a separate illustration. Equality belongs to the lower regime. The dummy shifts the intercept and the interaction changes the slope. Appendix B's event list illustrates episodes. Footnote 14 requires all exceedances. The paper reports 48 high months (p. 12). With 482 distinct observations a linearly interpolated 90th percentile can give 49. Record the vintage, quantile rule, ties, dates and count. Never force 48 by deleting dates.

**Printed model.** For $h=0,\ldots,12$ fit 13 separate monthly local projections per group. With $\Delta x_t=x_t-x_{t-1}$, Eq. (1) reads

$$
\begin{aligned}
e_{i,t+h}-e_{i,t-1}
&=\alpha_i^{(h)}+\beta_1^{(h)}g_t+\beta_2^{(h)}I_t+\beta_3^{(h)}D_t\\
&+\sum_{s=1}^{p}\gamma_s^{(h)}\Delta e_{i,t-s}
+\sum_{s=1}^{p}{\delta_s^{(h)}}^\top\Delta Z_{i,t}
+\epsilon_{i,t+h}.
\end{aligned}
$$

The outcome accumulates from the month before the shock. Impact is $h=0$. A plotted zero at $h=-1$ would be a normalization. Country fixed effects absorb persistent country differences. Calendar-month fixed effects would absorb global GPR and the regime terms. Eq. (2), p. 11, instead uses country-specific risk and time effects for optional Figure 4.

**Identification.** Pages 9 and 11 discuss shocks as innovations and order GPR first. This assumes no within-month feedback from domestic conditions or VIX to GPR. Conditional slopes rely on this assumption. The news index may capture both expectations and uncertainty (p. 8). Eq. (1) uses the index directly. No separate first-stage residualization procedure is specified.

## Baseline decisions and conflicts

**Student decision on lags.** The control term printed above repeats the same contemporaneous difference for every $s$, so separate lag coefficients cannot be identified. Eq. (1) also omits the lagged shock. Follow the prose on pp. 9–11. Retain the country effects and three contemporaneous shock terms. Replace both sums by

$$
\sum_{s=1}^{2}\left[
\gamma_s^{(h)}\Delta e_{i,t-s}
+{\delta_s^{(h)}}^\top W_{i,t-s}
+\rho_s^{(h)}g_{t-s}\right].
$$

Here $W$ contains control changes. Past values condition on persistence without conditioning on simultaneous reactions. No current controls. Using only lagged GPR levels in the shock history, without additional lagged regime terms, is a proposed interpretation. No TPU regressor is specified for Figure 3.

**Transformations.** Appendix A.1 describes raw series. It does not fully define $e$ or $Z$. The student proposed the first three transformations below for consideration. They remain provisional.

| Variable | Paper | Candidate for estimation and economic meaning |
|---|---|---|
| FX | Nominal month-end bilateral quote against USD | $e=100\ln S$ for local units per USD. The outcome approximates cumulative percent depreciation. Verify orientation before interpretation. |
| CPI | All-items index in Appendix A, inflation in Eq. (1) discussion | $W_{\pi}=100\Delta\ln CPI$ measures monthly inflation. Differencing inflation again would measure acceleration. Annual inflation is another possibility. |
| Industrial production | Seasonally adjusted index | $W_{IP}=100\Delta\ln IP$ measures monthly activity growth. Raw index changes depend on the base year. |
| Policy rates | Domestic versus US policy differential | Proposed $W_r=\Delta(r_i-r_{US})$ in percentage points. A rise indicates relative tightening. Direction and level versus change need verification. |
| VIX | Monthly non-seasonally-adjusted volatility | Proposed $W_V=\Delta VIX$ in index points. Log changes measure proportional movements. Monthly mean versus last close is open. |

**FX sign check.** Appendix A describes the dollar price of domestic currency but writes LC/USD and associates increases with depreciation. A dollar price of one local unit rises with appreciation. Preserve raw units and compare both quote conventions against the figure and Table 1 before choosing a sign. Taking a reciprocal negates log changes. Never flip estimates simply to match a plotted result.

Table 1 (p. 14) reports depreciation as −2.12% per standard deviation at the G10 peak, opposite to the positive depreciation convention above. Its Ukraine row reports 1.31 standard deviations and −2.88%, whereas the displayed factors imply approximately −2.78%. Preserve the reported values as checks and investigate the discrepancy separately.

## Inference and validation

**Paper, Figure 3 note, p. 13.** Compute Driscoll–Kraay covariance separately by group and horizon with lag order 12 to allow serial and cross-country dependence. This lag order is distinct from the two regression lags. Let $V$ denote the covariance of the estimated coefficients at a given horizon.

| Regime | Response to one standardized unit | Standard error |
|---|---|---|
| Below or at threshold, dashed blue | $\hat\beta_1$ | $\sqrt{V_{11}}$ |
| High, solid red | $\hat\beta_1+\hat\beta_2$ | $\sqrt{V_{11}+V_{22}+2V_{12}}$ |

Both curves come from the same fitted equation. They measure within-regime slopes. A discrete threshold crossing would also change the intercept. The high-regime band requires the covariance term. Plot darker 68% and lighter 90% bands for both curves.

**Proposed inference.** Use pointwise intervals $\widehat{IRF}\pm\Phi^{-1}((1+c)/2)SE$ for $c=0.68,0.90$ (approximately 0.994 and 1.645). The paper does not specify normal versus finite-sample critical values, kernel or degrees-of-freedom correction. Verify Bartlett weights through lag 12 and record software settings before adoption. Appendix C's joint test across horizons is separate from these bands.

**Benchmarks, pp. 13–14.** Check G10 high-regime peak depreciation at month 4 and little early EM10 reaction. Compare timing, sign, scale and uncertainty independently. Report discrepancies even if qualitative conclusions agree.

## Sample and extension protocol

The [robustness results](robustness.md) and [identification assessment](identification.md) document the implemented scenarios and remaining interpretation limits. The [output archive](../outputs/robustness/README.md) gives the reproduction order.

1. Standardize once on unique months in the Figure 1 window before joining country rows. This avoids weighting months by data coverage. Verify sample versus population SD and threshold algorithm. Freeze both across groups, horizons and omissions.
2. Audit a complete monthly calendar per economy. Keep gaps missing. Compute lags and leads by calendar month before dropping rows. A gap must never turn a two-month change into a monthly change. Require both outcome endpoints and every regressor at its actual date.
3. Appendix A permits Refinitiv or Bloomberg policy-rate supplements but gives no mapping. Document every substitution. Otherwise use unweighted, horizon-specific complete cases provisionally. Report dates, observations, economies and high months lost by reason. A common sample across horizons is a sensitivity check because changing composition can mimic dynamics.
4. For each group omit each economy once, retain the other economies' baseline rows at each horizon and re-estimate all coefficients and covariance matrices. Hold data vintage, shock, regimes and specification fixed. This isolates sensitivity to membership. Flag lost support or rank failure.
5. For each regime report the omitted-minus-full response path and maximum absolute deviation across horizons, identifying the economy and month. Compare signs and peak timing. The range across omissions describes influence and has no confidence-level interpretation.

**Open before implementation.** Seek author code or student clarification on FX direction and scaling, the exact control transformations, VIX aggregation, policy coverage, Germany's currency transition, lags of regime terms, standardization and percentile conventions, sample selection and covariance settings. Document any approved approximations as such.
