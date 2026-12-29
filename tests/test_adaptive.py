"""Exercise adaptive generation against independent full formulations."""

from itertools import combinations

import numpy as np
import pytest

from pmedian.datasets.synthetic import from_points, generate_points
from pmedian.solvers.highs import p_median, p_median_reformulation

pytest.importorskip("gurobipy")
from pmedian.algorithms.adaptive_radius import solve


@pytest.mark.parametrize("mode", ["lp", "integer"])
@pytest.mark.parametrize("initial", [1, 99])
@pytest.mark.parametrize("family", ["grid", "clustered"])
def test_full_equivalence(mode, initial, family):
    """Compare adaptive prefixes with full HiGHS solves and enumeration.

    Parameters
    ----------
    mode : str
        Requested opening domain.
    initial : int
        Number of initial thresholds per customer.
    family : str
        Coordinate distribution used for the cost matrix.
    """
    instance = from_points(generate_points(10, seed=9, family=family), 3)
    result = solve(instance, mode=mode, initial_radii=initial)
    for full in (p_median, p_median_reformulation):
        assert result.objective == pytest.approx(full(*instance, mode=mode)[1], abs=1e-6)
    assert np.all(np.diff(result.bounds) >= -1e-6)
    assert result.generated_radii <= result.full_radii
    if initial == 99:
        assert result.generated_radii == result.full_radii
    if mode == "integer":
        d = instance[3]
        optimum = min(d[:, sites].min(axis=1).sum() for sites in combinations(range(10), 3))
        assert result.objective == pytest.approx(optimum)
        assert len(result.facilities) == 3
    else:
        assert result.facilities is None
        assert sum(result.weights) == pytest.approx(3)


def test_omitted_costs_and_ties():
    """Check a strict initial underestimate and zero-cost instances."""
    instance = from_points([[0], [1], [2], [8], [8]], 1)
    result = solve(instance, initial_radii=1)
    assert result.bounds[0] < result.objective
    assert result.generation_rounds > 2
    assert result.objective == 15
    for points, p in [([[1], [1]], 1), ([[1]], 1), ([[1], [2]], 2)]:
        assert solve(from_points(points, p)).objective == 0


def test_fractional_mass():
    """Require a valid LP certificate even when no site is fully open."""
    i, j = np.indices((8, 8))
    d = np.where(i // 4 == j // 4, np.minimum(abs(i-j), 4-abs(i-j)), 5)
    instance = (8, 12, 3, d, None, None, None)
    lp = solve(instance, mode="lp", initial_radii=1)
    assert lp.objective == pytest.approx(5)
    assert any(0 < w < 1 for w in lp.weights)
    assert solve(instance, mode="integer", initial_radii=1).objective == pytest.approx(6)


def test_invalid_options_and_timeout():
    """Reject invalid inputs and never return a partial optimum on timeout."""
    instance = from_points([[0], [2]], 1)
    for options in (dict(mode="other"), dict(initial_radii=0), dict(timeout=0)):
        with pytest.raises(ValueError):
            solve(instance, **options)
    with pytest.raises(TimeoutError):
        solve(instance, timeout=1e-12)
