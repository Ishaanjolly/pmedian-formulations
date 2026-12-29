"""Check ZEBRA branching decisions independently of Gurobi."""

import numpy as np
import pytest

from pmedian.algorithms.branching import Reliability, score


def test_scores_and_directional_history():
    """Check both score modes and directional normalization."""
    assert score(0, 10, True) == pytest.approx(0.01)
    assert score(2, 12, False) == pytest.approx(2.1)
    rule = Reliability(100)
    assert rule.threshold == 4
    rule.observe(2, 0, 0.25, 1)
    rule.observe(2, 1, 0.25, 6)
    np.testing.assert_equal(rule.total[2], [4, 8])


def test_dynamic_lookahead_and_reliability():
    """Reward a late improvement, then reduce lookahead after a plateau."""
    rule = Reliability(100)
    x = np.zeros(100)
    x[:3] = 0.5
    assert rule.choose(x, lambda j: [(1, 1), (0, 0), (4, 4)][j]) == 2
    assert rule.lookahead == 3
    for _ in range(rule.threshold):
        for j in range(3):
            for side in (0, 1):
                rule.observe(j, side, 0.5, j + 1)
    assert rule.choose(x, lambda j: pytest.fail("Reliable sites need no probes")) == 2
    assert rule.lookahead == 2
    assert rule.reliable_choices == 1
    assert rule.probes == 6


def test_benchmark_verification():
    """Reject invalid site decisions, tree counts and timing ratios."""
    from benchmarks.audit_zebra import verify
    from pmedian.datasets.synthetic import from_points

    instance = from_points([[0], [5819]], 1)
    row = dict(instance="pmed1", n=2, p=1, optimum=5819, root_bound=5819,
               adaptive_sites=[0], zebra_sites=[1], adaptive_seconds=2, zebra_seconds=1,
               adaptive_over_zebra=2, nodes=1, branches=0, zebra_lp_solves=1,
               reliable_choices=0, limited_probes=0, probes=0)
    verify(row, instance, 5819)
    for invalid in (dict(zebra_sites=[2]), dict(nodes=2), dict(adaptive_over_zebra=0)):
        with pytest.raises(ValueError):
            verify(dict(row, **invalid), instance, 5819)
