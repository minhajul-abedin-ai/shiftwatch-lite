import json
import math
import tempfile
import unittest
from pathlib import Path

from shiftwatch.rolling import read_series, rolling_origin_baselines


class RollingOriginTests(unittest.TestCase):
    def test_persistence_and_seasonal_forecasts(self):
        result = rolling_origin_baselines([10, 20, 30, 40, 11, 21, 31, 41], 4, 4)
        self.assertEqual(result["persistence"]["forecasts"], [40, 11, 21, 31])
        self.assertEqual(result["seasonal_naive"]["forecasts"], [10, 20, 30, 40])
        self.assertEqual(result["seasonal_naive"]["mae"], 1.0)
        self.assertEqual(result["seasonal_naive"]["rmse"], 1.0)

    def test_actuals_become_available_at_later_origins(self):
        result = rolling_origin_baselines([1, 2, 1, 2, 3, 4, 3, 4], 4, 2)
        self.assertEqual(result["seasonal_naive"]["forecasts"], [1, 2, 3, 4])

    def test_rejects_negative_demand(self):
        with self.assertRaisesRegex(ValueError, "finite nonnegative"):
            rolling_origin_baselines([1, -0.1, 3], 2, 1)

    def test_large_finite_demands_produce_finite_metrics(self):
        result = rolling_origin_baselines([1e308, 0.0], 1, 1)
        for model in ("persistence", "seasonal_naive"):
            self.assertTrue(math.isfinite(result[model]["mae"]))
            self.assertTrue(math.isfinite(result[model]["rmse"]))
            self.assertEqual(result[model]["mae"], 1e308)
            self.assertEqual(result[model]["rmse"], 1e308)
        json.dumps(result, allow_nan=False)

    def test_rejects_invalid_sizes_and_values(self):
        invalid = [
            ([1, 2, 3], 1, 2), ([1, 2, 3, 4], 3, 0),
            ([1, 2, 3, 4], 4, 2), ([1, 2, 3], True, 1),
            ([1, 2, float("nan")], 2, 1), ([1, -float("inf"), 3], 2, 1),
            ([1, True, 3], 2, 1),
        ]
        for values, initial, season in invalid:
            with self.subTest(values=values, initial=initial, season=season):
                with self.assertRaises(ValueError):
                    rolling_origin_baselines(values, initial, season)

    def test_csv_reader_and_json_are_reproducible(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "demand.csv"
            source.write_text("demand\n1\n2\n1\n2\n3\n4\n", encoding="utf-8")
            values = read_series(source, "demand")
            first = rolling_origin_baselines(values, 2, 2)
            second = rolling_origin_baselines(read_series(source, "demand"), 2, 2)
            self.assertEqual(json.dumps(first, sort_keys=True), json.dumps(second, sort_keys=True))

    def test_csv_reader_rejects_missing_column_and_bad_value(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "bad.csv"
            source.write_text("load\n1\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_series(source, "demand")
            source.write_text("demand\nnot-a-number\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_series(source, "demand")


if __name__ == "__main__":
    unittest.main()
