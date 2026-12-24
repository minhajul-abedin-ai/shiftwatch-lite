"""Rolling-origin one-step comparison of persistence and seasonal-naive baselines."""
import argparse
import csv
import json
import math
from statistics import mean


def rolling_origin_baselines(values, initial_train_size, season_length):
    """Evaluate one-step forecasts using only observations available at each origin."""
    if isinstance(initial_train_size, bool) or not isinstance(initial_train_size, int):
        raise ValueError("initial_train_size must be an integer")
    if isinstance(season_length, bool) or not isinstance(season_length, int):
        raise ValueError("season_length must be an integer")
    clean = []
    try:
        iterator = iter(values)
    except TypeError as exc:
        raise ValueError("values must be an iterable of finite nonnegative numbers") from exc
    for value in iterator:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Demand values must be finite nonnegative numbers")
        try:
            number = float(value)
        except (OverflowError, ValueError):
            raise ValueError("Demand values must be finite nonnegative numbers")
        if not math.isfinite(number) or number < 0:
            raise ValueError("Demand values must be finite nonnegative numbers")
        clean.append(number)

    if season_length < 1 or initial_train_size < season_length:
        raise ValueError("Require 1 <= season_length <= initial_train_size")
    if initial_train_size >= len(clean):
        raise ValueError("initial_train_size must be smaller than the series length")

    actual = clean[initial_train_size:]
    persistence = [clean[t - 1] for t in range(initial_train_size, len(clean))]
    seasonal = [clean[t - season_length] for t in range(initial_train_size, len(clean))]
    return {
        "protocol": "expanding-window rolling-origin one-step-ahead",
        "initial_train_size": initial_train_size,
        "season_length": season_length,
        "origins": len(actual),
        "actual": actual,
        "persistence": {
            "forecasts": persistence,
            "mae": mean(abs(y - p) for y, p in zip(actual, persistence)),
        },
        "seasonal_naive": {
            "forecasts": seasonal,
            "mae": mean(abs(y - p) for y, p in zip(actual, seasonal)),
        },
        "note": "Use chronological real data for research; example data are synthetic.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--column", default="demand")
    parser.add_argument("--initial-train-size", type=int, required=True)
    parser.add_argument("--season-length", type=int, required=True)
    args = parser.parse_args()
    try:
        with open(args.csv, newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if args.column not in (reader.fieldnames or []):
                raise ValueError("CSV must contain column {!r}".format(args.column))
            values = [float(row[args.column]) for row in reader]
        report = rolling_origin_baselines(values, args.initial_train_size, args.season_length)
    except (OSError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
