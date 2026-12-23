"""Seasonal-naive baseline for regularly sampled electricity-demand series."""
import argparse
import csv
import json
import math
from statistics import mean


def seasonal_naive(actual, train_size, season_length):
    """Forecast each test point from the observed value one season earlier."""
    values = list(actual)
    if isinstance(train_size, bool) or not isinstance(train_size, int):
        raise ValueError("train_size must be an integer")
    if isinstance(season_length, bool) or not isinstance(season_length, int):
        raise ValueError("season_length must be an integer")
    if season_length < 1 or train_size < season_length or train_size >= len(values):
        raise ValueError("Require season_length >= 1 and season_length <= train_size < series length")
    clean = []
    for value in values:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError("Demand values must be finite nonnegative numbers")
        try:
            number = float(value)
        except (OverflowError, ValueError):
            raise ValueError("Demand values must be finite nonnegative numbers")
        if not math.isfinite(number) or number < 0:
            raise ValueError("Demand values must be finite nonnegative numbers")
        clean.append(number)
    forecasts = [clean[i - season_length] for i in range(train_size, len(clean))]
    observed = clean[train_size:]
    errors = [abs(y - pred) for y, pred in zip(observed, forecasts)]
    return {
        "baseline": "seasonal_naive",
        "train_size": train_size,
        "season_length": season_length,
        "test_count": len(observed),
        "mae": mean(errors),
        "forecasts": forecasts,
        "actual": observed,
        "note": "Synthetic/example results are not research findings."
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--train-size", type=int, required=True)
    parser.add_argument("--season-length", type=int, required=True)
    args = parser.parse_args()
    try:
        with open(args.csv, newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
        if not rows or "demand" not in rows[0]:
            raise ValueError("CSV must contain a demand column")
        report = seasonal_naive([float(row["demand"]) for row in rows],
                                args.train_size, args.season_length)
    except (OSError, KeyError, TypeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
