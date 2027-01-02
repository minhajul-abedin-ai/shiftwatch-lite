"""Evaluate simple rolling-origin demand baselines from a CSV column."""
import argparse
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from shiftwatch.forecast import evaluate_rolling_origin


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    parser.add_argument("--column", default="demand")
    parser.add_argument("--initial-train-size", type=int, required=True)
    parser.add_argument("--horizon", type=int, default=1)
    parser.add_argument("--step", type=int, default=1)
    parser.add_argument("--seasonal-period", type=int)
    args = parser.parse_args()
    with open(args.csv_path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if args.column not in (reader.fieldnames or []):
            parser.error(f"column {args.column!r} not found")
        values = [float(row[args.column]) for row in reader]
    print(json.dumps(evaluate_rolling_origin(
        values, args.initial_train_size, args.horizon, args.step, args.seasonal_period
    ), indent=2))


if __name__ == "__main__":
    main()
