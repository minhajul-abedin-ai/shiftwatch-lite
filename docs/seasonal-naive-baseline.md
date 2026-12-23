# Seasonal-naive electricity-demand baseline

This module adds a transparent benchmark alongside the one-step persistence
baseline in the chronological demand evaluation. For season length m, the
forecast at test index t is the observed value at t-m. The implementation
uses a rolling one-step protocol: once a test observation is realized, it can
be reused as the seasonal reference for a later test point.

## Run

The existing examples/chronological_demand.csv is a synthetic, hourly
illustration. Its five rows are not a real electricity dataset.

    python -m shiftwatch.seasonal examples/chronological_demand.csv --train-size 2 --season-length 2
    python -m unittest discover -s tests -v

## Reproducibility and limits

- Python 3.10+; standard library only. See requirements-forecast.txt.
- The CSV must contain a numeric demand column.
- train-size must be at least the season length and smaller than the series.
- The series must be regularly sampled for a seasonal interpretation; this
  utility does not inspect timestamps or infer a season automatically.
- The reported MAE is computed over the held-out suffix only.
- This is a baseline implementation and synthetic smoke example, not a
  reproduction of any manuscript result. No performance claim is made.
- Compare it with persistence under the same chronological split and horizon
  before drawing conclusions from real data.
