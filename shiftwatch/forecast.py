"""Chronological one-step persistence evaluation with retrospective drift."""
import argparse
import csv
import json
import math
from datetime import datetime, timedelta
from statistics import mean
from .core import drift_report


def evaluate(rows, train_size, window_size):
    """Rows are (UTC datetime, finite nonnegative demand) pairs."""
    rows = list(rows)
    if (isinstance(train_size, bool) or not isinstance(train_size, int)
            or isinstance(window_size, bool) or not isinstance(window_size, int)):
        raise ValueError("train_size and window_size must be integers")
    if not 2 <= train_size < len(rows) or window_size < 1:
        raise ValueError("Require at least two reference rows and one test row")
    for i, (stamp, value) in enumerate(rows):
        if not isinstance(stamp, datetime) or stamp.utcoffset() != timedelta(0):
            raise ValueError("Require UTC timestamps")
        try:
            finite_value = math.isfinite(value) if isinstance(value, (int, float)) and not isinstance(value, bool) else False
        except OverflowError:
            finite_value = False
        if not finite_value or value < 0:
            raise ValueError("Require finite nonnegative numeric demand")
        if i and stamp - rows[i-1][0] != rows[1][0] - rows[0][0]:
            raise ValueError("Require regular sampling without gaps")
        if i and stamp <= rows[i-1][0]:
            raise ValueError("Timestamps must increase strictly")
    reference = [v for _, v in rows[:train_size]]
    windows = []
    for start in range(train_size, len(rows), window_size):
        end = min(start + window_size, len(rows))
        actual = [rows[i][1] for i in range(start, end)]
        errors = [abs(rows[i][1] - rows[i-1][1]) for i in range(start, end)]
        windows.append({"start": rows[start][0].isoformat(),
                        "end": rows[end-1][0].isoformat(),
                        "count": len(actual), "mae": mean(errors),
                        "drift": drift_report(reference, actual)})
    return {"baseline": "one-step persistence", "reference_count": train_size,
            "windows": windows, "note": "Retrospective drift, not a forecast-time feature."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--train-size", type=int, required=True)
    parser.add_argument("--window-size", type=int, required=True)
    args = parser.parse_args()
    try:
        with open(args.csv, newline="", encoding="utf-8") as handle:
            rows = [(datetime.fromisoformat(r["timestamp"].replace("Z", "+00:00")),
                     float(r["demand"])) for r in csv.DictReader(handle)]
        report = evaluate(rows, args.train_size, args.window_size)
    except (ValueError, KeyError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
