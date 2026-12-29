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

    def test_enhanced_gap(self):
        """Check both phases on a strict LP gap with a fractional distance scale."""
        from pmedian.algorithms.benders import benders
        i, j = np.indices((8, 8))
        d = np.where(i//4 == j//4, np.minimum(abs(i-j), 4-abs(i-j)), 5) / 4
        lp = benders(d, 3, enhanced=True, mode="lp")
        mip = benders(d, 3, enhanced=True)
        assert lp["sites"] is None
        assert lp["objective"] == pytest.approx(1.25)
        assert mip["lp_bound"] == pytest.approx(lp["objective"])
        assert mip["objective"] == pytest.approx(1.5)
        assert mip["upper_bound"] >= mip["objective"] - 1e-6

    def test_enhanced_reductions(self):
        """Check fixing and cut removal against exhaustive rectangular instances."""
        from pmedian.algorithms.benders import benders
        rng = np.random.default_rng(63)
        totals = {"fixed": 0, "removed": 0}
        for d in [np.zeros((7, 6)), np.ones((7, 6)), *rng.integers(0, 20, (6, 7, 6))]:
            for p in (1, 2, 6):
                result = benders(d, p, enhanced=True)
                best = min(d[:, s].min(axis=1).sum() for s in combinations(range(6), p))
                assert result["objective"] == pytest.approx(best)
                for key in totals:
                    totals[key] += result[key]
        assert min(totals.values()) > 0


def test_prefix_separation():
    """Verify partial scans and distant coverage against direct fractional assignment."""
    from pmedian.algorithms.separation import separate_prefix
    rng = np.random.default_rng(51)
    d = rng.integers(0, 25, (22, 83))
    order = d.argsort(axis=1)
    for y in [np.eye(83)[0], np.full(83, 1 / 83), np.full(83, 0.04)]:
        radius, costs = separate_prefix(d, order, y)
        mass = y[order]
        assignment = np.minimum(mass, np.maximum(0, 1 - (mass.cumsum(axis=1) - mass)))
        expected = (np.sort(d, axis=1) * assignment).sum(axis=1)
        np.testing.assert_allclose(costs, expected)
        np.testing.assert_allclose(costs, radius - np.maximum(radius[:, None] - d, 0) @ y)
