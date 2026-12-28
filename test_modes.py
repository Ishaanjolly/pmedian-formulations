import unittest
from itertools import combinations

from importlib.util import find_spec


class ModeTests(unittest.TestCase):
    @unittest.skipUnless(find_spec("gurobipy"), "Gurobi is optional")
    def test_gurobi(self):
        from Base_P_median_model import p_median
        from Reformulation_model import p_median_reformulation
        self.check_gap(p_median, p_median_reformulation)

    @unittest.skipUnless(find_spec("highspy"), "HiGHS is optional")
    def test_highs(self):
        from highs_models import p_median, p_median_reformulation
        self.check_gap(p_median, p_median_reformulation)

    def check_gap(self, p_median, p_median_reformulation):
        # Two four-cycles. Three fractional openings can cover every node
        # within distance one, while three whole openings cannot.
        def distance(i, j):
            if i // 4 != j // 4:
                return 5
            return min(abs(i - j), 4 - abs(i - j))

        d = [[distance(i, j) for j in range(8)] for i in range(8)]
        levels = [sorted(set(row)) for row in d]
        args = (8, 12, 3, d, levels, list(map(len, levels)), levels[-1])

        def cost(sites):
            return sum(min(row[j] for j in sites) for row in d)

        optimum = min(cost(s) for s in combinations(range(8), 3))
        for model in (p_median, p_median_reformulation):
            with self.subTest(model=model.__name__):
                _, bound, _, weights = model(*args)
                _, objective, _, sites = model(*args, mode="integer")
                self.assertAlmostEqual(bound, 5)
                self.assertAlmostEqual(sum(weights.values()), 3)
                self.assertTrue(any(0 < w < 1 for w in weights.values()))
                self.assertLess(bound, objective)
                self.assertAlmostEqual(objective, optimum)
                self.assertEqual(len(sites), 3)
                self.assertEqual(cost(sites), optimum)
                with self.assertRaises(ValueError):
                    model(*args, mode="unknown")
