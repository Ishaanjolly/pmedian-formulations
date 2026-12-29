"""Cross-check the custom search against enumeration and the adaptive LP."""

from itertools import combinations

import numpy as np
import pytest

from pmedian.datasets.synthetic import from_points, generate_points

pytest.importorskip("gurobipy")
from pmedian.algorithms.adaptive_radius import solve as adaptive
from pmedian.algorithms.zebra import solve


@pytest.mark.parametrize("p", [1, 3, 9])
@pytest.mark.parametrize("family", ["grid", "uniform"])
def test_exhaustive(p, family):
    """Verify optimality for integral and real costs with partial prefixes.

    Parameters
    ----------
    p : int
        Facility budget, including both boundary values.
    family : str
        Distribution of the nine candidate sites.
    """
    instance = from_points(generate_points(9, family=family), p)
    d = instance[3]
    optimum = min(d[:, s].min(axis=1).sum() for s in combinations(range(9), p))
    result = solve(instance, initial_radii=1)
    assert result["objective"] == pytest.approx(optimum)
    assert d[:, result["facilities"]].min(axis=1).sum() == pytest.approx(optimum)
    assert result["root_bound"] == pytest.approx(adaptive(instance, mode="lp").objective)
    assert result["nodes"] == 2 * result["branches"] + 1


def test_probes_and_restoration():
    """Exercise sibling restoration, fractional branching and the shared timeout."""
    i, j = np.indices((8, 8))
    d = np.where(i // 4 == j // 4, np.minimum(abs(i-j), 4-abs(i-j)), 5)
    instance = (8, 12, 3, d, None, None, None)
    for prefix in (1, 3):
        result = solve(instance, initial_radii=prefix)
        assert result["root_bound"] == pytest.approx(5)
        assert result["objective"] == pytest.approx(6)
        assert result["probes"] >= 2
        assert result["branches"] >= 1
    with pytest.raises(TimeoutError):
        solve(instance, timeout=1e-12)
    with pytest.raises(ValueError):
        solve(instance, initial_radii=0)


def test_fractional_tree_on_real_costs():
    """Do not round the LP bound when costs are nonintegral."""
    rng = np.random.default_rng(83)
    for _ in range(8):
        d = rng.random((9, 9))
        np.fill_diagonal(d, 0)
        instance = (9, 0, 3, d, None, None, None)
        result = solve(instance, initial_radii=1)
        best = min(d[:, s].min(axis=1).sum() for s in combinations(range(9), 3))
        assert result["objective"] == pytest.approx(best, abs=1e-7)
