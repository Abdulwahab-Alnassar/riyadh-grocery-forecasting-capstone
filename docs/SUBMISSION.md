# Reproducibility and deliverables

The repository contains the self-contained executed notebook, standalone HTML report, pinned synthetic input, model and interval results, figures, package versions, and regression tests.

- Open the notebook in Colab using the link in the README; CPU is sufficient. Run all cells in sequence.
- Install tested packages locally with `python -m pip install -r requirements-tested.txt notebook pytest`.
- Run `python -m pytest -q` to verify the committed results. After regenerating `capstone_outputs/`, copy its contents into `results/` to test a new run.
- The generated archive is `capstone_results.zip`; the optional last cell downloads it in Colab.

The project is an independent application of the course forecasting methods, not a claim of an independently assessed certificate.
