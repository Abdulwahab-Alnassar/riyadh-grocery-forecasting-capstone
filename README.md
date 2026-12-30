# Riyadh Grocery Demand — Time Series Forecasting

A reproducible forecasting study comparing seasonal-naive, Holt-Winters and LightGBM for daily grocery demand, using chronological backtesting, uncertainty calibration and an untouched final test.

**Abdulwahab Mohammed Ali Alnassar** · SDAIA Academy · Time Series Forecasting for AI Systems

[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Abdulwahab-Alnassar/riyadh-grocery-forecasting-capstone/blob/main/Riyadh_Grocery_Forecasting_Capstone.ipynb)

[Executed notebook](Riyadh_Grocery_Forecasting_Capstone.ipynb) · [Full HTML report](Forecasting_Report.html) · [Model results](results/final_test_metrics.csv) · [Verification](docs/VERIFICATION.md) · [الشرح بالعربي](docs/ARABIC_GUIDE.md)

![Final 28-day grocery-demand test forecasts with nominal 90% prediction intervals](results/08_final_test_intervals.png)

Final-test comparisons are reported for all three models. Model selection was completed before any final-test outcomes were used.

## Project overview

The project considers a simulated retailer planning demand 28 days ahead. It uses the Riyadh/Grocery subset of the course dataset: **1,096 daily observations** from January 2023 through December 2025, with weekly seasonality and demand shocks.

The series is synthetic, not data from an actual Riyadh grocery store. Forecasts only use observed demand and calendar information; hidden generator variables and future observations are excluded.

## Key results

| Model | Selection WAPE | Final-test WAPE | Final coverage (90% nominal) | Mean interval width |
|---|---:|---:|---:|---:|
| **Seasonal Naive (selected)** | **26.13%** | 9.21% | 96.43% | 344.00 units |
| Holt-Winters | 28.11% | 8.66% | 92.86% | 387.13 units |
| LightGBM | 28.03% | **6.91%** | 92.86% | 351.93 units |

The prespecified validation procedure selected **Seasonal Naive**. LightGBM scored best during the later final test, but the selection was not retrospectively changed. This distinction matters: the December holdout is an evaluation, not another tuning dataset.

[Selection metrics](results/selection_summary.csv) · [Final test metrics](results/final_test_metrics.csv) · [Results summary](results/results_summary.json)

![Next 28-day forecast for the selected model after the end of the synthetic dataset](results/10_next_28_days.png)

The forecast is for the 28 days following the end of the dataset, not a live forecast for today's date.

## Evaluation pipeline

```mermaid
flowchart TD
    D["Daily grocery demand"] --> A["STL, ADF, ACF/PACF"]
    A --> S["Chronological model selection · 5 folds"]
    S --> L["Lock model choice"]
    L --> C["Interval calibration · 6 later windows"]
    C --> T["Untouched final 28-day test"]
    T --> F["Next 28-day forecast and report"]
```

- **Models:** seasonal-naive baseline (period 7), Holt-Winters exponential smoothing, and recursive LightGBM using causal lag/rolling/calendar features.
- **Selection:** five expanding-window folds, with 760 days in the first fit.
- **Uncertainty:** six disjoint later forecast windows used for rolling-origin interval calibration; nominal 90% intervals evaluated with both coverage and mean width.
- **Metrics:** MAE, RMSE, WAPE and fold-specific seasonal MASE.
- **Validation:** data integrity, causal feature invariance, and recursive lag-source checks were recorded; nine final export checks passed.

[Evaluation chronology](results/01_chronology.png) · [Technical documentation](docs/TECHNICAL_DOCUMENTATION.md) · [Execution evidence](docs/VERIFICATION.md)

## Repository structure

| Path | Contents |
|---|---|
| [Riyadh_Grocery_Forecasting_Capstone.ipynb](Riyadh_Grocery_Forecasting_Capstone.ipynb) | All seven capstone sections and captured analysis outputs. |
| [Forecasting_Report.html](Forecasting_Report.html) | Standalone HTML report; download and open in a browser. |
| [data/](data/) | Input snapshot and dataset provenance. |
| [results/](results/) | Forecasts, metrics, split definitions, audits, configuration and ten PNG figures. |
| [docs/](docs/) | Technical documentation, rubric mapping, Arabic guide, execution and submission notes. |
| [requirements-tested.txt](requirements-tested.txt) | Recorded package versions. |

## Run the project

### Run in Colab

1. Open the [notebook in Colab](https://colab.research.google.com/github/Abdulwahab-Alnassar/riyadh-grocery-forecasting-capstone/blob/main/Riyadh_Grocery_Forecasting_Capstone.ipynb).
2. Select a CPU runtime and choose **Runtime → Run all**. The first cell installs dependencies; the data snapshot is embedded, so no Drive mount or API key is needed.
3. The final cells export `capstone_results.zip`. Set `DOWNLOAD_RESULTS = True` in the optional download cell if needed.

### Inspect locally

```bash
git clone https://github.com/Abdulwahab-Alnassar/riyadh-grocery-forecasting-capstone.git
cd riyadh-grocery-forecasting-capstone
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-tested.txt notebook
jupyter notebook Riyadh_Grocery_Forecasting_Capstone.ipynb
```

> Recorded execution: 16 code cells, 46 output blocks, 10 PNG figures, and zero error outputs in a fresh local IPython process. Actual authenticated Colab execution was not verified. Numerical results may vary with package versions. [Verification details](docs/VERIFICATION.md)

## Data provenance and attribution

Completed for [SDAIA Academy](https://github.com/SDAIAAcademy) using Mohammad Yusif's [Time Series Forecasting for AI Systems capstone brief](https://mohammadyusif.github.io/time-series-forecasting-ai-systems/capstone.html) and [pinned synthetic course dataset](https://github.com/MohammadYusif/time-series-forecasting-ai-systems/blob/0acb110628250c5efec9dd2b3d5c0b46401ebdee/data/retail_demand.csv). The implementation and evaluation design are project-specific; these findings are not production claims.

[Dataset provenance](data/PROVENANCE.md) · [Rubric mapping](docs/RUBRIC_CHECKLIST.md)
