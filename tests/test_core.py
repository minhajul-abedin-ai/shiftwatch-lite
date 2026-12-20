import math
import unittest
from shiftwatch import drift_report, psi, js_divergence

class DriftTests(unittest.TestCase):
    def test_identical(self):
        r = drift_report(range(100), range(100))
        self.assertAlmostEqual(r['psi'], 0)
        self.assertAlmostEqual(r['js_divergence_nats'], 0)

    def test_shift(self):
        r = drift_report(range(100), range(100,200))
        self.assertGreater(r['psi'], 0)
        self.assertGreater(r['js_divergence_nats'], 0)
        self.assertLessEqual(r['js_divergence_nats'], math.log(2))

    def test_constant_reference(self):
        r = drift_report([5]*20, [6]*20)
        self.assertEqual(r['effective_bins'], 2)

    def test_invalid_values(self):
        for bad in ([float('nan')], [True], []):
            with self.assertRaises(ValueError):
                drift_report(bad, [1])

    def test_oversized_integer_observation_is_validation_error(self):
        # Converting a valid Python int beyond float range raises OverflowError.
        huge = 10 ** 400
        for sample in ([huge], [-huge]):
            with self.subTest(sample=sample[0]):
                with self.assertRaises(ValueError):
                    drift_report(sample, [1.0])
                with self.assertRaises(ValueError):
                    drift_report([1.0], sample)

    def test_invalid_probability(self):
        with self.assertRaises(ValueError):
            psi([0,0],[1,0])
        with self.assertRaises(ValueError):
            js_divergence([1],[1,2])

    def test_large_finite_probability_masses(self):
        reference = [1e308, 1e308]
        current = [1e308, 0.0]
        self.assertGreater(psi(reference, current), 0)
        self.assertGreater(js_divergence(reference, current), 0)
        self.assertAlmostEqual(psi(reference, reference), 0)
        self.assertAlmostEqual(js_divergence(reference, reference), 0)

    def test_subnormal_probability_masses(self):
        # Smallest positive subnormal: summing or scaling must not erase drift.
        tiny = math.ulp(0.0)
        reference = [tiny, tiny]
        current = [tiny, 0.0]
        self.assertGreater(psi(reference, current), 0)
        self.assertGreater(js_divergence(reference, current), 0)
        self.assertAlmostEqual(psi(reference, reference), 0)
        self.assertAlmostEqual(js_divergence(reference, reference), 0)

    def test_minimum_positive_smoothing_stays_finite(self):
        # x/y overflows for the smallest positive float even though PSI is finite.
        epsilon = math.ulp(0.0)
        result = psi([1.0, 0.0], [0.0, 1.0], epsilon=epsilon)
        self.assertTrue(math.isfinite(result))
        self.assertGreater(result, 0)
        self.assertTrue(math.isfinite(js_divergence([1.0, 0.0], [0.0, 1.0], epsilon=epsilon)))

    def test_invalid_probability_mass_types_and_oversized_integers(self):
        invalid = (True, "1", 10 ** 400, -(10 ** 400))
        for value in invalid:
            with self.subTest(value_type=type(value).__name__, value=value if isinstance(value, (bool, str)) else "large integer"):
                for metric in (psi, js_divergence):
                    with self.assertRaisesRegex(ValueError, "finite and nonnegative"):
                        metric([value, 1], [1, 1])
                    with self.assertRaisesRegex(ValueError, "finite and nonnegative"):
                        metric([1, 1], [value, 1])

    def test_invalid_smoothing_parameters(self):
        for epsilon in (0.0, -1e-6, 1.0, float('nan'), float('inf')):
            with self.subTest(epsilon=epsilon):
                with self.assertRaises(ValueError):
                    psi([1.0, 0.0], [0.0, 1.0], epsilon=epsilon)
                with self.assertRaises(ValueError):
                    js_divergence([1.0, 0.0], [0.0, 1.0], epsilon=epsilon)

    def test_long_sparse_vectors_extreme_smoothing(self):
        # Thousands of bins must preserve finite, symmetric drift metrics.
        n = 4096
        reference = [1.0] + [0.0] * (n - 1)
        current = [0.0, 1.0] + [0.0] * (n - 2)
        for epsilon in (math.ulp(0.0), math.nextafter(1.0, 0.0)):
            with self.subTest(epsilon=epsilon):
                p = psi(reference, current, epsilon=epsilon)
                j = js_divergence(reference, current, epsilon=epsilon)
                self.assertTrue(math.isfinite(p))
                self.assertGreater(p, 0)
                self.assertTrue(math.isfinite(j))
                self.assertGreater(j, 0)
                self.assertLessEqual(j, math.log(2))
                self.assertAlmostEqual(p, psi(current, reference, epsilon=epsilon))
                self.assertAlmostEqual(j, js_divergence(current, reference, epsilon=epsilon))
                self.assertAlmostEqual(psi(reference, reference, epsilon=epsilon), 0)
                self.assertAlmostEqual(js_divergence(reference, reference, epsilon=epsilon), 0)

    def test_seeded_extreme_dynamic_range_invariants(self):
        # Reproducible small sample of the independent numerical stress audit.
        import random
        rng = random.Random(20261201)
        for n in (2, 3, 10, 100):
            for case in range(16):
                reference = [10.0 ** rng.uniform(-320, 308) for _ in range(n)]
                current = [10.0 ** rng.uniform(-320, 308) for _ in range(n)]
                for epsilon in (math.ulp(0.0), 1e-6, math.nextafter(1.0, 0.0)):
                    with self.subTest(n=n, case=case, epsilon=epsilon):
                        p = psi(reference, current, epsilon=epsilon)
                        j = js_divergence(reference, current, epsilon=epsilon)
                        self.assertTrue(math.isfinite(p))
                        self.assertGreaterEqual(p, -1e-12)
                        self.assertTrue(math.isfinite(j))
                        self.assertGreaterEqual(j, -1e-12)
                        self.assertLessEqual(j, math.log(2) + 1e-12)

    def test_common_scale_invariance_across_extreme_magnitudes(self):
        # A probability mass vector represents proportions, not absolute units.
        reference = [1.0, 2.0, 3.0]
        current = [3.0, 2.0, 1.0]
        baseline_psi = psi(reference, current)
        baseline_js = js_divergence(reference, current)
        for factor in (1e-200, 1e-100, 1e100, 1e200):
            with self.subTest(factor=factor):
                scaled_reference = [factor * x for x in reference]
                scaled_current = [factor * x for x in current]
                self.assertAlmostEqual(psi(scaled_reference, scaled_current), baseline_psi, places=12)
                self.assertAlmostEqual(js_divergence(scaled_reference, scaled_current), baseline_js, places=12)

    def test_js_near_identical_nonnegative(self):
        # Previously returned about -1.11e-16 from floating-point cancellation.
        reference = [0.8763676264726689, 0.3146778807984779]
        current = [0.8763676264729413, 0.31467788079841225]
        self.assertGreaterEqual(js_divergence(reference, current), 0.0)

    def test_duplicate_heavy_reference_detects_lost_rare_value(self):
        # Right-side binning previously grouped both 0 and 1 into one bin.
        reference = [0.0] * 99 + [1.0]
        current = [0.0] * 100
        report = drift_report(reference, current, n_bins=10)
        self.assertEqual(report['bin_edges'], [0.0])
        self.assertEqual(report['reference_proportions'], [0.99, 0.01])
        self.assertEqual(report['current_proportions'], [1.0, 0.0])
        self.assertGreater(report['psi'], 0.0)
        self.assertGreater(report['js_divergence_nats'], 0.0)

    def test_exact_quantile_edges_use_lower_bin(self):
        # For a distinct-value reference, equality with an edge belongs below it.
        reference = [0.0, 1.0, 2.0, 3.0, 4.0]
        report = drift_report(reference, [1.0, 2.0, 3.0], n_bins=4)
        self.assertEqual(report['bin_edges'], [1.0, 2.0, 3.0])
        self.assertEqual(report['reference_proportions'], [0.4, 0.2, 0.2, 0.2])
        self.assertEqual(report['current_proportions'], [1 / 3, 1 / 3, 1 / 3, 0.0])
        self.assertGreater(report['psi'], 0.0)
        self.assertGreater(report['js_divergence_nats'], 0.0)

    def test_subnormal_quantile_edges_preserve_reference_range(self):
        # A weighted sum of identical minimum subnormals rounds to zero.
        tiny = math.ulp(0.0)
        for reference, current, expected_edge in (
            ([tiny, tiny], [2 * tiny], tiny),
            ([-tiny, -tiny], [0.0], -tiny),
        ):
            with self.subTest(reference=reference):
                report = drift_report(reference, current, n_bins=2)
                self.assertEqual(report['bin_edges'], [expected_edge])
                self.assertEqual(report['reference_proportions'], [1.0, 0.0])
                self.assertEqual(report['current_proportions'], [0.0, 1.0])
                self.assertGreater(report['psi'], 0.0)

    def test_bins(self):
        with self.assertRaises(ValueError):
            drift_report([1,2],[1,2], n_bins=1)

if __name__ == '__main__':
    unittest.main()
