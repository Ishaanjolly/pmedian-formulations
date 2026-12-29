import unittest
from importlib.util import find_spec
from itertools import combinations

import numpy as np

from pmedian.datasets.synthetic import from_points, generate_points


class PointTests(unittest.TestCase):
    def test_families(self):
        for family in ("ring", "uniform", "grid", "clustered"):
            x = generate_points(8, family=family, seed=5)
            np.testing.assert_equal(x, generate_points(8, family=family, seed=5))
            self.assertEqual(x.shape, (8, 2))
        with self.assertRaises(ValueError):
            from_points(x, 9)

    @unittest.skipUnless(find_spec("sklearn"), "install the ml extra")
    def test_medoids(self):
        from pmedian.cluster import PMedianClustering
        from sklearn.base import clone
        x = generate_points(8)
        for metric in ("manhattan", "euclidean"):
            d = from_points(x, 2, metric=metric)[3]
            best = min(d[:, s].min(axis=1).sum() for s in combinations(range(8), 2))
            for kind in ("classical", "radius"):
                model = clone(PMedianClustering(2, metric=metric, formulation=kind))
                labels = model.fit_predict(x)
                self.assertAlmostEqual(model.objective_, best)
                self.assertAlmostEqual(d[np.arange(8), model.medoid_indices_[labels]].sum(), best)
                np.testing.assert_equal(labels, model.predict(x))
