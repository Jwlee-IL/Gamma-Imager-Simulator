"""Independent fit and ratio-of-means oracles; unittest needs no third-party test framework.

Array inputs use the numerical dependency already required by the production fitter.
"""
import unittest
import math
import pathlib
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import cascade_fit
import aggregate

class F5KnownAnswerTests(unittest.TestCase):

    def test_poisson_known_slope_with_unequal_exposures(self):
        # mu = exposure * 3 * exp(2*x); all four responses are exact integers.
        x = cascade_fit.np.log([1.0, 2.0, 4.0, 8.0])
        a, b, cov, dev, pearson = cascade_fit.poisson_fit(x, cascade_fit.np.array([6.0, 60.0, 144.0, 1344.0]), cascade_fit.np.log([2.0, 5.0, 3.0, 7.0]))
        self.assertTrue(math.isclose(a, cascade_fit.np.log(3), rel_tol=0, abs_tol=1e-12))
        self.assertTrue(math.isclose(b, 2, rel_tol=0, abs_tol=1e-12))
        self.assertTrue(math.isclose(dev, 0, rel_tol=0, abs_tol=1e-10))

    def test_maskfab_ratio_of_seed_means_has_40um_boundary(self):
        # Ratio of means is 6/5=1.2; mean of ratios exceeds the 1.25 gate.
        e = aggregate.Ensemble()
        for seed, baseline, forty in [(11, 1, 2), (29, 3, 4), (47, 11, 12)]:
            e.add('maskfab/maskfab.csv/0/rms_mm', seed, baseline)
            e.add('maskfab/maskfab.csv/40/rms_mm', seed, forty)
            e.add('maskfab/maskfab.csv/80/rms_mm', seed, baseline + 3)
        aggregate.derive(e)
        rows = {r['key']: r for r, _ in aggregate.summarise(e, lambda k: [11, 29, 47])}
        ratio = rows['maskfab/maskfab.csv/40/rms_mm']['mean'] / rows['maskfab/maskfab.csv/0/rms_mm']['mean']
        self.assertEqual(ratio, 1.2)
        self.assertLessEqual(ratio, 1.25)
        self.assertEqual(rows['maskfab/maskfab.csv/80/rms_mm']['mean'] / rows['maskfab/maskfab.csv/0/rms_mm']['mean'], 1.6)
