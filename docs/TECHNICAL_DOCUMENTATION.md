# Technical documentation

## Dataset and objective
The input is the pinned, synthetic Riyadh/Grocery subset of the course data (1,096 daily observations, 2023–2025). Predict the next 28 days of units sold. The embedded snapshot is checked against its SHA-256, expected schema, complete daily index, series identity and finite nonnegative targets. No values are imputed or removed. No actual store, real transaction, promotion schedule or confidential data is represented.

## Information availability
The first 760 observations are reserved for diagnostics and SARIMA specification selection. Five subsequent 28-day origins evaluate six models using expanding prefixes and 730-day rolling histories. Both schemes predict exactly the same dates. Two years in the rolling window preserve annual context while allowing older observations to expire; expanding is the prespecified primary protocol, and rolling is a sensitivity check. All families are independently refitted at every origin without later outcomes.

After choosing the expanding-validation model using pooled WAPE and the fixed 2% relative complexity tie-break, six later expanding origins provide out-of-sample residual calibration. The last 28 days are held out for point and interval scores. This final period never influences the grid, the chosen model family, or calibration radii.

## Diagnostics and models
Robust weekly STL, weekday/month profiles, ACF/PACF and ADF on the initial prefix support the weekly period of seven days. First and seasonal differences are examined; transforms are diagnostic, not imposed on models that fit levels.

| Family | Specification |
|---|---|
| Seasonal Naive | Repeat the final observed week. |
| Holt-Winters | Additive damped trend and multiplicative weekly seasonality, estimated initial states. |
| Theta | sktime ThetaForecaster with period 7. |
| SARIMA | 24 candidates over p,d,q ∈ {0,1}, three fixed seasonal orders, period 7. Exact diffuse state-space likelihood; select minimum AIC among converged, finite fits on the initial 760 days. Fixed chosen order re-estimated at each origin. Optimizer retry uses the same history, never future values. |
| Prophet | Piecewise-linear trend and weekly/yearly calendar seasonality; no hidden promotion features. |
| LightGBM | 28 causal lag, rolling and calendar features; regularized 350-tree model with fixed seed and two threads. |

The SARIMA and Holt-Winters Ljung–Box screens inspect training residual autocorrelation, not predictive accuracy. SARIMA excludes the initial diffuse/burn-in observations and adjusts degrees of freedom for AR/MA terms. Holt-Winters uses an exploratory unadjusted model_df=0. Fitting warnings, unsuccessful candidates, residual statistics and each origin's runtime are saved.

Recursive LightGBM inference appends the preceding prediction, not the actual future target. Training features are shifted before rolling calculations. Executable checks verify future-target invariance, one-step feature agreement and recursive lag sources. Gain importance is descriptive.

## Scoring and window comparison
MAE and RMSE are expressed in demand units. WAPE = 100 × sum absolute error / sum absolute actuals. Seasonal MASE divides fold MAE by the training window's mean absolute seven-day difference, then averages fold scores. Pooled predictions are used for the other metrics. Seasonal Naive is the actual held-out baseline. The final holdout scores are descriptive and cannot override the frozen validation result.

## Uncertainty
The six calibration origins supply 42 absolute errors per model and seven-day horizon band. For nominal 90% pointwise bounds, use rank ceil((n+1)×0.90), then a cumulative maximum across lead-time bands. Use symmetric calibrated bounds clipped at zero for all six models. Time dependence means empirical calibration is not a finite-sample i.i.d. coverage guarantee.

Five alternative mechanisms share the same final 28-day holdout and nominal 90% coverage: calibrated LightGBM, SARIMA native state-space intervals, Prophet native simulation intervals (1,000 draws, fixed seed), Theta native intervals, and LightGBM 0.05/0.95 quantile regression. The latter uses the same recursive point-forecast features as the final LightGBM model and never appends an actual test target. Correct crossings by ordering the two estimates, clip to nonnegative values, and score both quantiles using pinball loss; report the crossing count. Compare empirical coverage alongside mean width, not width in isolation. A single 28-day period is not evidence of coverage across shock regimes.

## Reproducibility and limitations
All modeling code and the pinned data are in the notebook. CSV results contain all forecast dates, origins, scores, uncertainty bands, diagnostics and configuration. The final 28-day forecast beyond the historical dataset uses the selected point model refitted on all observed days with frozen calibration radii; there are no future actuals. Multiseries learning, unobserved shocks, inventory decisions, and extrapolation to actual stores are outside this single synthetic series. Run tests against the exported results with `python -m pytest -q`.
