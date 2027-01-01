import math
import unittest
from shiftwatch import drift_report, psi, js_divergence


class DriftTests(unittest.TestCase):
    def test_identical(self):
        r = drift_report(range(100), range(100))
        self.assertAlmostEqual(r['psi'], 0)
        self.assertAlmostEqual(r['js_divergence_nats'], 0)

    def test_shift(self):
        r = drift_report(range(100), range(100, 200))
        self.assertGreater(r['psi'], 0)
        self.assertGreater(r['js_divergence_nats'], 0)
        self.assertLessEqual(r['js_divergence_nats'], math.log(2))

    def test_constant_reference(self):
        r = drift_report([5] * 20, [6] * 20)
        self.assertEqual(r['effective_bins'], 2)

    def test_invalid_values(self):
        for bad in ([float('nan')], [True], []):
            with self.assertRaises(ValueError):
                drift_report(bad, [1])

    def test_invalid_probability(self):
        with self.assertRaises(ValueError):
            psi([0, 0], [1, 0])
        with self.assertRaises(ValueError):
            js_divergence([1], [1, 2])

    def test_bins(self):
        with self.assertRaises(ValueError):
            drift_report([1, 2], [1, 2], n_bins=1)

    def test_out_of_reference_range_count_and_rate(self):
        report = drift_report([10, 11, 12, 13], [9, 10, 13, 14], n_bins=2)
        self.assertEqual(report['reference_min'], 10.0)
        self.assertEqual(report['reference_max'], 13.0)
        self.assertEqual(report['out_of_reference_range_count'], 2)
        self.assertAlmostEqual(report['out_of_reference_range_rate'], 0.5)

    def test_reference_boundaries_are_not_out_of_range(self):
        report = drift_report([10, 11, 12, 13], [10, 11, 12, 13], n_bins=2)
        self.assertEqual(report['out_of_reference_range_count'], 0)
        self.assertEqual(report['out_of_reference_range_rate'], 0.0)

    def test_out_of_range_uses_current_sample_denominator(self):
        report = drift_report([0, 1, 2], [-1, 0, 1, 2, 3], n_bins=2)
        self.assertEqual(report['out_of_reference_range_count'], 2)
        self.assertAlmostEqual(report['out_of_reference_range_rate'], 2 / 5)


if __name__ == '__main__':
    unittest.main()
