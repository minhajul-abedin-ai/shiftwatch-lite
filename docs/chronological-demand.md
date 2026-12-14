# Chronological demand baseline

Python 3.10+, standard library only; no installation required from repository root.

```sh
python -m shiftwatch.forecast examples/chronological_demand.csv --train-size 2 --window-size 2
python -m unittest discover -s tests -v
```

The CSV is entirely synthetic. Supply regular, strictly increasing UTC timestamps and finite nonnegative demand in consistent units. The first N observations define fixed reference bins; each subsequent nonoverlapping window reports retrospective PSI/JSD and one-step persistence MAE. The final partial window is retained. Each prediction uses only the immediately preceding observed demand, assuming it is available at forecast time. Drift uses realized test targets and must not be used as a forecast-time feature. No threshold, causal claim, multi-step forecast, or manuscript reproduction is implied. This is a methodological utility for electricity-demand distribution-shift research, not a reported experiment.
