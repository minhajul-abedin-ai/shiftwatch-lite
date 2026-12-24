import unittest

from shiftwatch.rolling import rolling_origin_baselines


class RollingOriginTests(unittest.TestCase):
    def test_compares_one_step_persistence_and_seasonal(self):
        result = rolling_origin_baselines([10, 20, 30, 40, 11, 21, 31, 41], 4, 4)
        self.assertEqual(result["origins"], 4)
        self.assertEqual(result["persistence"]["forecasts"], [40, 11, 21, 31])
        self.assertEqual(result["seasonal_naive"]["forecasts"], [10, 20, 30, 40])
        self.assertEqual(result["seasonal_naive"]["mae"], 1.0)

    def test_expanding_window_reuses_observed_values(self):
        result = rolling_origin_baselines([1, 2, 1, 2, 3, 4, 3, 4], 4, 2)
        self.assertEqual(result["seasonal_naive"]["forecasts"], [1, 2, 3, 4])

    def test_rejects_invalid_sizes(self):
        for initial, season, values in [
            (1, 2, [1, 2, 3]), (3, 0, [1, 2, 3, 4]),
            (4, 2, [1, 2, 3, 4]), (True, 1, [1, 2, 3]),
        ]:
            with self.subTest(initial=initial, season=season):
                with self.assertRaises(ValueError):
                    rolling_origin_baselines(values, initial, season)

    def test_rejects_invalid_demand(self):
        for values in ([1, 2, -1], [1, float("nan"), 3],
                       [1, float("inf"), 3], [1, True, 3]):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    rolling_origin_baselines(values, 2, 1)


if __name__ == "__main__":
    unittest.main()
