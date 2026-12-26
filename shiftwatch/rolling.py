"""Rolling-origin one-step benchmarks for persistence and seasonal-naive forecasts.

This module uses only the Python standard library. It evaluates forecasts at
chronological origins; the actual observation at each origin becomes available
to later forecasts (expanding-window protocol).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean


def _validated_values(values):
    try:
        iterator = iter(values)
    except TypeError as exc:
        raise ValueError("values must be an iterable of finite numbers") from exc
    clean = []
    for value in iterator:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("demand values must be finite nonnegative numbers")
        try:
            number = float(value)
        except (OverflowError, ValueError) as exc:
            raise ValueError("demand values must be finite nonnegative numbers") from exc
        if not math.isfinite(number) or number < 0:
            raise ValueError("demand values must be finite nonnegative numbers")
        clean.append(number)
    return clean


def _scores(actual, forecasts):
    errors = [observed - predicted for observed, predicted in zip(actual, forecasts)]
    scale = max((abs(error) for error in errors), default=0.0)
    if scale == 0.0:
        return {"mae": 0.0, "rmse": 0.0}
    normalized = [abs(error) / scale for error in errors]
    mae = scale * (math.fsum(normalized) / len(normalized))
    rmse = scale * math.sqrt(math.fsum(value * value for value in normalized) / len(normalized))
    return {"mae": mae, "rmse": rmse}


def rolling_origin_baselines(values, initial_train_size, season_length):
    """Compare one-step persistence and seasonal-naive forecasts.

    At origin t, persistence uses y[t-1] and seasonal naive uses y[t-m].
    Both values are known at that origin. Actual y[t] is only available to
    forecasts at later origins. No model is fitted and no future value is used.
    """
    if isinstance(initial_train_size, bool) or not isinstance(initial_train_size, int):
        raise ValueError("initial_train_size must be an integer")
    if isinstance(season_length, bool) or not isinstance(season_length, int):
        raise ValueError("season_length must be an integer")
    clean = _validated_values(values)
    if season_length < 1 or initial_train_size < season_length:
        raise ValueError("require 1 <= season_length <= initial_train_size")
    if initial_train_size >= len(clean):
        raise ValueError("initial_train_size must be smaller than series length")

    origins = list(range(initial_train_size, len(clean)))
    actual = [clean[t] for t in origins]
    persistence = [clean[t - 1] for t in origins]
    seasonal = [clean[t - season_length] for t in origins]
    return {
        "protocol": "expanding-window rolling-origin one-step-ahead",
        "initial_train_size": initial_train_size,
        "season_length": season_length,
        "origins": len(origins),
        "actual": actual,
        "persistence": {"forecasts": persistence, **_scores(actual, persistence)},
        "seasonal_naive": {"forecasts": seasonal, **_scores(actual, seasonal)},
        "limitations": [
            "Synthetic examples are software fixtures, not electricity research results.",
            "One-step results do not establish multi-horizon performance.",
            "No uncertainty intervals or statistical significance tests are computed."
        ],
    }


def read_series(csv_path, column):
    with Path(csv_path).open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if column not in (reader.fieldnames or []):
            raise ValueError("CSV does not contain requested column {!r}".format(column))
        values = []
        for line, row in enumerate(reader, start=2):
            try:
                values.append(float(row[column]))
            except (TypeError, ValueError) as exc:
                raise ValueError("invalid numeric value in row {}".format(line)) from exc
    return values


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="chronologically ordered CSV file")
    parser.add_argument("--column", default="demand")
    parser.add_argument("--initial-train-size", type=int, required=True)
    parser.add_argument("--season-length", type=int, required=True)
    parser.add_argument("--output", help="optional JSON output path; stdout if omitted")
    args = parser.parse_args(argv)
    try:
        result = rolling_origin_baselines(
            read_series(args.csv, args.column),
            args.initial_train_size,
            args.season_length,
        )
        rendered = json.dumps(result, allow_nan=False, indent=2) + "\n"
        if args.output:
            Path(args.output).write_text(rendered, encoding="utf-8")
        else:
            print(rendered, end="")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
