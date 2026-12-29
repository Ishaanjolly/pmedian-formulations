"""Validate Benders separation and objective bounds."""

import pytest
from importlib.util import find_spec
from itertools import combinations

import numpy as np


@pytest.mark.skipif(not find_spec("gurobipy"), reason="Gurobi is optional")
class TestBenders:
    """Validate Benders separation and objective bounds."""

    def test_distinct_and_tied_radii(self):
        """Compare Benders objectives with enumeration on tied and untied costs."""
        from pmedian.algorithms.benders import benders
        rng = np.random.default_rng(17)
        for d in [rng.integers(0, 10, (9, 6)), np.ones((5, 6)), np.zeros((4, 6))]:
            for p in [1, 2, 6]:
                best = min(d[:, s].min(axis=1).sum() for s in combinations(range(6), p))
                result = benders(d, p)
                assert best == pytest.approx(result["objective"], abs=1e-7)
                assert result["lp_bound"] <= best + 1e-6

    def test_integrality_gap(self):
        """Verify that integer cuts close the fractional gap."""
        from pmedian.algorithms.benders import benders
        i, j = np.indices((8, 8))
        d = np.where(i//4 == j//4, np.minimum(abs(i-j), 4-abs(i-j)), 5)
        assert benders(d, 3, mode="lp")["objective"] == pytest.approx(5, abs=1e-7)
        result = benders(d, 3)
        assert result["lp_bound"] == pytest.approx(5, abs=1e-7)
        assert result["objective"] == pytest.approx(6, abs=1e-7)
