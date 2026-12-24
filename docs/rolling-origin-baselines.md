# Rolling-origin baseline comparison

This integration compares two transparent one-step-ahead forecasts on the same
chronological evaluation origins:

- **Persistence:** predict the previous observed value, `y[t-1]`.
- **Seasonal naive:** predict the value one season earlier, `y[t-m]`.

At each origin `t`, only observations before `t` are used. After the actual
observation is revealed, it may be used at the next origin. This is an
expanding-window, rolling-origin evaluation; it is not a fixed multi-step
forecast from the initial cutoff.

## Run

The project uses only the Python standard library (Python 3.10+).

```bash
python -m shiftwatch.rolling examples/current.csv \
  --column demand --initial-train-size 4 --season-length 4
python -m unittest discover -s tests -v
```

The CLI prints JSON with each baseline's forecasts and mean absolute error
(MAE). Both baselines are evaluated on exactly the same origins.

## Reproducibility and interpretation

Keep the input series in chronological order and do not shuffle it. Choose
`initial_train_size` and `season_length` from the sampling frequency and
forecasting question before inspecting evaluation results. The implementation
does not infer timestamps, resample missing intervals, tune season length, or
perform statistical significance testing.

The repository's small CSV examples are synthetic smoke-test fixtures. They
are not GB demand observations and produce no research finding. Real research
runs must record the source, version, units, timezone, interval frequency,
missing-data policy, initial window, season length, and evaluation period.

This baseline comparison is a software protocol, not a reproduction of any
unseen manuscript result.
