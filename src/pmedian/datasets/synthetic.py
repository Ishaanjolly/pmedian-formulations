"""Small reproducible geometries for teaching and regression tests."""

import numpy as np


def generate_points(n=20, *, family="grid", seed=0):
    """Generate an n by 2 coordinate array with a local random generator."""
    if not isinstance(n, (int, np.integer)) or n < 1:
        raise ValueError("n must be a positive integer")
    rng = np.random.default_rng(seed)
    if family == "grid":
        side = int(np.ceil(np.sqrt(n)))
        cells = rng.choice(side**2, size=n, replace=False)
        return np.column_stack((cells // side, cells % side))
    if family == "uniform":
        return rng.random((n, 2))
    if family == "clustered":
        centers = np.array([[0, 0], [0, 1], [1, 0], [1, 1]])
        return centers[rng.integers(4, size=n)] + rng.normal(0, 0.08, (n, 2))
    if family == "ring":
        angles = np.linspace(0, 2*np.pi, n, endpoint=False)
        return np.column_stack((np.cos(angles), np.sin(angles)))
    raise ValueError("family must be grid, uniform, clustered or ring")


def from_points(points, p, *, metric="manhattan"):
    """Build parameters accepted by either formulation, without graph parsing."""
    x = np.asarray(points, dtype=float)
    if x.ndim != 2 or not x.size or not np.isfinite(x).all():
        raise ValueError("Expected a finite, nonempty sample by feature array")
    if not isinstance(p, (int, np.integer)) or not 1 <= p <= len(x):
        raise ValueError("p must be an integer between 1 and the sample count")
    if metric not in ("manhattan", "euclidean"):
        raise ValueError("metric must be manhattan or euclidean")
    d = np.zeros((len(x), len(x)))
    for col in x.T:
        delta = np.subtract.outer(col, col)
        d += abs(delta) if metric == "manhattan" else delta**2
    if metric == "euclidean":
        np.sqrt(d, out=d)
    levels = [np.unique(row).tolist() for row in d]
    return len(x), len(x)*(len(x)-1)//2, p, d, levels, list(map(len, levels)), levels[-1]
