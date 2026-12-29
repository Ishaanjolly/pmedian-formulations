import unittest
from importlib.util import find_spec

from pmedian.datasets.synthetic import from_points


@unittest.skipUnless(find_spec("gurobipy"), "Gurobi is optional")
class LagrangianTests(unittest.TestCase):
    def test_final_radius_is_priced(self):
        from pmedian.algorithms.lagrangian import p_median_lagrangian
        n, _, p, d, levels, counts, _ = from_points([[0], [3]], 1)
        model, _, _ = p_median_lagrangian(n, p, d, levels, counts, {0: {1: 2}, 1: {1: 2}})
        with model:
            model.optimize()
            self.assertAlmostEqual(model.ObjVal, 2)

    def test_bounds_including_zero_cost(self):
        from pmedian.algorithms.lagrangian import subgradient_optimization
        n, _, _, d, levels, counts, _ = from_points([[0], [1], [3]], 1)
        for p, optimum in [(1, 3), (3, 0)]:
            bounds = subgradient_optimization(counts, n, p, d, levels, max_iter=5)
            self.assertLessEqual(max(bounds), optimum + 1e-6)
