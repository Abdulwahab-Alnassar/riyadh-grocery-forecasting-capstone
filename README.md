# Riyadh Grocery Demand — Time Series Forecasting

A reproducible 28-day forecasting study comparing **six model families**, two chronological backtesting protocols and five prediction-interval mechanisms on one synthetic daily retail-demand series.

**Abdulwahab Mohammed Ali Alnassar** · Time Series Forecasting for AI Systems · SDAIA Academy course context

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Abdulwahab-Alnassar/riyadh-grocery-forecasting-capstone/blob/main/Riyadh_Grocery_Forecasting_Capstone.ipynb)

[Executed notebook](Riyadh_Grocery_Forecasting_Capstone.ipynb) · [HTML report](Forecasting_Report.html) · [Results](results/) · [Verification](docs/VERIFICATION.md) · [الشرح بالعربي](docs/ARABIC_GUIDE.md)

![Expanding and fixed-window validation WAPE for all six families](results/12_window_comparison.png)

## Overview

The dataset is the Riyadh/Grocery subset of the pinned synthetic course dataset: **1,096 daily observations** from January 2023 to December 2025. It is not an actual store's data. Forecasts use only observed demand and calendar information; no hidden generator variables or future observations.

## Results

| Model | Expanding validation WAPE | Rolling validation WAPE | Final-test WAPE | Calibrated coverage (90% nominal) |
|---|---:|---:|---:|---:|
| **SARIMA (selected)** | 19.90% | 21.72% | 5.54% | 96.43% |
| Prophet | 20.62% | 22.00% | 4.42% | 100.00% |
| Seasonal Naive | 26.13% | 26.13% | 9.21% | 96.43% |
| Theta | 27.92% | 27.89% | 8.25% | 92.86% |
| LightGBM | 28.03% | 31.88% | 6.91% | 92.86% |
| Holt-Winters | 28.11% | 28.43% | 8.66% | 92.86% |

**SARIMA (1,0,1)(0,1,1,7)** is selected by the frozen expanding-validation rule, with **19.90% WAPE** versus **26.13%** for Seasonal Naive (a **23.85% relative improvement**). On the final holdout it achieves MAE **34.71 units/day**, RMSE **42.44**, MASE **0.390** and WAPE **5.54%**. Prophet has lower final-period WAPE (4.42%), but the untouched test is not used to select the model again.

[Selection metrics](results/selection_summary.csv) · [Window comparison](results/window_comparison.csv) · [Final test metrics](results/final_test_metrics.csv) · [SARIMA grid](results/sarima_aic_grid.csv)

### Probabilistic forecasting

Five mechanisms are evaluated on the **same 28-day final holdout** at 90% nominal pointwise coverage.

| Method | Observed coverage | Mean interval width (units) | Pinball loss (q=0.05 / 0.95) |
|---|---:|---:|---:|
| LightGBM conformal | 92.86% | 351.93 | — |
| SARIMA native | 100.00% | 564.35 | — |
| Prophet native | 100.00% | 430.19 | — |
| Theta native | 100.00% | 895.66 | — |
| LightGBM quantile | 53.57% | 92.33 | 4.308 / 13.508 |

The quantile regression bounds are narrow but substantially undercover; wide native intervals can be conservative. Coverage and width must be interpreted together. Time dependence and short holdout size limit nominal-coverage claims.

![Five mechanisms evaluated on the identical held-out dates](results/13_interval_comparison.png)

[Interval scores](results/interval_comparison.csv) · [Interval forecasts](results/interval_predictions.csv)

![Next 28-day forecast from the end of the synthetic dataset](results/10_next_28_days.png)

The final forecast covers January 1–28, 2026, beyond the observed data; it is not a live forecast.

## Methodology

```mermaid
flowchart TD
    D["1,096 synthetic daily observations"] --> A["Initial 760 days: STL, ADF, ACF/PACF, SARIMA AIC grid"]
    A --> S["Five matched validation origins: expanding and 730-day rolling"]
    S --> L["Freeze model using expanding WAPE"]
    L --> C["Six later interval calibration origins"]
    C --> T["Untouched final 28 days: point and interval scores"]
    T --> F["Refit selected family; next 28-day forecast"]
```

- **Models:** Seasonal Naive, Holt-Winters, SARIMA, Prophet, Theta, and recursive LightGBM.
- **SARIMA:** 24 training-only configurations, converged AIC selection and Ljung–Box diagnostics.
- **Validation:** five expanding and five matched rolling folds; 28-day horizon and 730-day fixed rolling history.
- **Metrics:** MAE, RMSE, WAPE, seasonal MASE, empirical coverage, interval width, and quantile pinball loss.
- **Leakage controls:** shifted rolling features, recursion using predictions rather than future actuals, disjoint selection/calibration/test periods.

## Repository structure

| Path | Contents |
|---|---|
| [Riyadh_Grocery_Forecasting_Capstone.ipynb](Riyadh_Grocery_Forecasting_Capstone.ipynb) | Self-contained notebook, including captured outputs |
| [Forecasting_Report.html](Forecasting_Report.html) | Standalone executed analysis report; download and open in a browser |
| [data/](data/) | Pinned synthetic input and provenance |
| [results/](results/) | Forecasts, metrics, diagnostics, configuration and 13 figures |
| [tests/](tests/) | Independent result-validation tests |
| [docs/](docs/) | Technical method, course-topic mapping, Arabic guide and execution evidence |
| [requirements-tested.txt](requirements-tested.txt) | Tested dependency versions |

## Run locally

```bash
git clone https://github.com/Abdulwahab-Alnassar/riyadh-grocery-forecasting-capstone.git
cd riyadh-grocery-forecasting-capstone
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-tested.txt notebook pytest
jupyter notebook Riyadh_Grocery_Forecasting_Capstone.ipynb
```

Or open in Colab using the badge and run all cells on CPU. An embedded dataset snapshot avoids API keys and downloads. Generated outputs are written to `capstone_outputs/` and archived as `capstone_results.zip`.

```bash
python -m pytest -q
```

To validate newly generated outputs, copy `capstone_outputs/` into `results/` before running the tests.

**Verified run:** 19 code cells, 58 captured output blocks, 13 figures, zero execution errors; 19 notebook integrity checks and 20 pytest tests passed. Execution was performed locally in IPython, not in an authenticated Colab session. See [verification](docs/VERIFICATION.md).

## Data provenance

Independent application of the forecasting methods covered in [SDAIA Academy](https://github.com/SDAIAAcademy)'s Time Series Forecasting for AI Systems course. Uses Mohammad Yusif's [capstone brief](https://mohammadyusif.github.io/time-series-forecasting-ai-systems/capstone.html) and [pinned synthetic dataset](https://github.com/MohammadYusif/time-series-forecasting-ai-systems/blob/0acb110628250c5efec9dd2b3d5c0b46401ebdee/data/retail_demand.csv). [Data provenance](data/PROVENANCE.md) · [Methodology](docs/TECHNICAL_DOCUMENTATION.md) · [Course-topic mapping](docs/RUBRIC_CHECKLIST.md).
