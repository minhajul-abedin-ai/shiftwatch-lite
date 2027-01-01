# ShiftWatch Lite

**Dependency-free distribution drift monitoring for numeric machine-learning data.** Compare a reference sample with current data using Population Stability Index (PSI), Jensen–Shannon divergence (JSD), and an out-of-reference-range diagnostic.

[![Tests](https://github.com/minhajul-abedin-ai/shiftwatch-lite/actions/workflows/tests.yml/badge.svg)](https://github.com/minhajul-abedin-ai/shiftwatch-lite/actions/workflows/tests.yml)

## Install

Requires Python 3.10+. The runtime has no third-party dependencies.

For editable local development:

```bash
python -m pip install -e .
```

## Quick start

```bash
shiftwatch examples/reference.csv examples/current.csv --column demand --bins 4
python -m unittest discover -s tests -v
```

The equivalent module invocation is `python -m shiftwatch ...`.

Python API:

```python
from shiftwatch import drift_report

report = drift_report([10, 11, 12, 13], [11, 13, 15, 17], n_bins=3)
print(report["psi"], report["js_divergence_nats"])
print(report["out_of_reference_range_rate"])
```

## Method and limitations

Reference-quantile bin edges are fixed before evaluating the current sample. Repeated edges are deduplicated; values outside the reference range fall in the first or last bin for PSI/JSD calculations. The additional out-of-reference-range rate is the fraction of current observations strictly below the reference minimum or strictly above its maximum; values exactly at either boundary are in range.

These are descriptive statistics, not statistical significance tests or proof of model degradation. No universal alert threshold is valid across datasets. The package handles finite numeric values only; it does not implement streaming storage, missing-value imputation, categorical features or conformal prediction.

## Research connection

Distribution-shift monitoring is relevant to electricity-demand forecasting and model reliability. The included demand CSVs are **synthetic**, not published research results or real Great Britain observations. This utility does not reproduce or claim results from any manuscript.

## Project structure

- `shiftwatch/`: package and CLI
- `tests/`: unit tests
- `examples/`: synthetic CSV examples
- `docs/OUT_OF_REFERENCE_RANGE.md`: diagnostic protocol
- `.github/workflows/tests.yml`: GitHub Actions CI
- `pyproject.toml`: package and CLI metadata

## License

MIT.
