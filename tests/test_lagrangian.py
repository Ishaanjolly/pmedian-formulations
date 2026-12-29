"""Check the experimental Lagrangian dual."""

import pytest
from importlib.util import find_spec

from pmedian.datasets.synthetic import from_points


@pytest.mark.skipif(not find_spec("gurobipy"), reason="Gurobi is optional")
class TestLagrangian:
    """Check the experimental Lagrangian dual."""

    def test_final_radius_is_priced(self):
        """Include the last distance increment in the relaxed objective."""
        from pmedian.algorithms.lagrangian import p_median_lagrangian
        n, _, p, d, levels, counts, _ = from_points([[0], [3]], 1)
        model, _, _ = p_median_lagrangian(n, p, d, levels, counts, {0: {1: 2}, 1: {1: 2}})
        with model:
            model.optimize()
            assert model.ObjVal == pytest.approx(2, abs=1e-7)

    def test_bounds_including_zero_cost(self):
        """Check lower bounds when all sites can open."""
        from pmedian.algorithms.lagrangian import subgradient_optimization
        n, _, _, d, levels, counts, _ = from_points([[0], [1], [3]], 1)
        for p, optimum in [(1, 3), (3, 0)]:
            bounds = subgradient_optimization(counts, n, p, d, levels, max_iter=5)
            assert max(bounds) <= optimum + 1e-6
