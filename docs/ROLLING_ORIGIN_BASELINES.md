# Rolling-origin baseline evaluation

This utility adds chronological baseline evaluation alongside ShiftWatch's
distribution-drift metrics. It is intentionally separate from PSI/JSD: drift
statistics do not measure forecast accuracy.

## Reproduce the synthetic example

From the repository root:

```bash
python scripts/evaluate_baselines.py examples/forecast_demand.csv --column demand --initial-train-size 10 --horizon 2 --step 2
python -m unittest discover -s tests -v
```

The example values are synthetic and are not Great Britain demand observations.

## Protocol

- Supply observations in chronological order.
- Choose the initial training-window size before inspecting evaluation results.
- At each origin, persistence forecasts every horizon step using the last
  observation available at that origin.
- Seasonal-naive forecasts use the value one seasonal period before each
  target timestamp. The seasonal period must fit within the initial window.
- MAE and RMSE pool all evaluated forecast points across origins.
- No timestamps are parsed and no missing intervals are imputed. Prepare and
  validate a regular time series before evaluation.
- This is a baseline harness, not the user's full forecasting experiment.
  It does not implement weather covariates, solar-regime adaptation,
  conformal prediction, uncertainty calibration, or hyperparameter tuning.

## Dependencies

Runtime and tests use only the Python standard library (Python 3.10+).
No dataset or credentials are bundled. Replace the synthetic CSV with a
lawfully obtained, documented dataset and record its source, version,
timezone, frequency, missing-data policy, and split choices before reporting
research results.
