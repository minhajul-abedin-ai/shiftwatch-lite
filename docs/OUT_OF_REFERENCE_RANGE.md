# Out-of-reference-range diagnostic

## Purpose

The drift report now includes four additional fields:

- `reference_min` and `reference_max`: minimum and maximum values in the reference sample.
- `out_of_reference_range_count`: number of current observations strictly below `reference_min` or strictly above `reference_max`.
- `out_of_reference_range_rate`: that count divided by the number of current observations.

Observations exactly equal to either reference boundary are considered in range.

## Reproduce

Python 3.10+ is sufficient; the package uses only the standard library.

```bash
python -m shiftwatch examples/reference.csv examples/current.csv --column demand --bins 4
python -m unittest discover -s tests -v
```

The existing synthetic example has reference demand values from 10 to 17 and current values from 11 to 24. Its JSON report therefore exposes the number and fraction of current observations above the reference maximum. This is a software smoke example, not an electricity-demand experiment.

## Interpretation and limitations

This diagnostic is a simple support-range check, not a statistical test. It does not identify why values moved, establish model degradation, or prescribe an alert threshold. A value outside the reference minimum/maximum may be valid under a changed operating regime. Thresholds and response actions must be validated for the application and forecast horizon.

The metric is univariate and does not account for temporal dependence, seasonality, covariates or multivariate drift. It should complement—not replace—time-aware forecast evaluation.
