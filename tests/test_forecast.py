import unittest
from shiftwatch.forecast import evaluate_rolling_origin


class RollingOriginTests(unittest.TestCase):
    def test_persistence_one_step(self):
        result = evaluate_rolling_origin([1, 2, 3, 4, 5], 3)
        self.assertEqual(result["origins"], 2)
        self.assertEqual(result["models"]["persistence"]["forecast_points"], 2)
        self.assertAlmostEqual(result["models"]["persistence"]["mae"], 1.0)

    def test_seasonal_naive_uses_prior_season(self):
        result = evaluate_rolling_origin([10, 20, 10, 20, 10, 20], 4, seasonal_period=2)
        self.assertAlmostEqual(result["models"]["seasonal_naive"]["mae"], 0.0)

    def test_multistep_counts(self):
        result = evaluate_rolling_origin([1, 2, 3, 4, 5, 6], 3, horizon=2, step=2)
        self.assertEqual(result["origins"], 1)
        self.assertEqual(result["models"]["persistence"]["forecast_points"], 2)

    def test_rejects_invalid_parameters(self):
        for kwargs in ({"initial_train_size": 1}, {"initial_train_size": 3, "horizon": 0},
                       {"initial_train_size": 3, "seasonal_period": 4}):
            with self.assertRaises(ValueError):
                evaluate_rolling_origin([1, 2, 3, 4, 5], **kwargs)

    def test_rejects_nonfinite_series(self):
        with self.assertRaises(ValueError):
            evaluate_rolling_origin([1, float("nan"), 3, 4], 2)


if __name__ == "__main__":
    unittest.main()
