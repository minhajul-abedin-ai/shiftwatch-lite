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

    def test_reject_naive_timestamp_and_negative_demand(self):
        naive = [(datetime(2020, 1, 1) + timedelta(hours=i), v)
                 for i, v in enumerate([1, 2, 3])]
        with self.assertRaises(ValueError):
            evaluate(naive, 2, 1)
        with self.assertRaises(ValueError):
            evaluate(rows([1, 2, -1]), 2, 1)

    def test_reject_non_numeric_and_boolean_demand(self):
        for invalid in ("3", True, None):
            with self.subTest(invalid=invalid):
                bad = rows([1, 2, 3])
                bad[-1] = (bad[-1][0], invalid)
                with self.assertRaises(ValueError):
                    evaluate(bad, 2, 1)

    def test_reject_oversized_integer_demand(self):
        with self.assertRaises(ValueError):
            evaluate(rows([1, 2, 10 ** 1000]), 2, 1)

    def test_reject_boolean_or_non_integer_window_sizes(self):
        for train_size, window_size in ((True, 1), (2, True), (2.0, 1)):
            with self.subTest(train_size=train_size, window_size=window_size):
                with self.assertRaises(ValueError):
                    evaluate(rows([1, 2, 3]), train_size, window_size)

    def test_reject_invalid_window_configuration(self):
        with self.assertRaises(ValueError):
            evaluate(rows([1, 2, 3]), 1, 1)
        with self.assertRaises(ValueError):
            evaluate(rows([1, 2, 3]), 2, 0)
