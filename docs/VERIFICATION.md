# Execution and validation evidence

The final notebook was executed cell by cell in a fresh local IPython process using its actual Python source, including dependency setup and embedded data validation. The initial SARIMA optimization issue was resolved by allowing a deterministic Powell retry on the same window and fixed order; the complete final execution was repeated from an empty output directory.

| Check | Result |
|---|---:|
| Executed code cells | 19 |
| Captured output blocks | 58 |
| Captured figures | 13 |
| Error outputs | 0 |
| Notebook integrity checks | 19 passed |
| Independent pytest tests | 20 passed |
| Initial SARIMA grid | 24 of 24 converged |
| Execution time (local CPU) | 31.01 s |

The independent tests recompute WAPE, MAE, RMSE, MASE, calibration ranks, coverage, width and pinball loss from the exported data; verify matched fold origins and rolling-window length; check dataset SHA-256, frozen selection, quantile recursion, bound ordering and future forecast dates. These are artifact-level regression tests, not a substitute for running the notebook. The notebook was run first, and all exports then tested with `python -m pytest -q`.

Recorded environment: Python 3.12.16, versions in [requirements-tested.txt](../requirements-tested.txt). The final notebook/HTML contain actual captured output. The ADF dependency emitted a future-version warning; Prophet emitted a notice that optional interactive plotting was unavailable (only matplotlib is used). Neither affected execution. Actual authenticated Google Colab operation has not been verified.

[Machine-readable execution report](execution_report.json) · [Integrity checks](../results/integrity_checks.csv) · [Regression tests](../tests/test_forecasting_results.py).
