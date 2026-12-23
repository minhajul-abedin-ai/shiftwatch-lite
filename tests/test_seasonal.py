import unittest
from shiftwatch.seasonal import seasonal_naive


class SeasonalNaiveTests(unittest.TestCase):
    def test_repeats_previous_season(self):
        result = seasonal_naive([10, 20, 30, 40, 11, 21, 31, 41], 4, 4)
        self.assertEqual(result["forecasts"], [10, 20, 30, 40])
        self.assertEqual(result["mae"], 1.0)

    def test_rolling_test_observations_can_be_reused_next_season(self):
        result = seasonal_naive([1, 2, 1, 2, 3, 4, 3, 4], 4, 2)
        self.assertEqual(result["forecasts"], [1.0, 2.0, 3.0, 4.0])

    def test_rejects_invalid_configuration(self):
        for train, season in [(1, 2), (3, 0), (True, 1), (2, False)]:
            with self.subTest(train=train, season=season):
                with self.assertRaises(ValueError):
                    seasonal_naive([1, 2, 3, 4], train, season)

    def test_rejects_invalid_values(self):
        for values in ([1, 2, -1, 4], [1, 2, float("nan"), 4],
                       [1, 2, float("inf"), 4], [1, True, 3, 4]):
            with self.subTest(values=values):
                with self.assertRaises(ValueError):
                    seasonal_naive(values, 2, 1)


if __name__ == "__main__":
    unittest.main()
