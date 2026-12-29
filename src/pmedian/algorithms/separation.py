"""Distance-ordered separation for two-phase p-median Benders decomposition."""

import numpy as np


def separate_prefix(d, order, values):
    """Compute the covering distance and dual cut value for every customer.

    Parameters
    ----------
    d : ndarray
        Customer by facility distances.
    order : ndarray
        Facility indices sorted by increasing distance in each row.
    values : array_like
        Feasible master opening weights.

    Returns
    -------
    tuple of ndarray
        Covering distances and corresponding customer costs.

    Notes
    -----
    Double the scanned prefix only for customers still short of unit mass.
    Sites tied at the covering distance have zero savings.
    """
    y = np.asarray(values)
    n, m = d.shape
    radius = np.empty(n)
    costs = np.empty(n)
    rows = np.arange(n)
    width = min(16, m)
    while rows.size:
        ids = order[rows, :width]
        mass = y[ids]
        covered = mass.cumsum(axis=1) >= 1 - 1e-9
        done = covered[:, -1]
        if width == m:
            done[:] = True
        first = covered.argmax(axis=1)
        first[~covered.any(axis=1)] = width - 1
        selected = rows[done]
        r = d[selected, ids[done, first[done]]]
        radius[selected] = r
        savings = np.maximum(r[:, None] - d[selected[:, None], ids[done]], 0)
        costs[selected] = r - (savings * mass[done]).sum(axis=1)
        rows = rows[~done]
        width = min(m, 2 * width)
    return radius, costs


def greedy_sites(d, p):
    """Select sites by maximum marginal decrease in total service cost.

    Parameters
    ----------
    d : ndarray
        Customer by facility distances.
    p : int
        Number of distinct facilities to open.

    Returns
    -------
    ndarray
        Greedy facility indices.
    """
    nearest = np.full(len(d), np.inf)
    sites = []
    for _ in range(p):
        costs = np.minimum(nearest[:, None], d).sum(axis=0)
        costs[sites] = np.inf
        j = int(costs.argmin())
        sites.append(j)
        nearest = np.minimum(nearest, d[:, j])
    return np.asarray(sites)
