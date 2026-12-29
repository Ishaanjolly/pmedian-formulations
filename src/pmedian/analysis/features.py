"""Structural counts for the models before presolve (excluding variable bounds)."""

import numpy as np


def features(d, p):
    """Count variables, rows and matrix nonzeros before presolve.

    Parameters
    ----------
    d : array_like of shape (n, n)
        Nonnegative customer-to-site distances with zero diagonal.
    p : int
        Number of facilities to open.

    Returns
    -------
    dict
        Geometry statistics, auxiliary variable reduction and model sizes
        before presolve.

    Raises
    ------
    ValueError
        Distances are invalid or the diagonal is nonzero.
    """
    d = np.asarray(d)
    n = len(d)
    if d.shape != (n, n) or n == 0 or not np.isfinite(d).all() or d.min() < 0 or np.any(d.diagonal()):
        raise ValueError("Use a finite nonnegative square cost matrix with zero diagonal")
    counts = [np.unique(row, return_counts=True)[1] for row in d]
    r = sum(len(c) - 1 for c in counts)
    cumulative = sum(int(c.cumsum()[:-1].sum()) for c in counts)
    shell = sum(int(c[:-1].sum()) + max(len(c) - 2, 0) for c in counts)
    return {
        "n": n, "p": p, "facility_fraction": p/n,
        "mean_distance": float(d.mean()), "distance_sd": float(d.std()),
        "radius_variables": r, "auxiliary_reduction": 1 - r/(n*n),
        "classical_columns": n*n+n, "classical_rows": n*n+n+1,
        "classical_nonzeros": 3*n*n+n,
        "radius_columns": r+n, "radius_rows": r+1,
        "radius_nonzeros": cumulative+r+n, "shell_nonzeros": shell+r+n,
    }
