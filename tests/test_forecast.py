import unittest
from datetime import datetime, timedelta, timezone
from shiftwatch.forecast import evaluate


def rows(values):
    start = datetime(2020, 1, 1, tzinfo=timezone.utc)
    return [(start + timedelta(hours=i), v) for i, v in enumerate(values)]


class ForecastTests(unittest.TestCase):
    def test_persistence_and_partial_window(self):
        result = evaluate(rows([1, 2, 4, 7, 8]), 2, 2)
        self.assertEqual([w["mae"] for w in result["windows"]], [2.5, 1])
        self.assertEqual([w["count"] for w in result["windows"]], [2, 1])

    def test_future_cannot_change_earlier_window(self):
        a = evaluate(rows([1, 2, 4, 7, 8]), 2, 2)
        b = evaluate(rows([1, 2, 4, 7, 800]), 2, 2)
        self.assertEqual(a["windows"][0], b["windows"][0])

    def test_reject_gap_duplicate_and_nonfinite(self):
        valid = rows([1, 2, 3, 4])
        for bad in [valid[:2] + valid[3:], valid[:2] + valid[1:],
                    rows([1, 2, float("nan")])]:
            with self.assertRaises(ValueError):
                evaluate(bad, 2, 2)
