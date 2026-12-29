"""Directional pseudocosts and dynamic reliability branching for facility openings."""

from math import ceil, log10

import numpy as np


def score(down, up, product):
    """Combine predicted objective gains for fixing a site closed or open.

    Parameters
    ----------
    down : float
        Bound gain when closing the site.
    up : float
        Bound gain when opening the site.
    product : bool
        Use a floored product instead of weighting the weaker gain at 99%.

    Returns
    -------
    float
        Candidate priority, with larger scores preferred.
    """
    if product:
        return max(down, 0.001) * max(up, 0.001)
    return 0.99 * min(down, up) + 0.01 * max(down, up)


class Reliability:
    """Track pseudocost history and adapt the number of candidates examined.

    Parameters
    ----------
    n : int
        Number of potential facilities.
    """

    def __init__(self, n):
        """Initialize independent histories for the two branching directions.

        Parameters
        ----------
        n : int
            Number of facility decisions.
        """
        self.threshold = max(1, int(log10(n)**2))
        self.lookahead = ceil(self.threshold / 2)
        self.minimum = max(1, self.lookahead // 2)
        self.maximum = 2 * self.lookahead
        self.count = np.zeros((n, 2), dtype=int)
        self.total = np.zeros((n, 2))
        self.probes = self.reliable_choices = self.branches = 0

    def observe(self, site, side, value, gain):
        """Record bound improvement per unit change in opening mass.

        Parameters
        ----------
        site : int
            Facility index.
        side : int
            Child fixing, zero or one.
        value : float
            Fractional parent opening.
        gain : float
            Child lower bound minus the parent lower bound.
        """
        self.total[site, side] += max(0, gain) / abs(side - value)
        self.count[site, side] += 1

    def choose(self, weights, probe):
        """Rank fractional sites, probing candidates with insufficient history.

        Parameters
        ----------
        weights : numpy.ndarray
            Parent opening weights in site order.
        probe : callable
            Return estimated down and up gains for a site, or None for
            individual directions without a usable estimate.

        Returns
        -------
        int
            Index of the selected fractional facility.
        """
        candidates = np.flatnonzero((weights > 1e-7) & (weights < 1 - 1e-7))
        if not len(candidates):
            raise ValueError("No fractional sites")
        means = self.total / np.maximum(1, self.count)
        for side in (0, 1):
            known = self.count[:, side] > 0
            means[~known, side] = means[known, side].mean() if known.any() else 1.0
        gains = {j: (weights[j] * means[j, 0], (1 - weights[j]) * means[j, 1])
                 for j in candidates}
        product = all(score(*pair, True) >= 1 + 1e-6 for pair in gains.values())
        priority = {j: score(*pair, product) for j, pair in gains.items()}
        ranking = sorted(priority, key=priority.get, reverse=True)
        reliable = {j for j in ranking if self.count[j].min() >= self.threshold}
        best = next((j for j in ranking if j in reliable), None)
        high = priority.get(best, -1)
        stale = 0
        for index, j in enumerate(ranking):
            if j not in reliable:
                measured = probe(j)
                self.probes += 2
                for side, gain in enumerate(measured):
                    if gain is not None:
                        self.observe(j, side, weights[j], gain)
                usable = [g for g in measured if g is not None]
                pair = (usable[0], usable[-1]) if usable else gains[j]
                current = score(*pair, product)
                if current > high + 1e-6:
                    best, high = j, current
                    if index and stale == self.lookahead - 1:
                        self.lookahead = min(self.maximum, self.lookahead + 1)
                    stale = 0
                    continue
            stale += 1
            if stale >= self.lookahead:
                self.lookahead = max(self.minimum, self.lookahead - 1)
                break
        self.branches += 1
        self.reliable_choices += int(best in reliable)
        return int(best)
