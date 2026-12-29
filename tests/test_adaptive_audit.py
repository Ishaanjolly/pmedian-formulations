"""Check the adaptive certificate reader independently of solver bindings."""

import pytest

from benchmarks.audit_adaptive import reprice
from pmedian.datasets.synthetic import from_points


@pytest.mark.parametrize("weights, cost", [({"1": 1}, 2), ({"0": 0.5, "2": 0.5}, 3)])
def test_reprice(weights, cost):
    """Verify fractional and integral demand allocation and reject bad bounds.

    Parameters
    ----------
    weights : dict
        Sparse site opening weights for three points on a line.
    cost : float
        Correct total cost of the fixed openings.
    """
    instance = from_points([[0], [1], [2]], 1)
    row = dict(n=3, p=1, mode="lp", generated=5, full=5, initial_radii=1, rounds=1)
    certificate = dict(openings=weights, active=[2, 1, 2], bounds=[cost])
    assert reprice(instance, row, certificate) == cost
    with pytest.raises(ValueError, match="optimum"):
        reprice(instance, row, dict(certificate, bounds=[cost-1]))
    if len(weights) > 1:
        with pytest.raises(ValueError, match="integrality"):
            reprice(instance, dict(row, mode="integer"), certificate)
        with pytest.raises(ValueError, match="Coverage"):
            reprice(instance, dict(row, generated=4), dict(certificate, active=[1, 1, 2]))
