# Rolling-origin baseline benchmark

This utility provides a reproducible, standard-library-only comparison of
persistence and seasonal-naive one-step forecasts.

## Run

From the repository root (Python 3.10+):

```bash
python -m shiftwatch.rolling examples/rolling_demand_synthetic.csv \
  --column demand --initial-train-size 4 --season-length 4 \
  --output rolling-report.json
python -m unittest discover -s tests -v
```

The CSV must already be in chronological order. The example is deliberately
synthetic and exists only to exercise the software; it is not measured GB
electricity demand and must not be cited as a research result.

## Protocol

For each forecast origin t:

- Persistence predicts y[t-1].
- Seasonal naive predicts y[t-m], where m is the configured season length.
- The observed y[t] is revealed only after both forecasts are made, and is
  therefore available at subsequent origins.

The initial training size must be at least the season length and smaller than
the total number of observations. This is a rolling-origin one-step evaluation,
not a multi-step forecast experiment and not a fitted statistical model.

## Metrics and limitations

MAE and RMSE are reported over identical forecast origins. No uncertainty
intervals, hypothesis tests, regime labels or universal drift thresholds are
produced. Evaluate real research data only after checking timestamps, missing
intervals, daylight-saving transitions, aggregation level and train/test
chronology. Do not compare models on different forecast origins.

The output is descriptive benchmark evidence. It does not establish that
distribution shift caused forecast error or that one model is statistically
superior.

## Dependencies and reproducibility

The implementation uses only Python's standard library. The
`requirements-forecast.txt` file documents that no pip dependencies are
required. The fixed synthetic CSV and deterministic calculations make the
smoke example repeatable.
