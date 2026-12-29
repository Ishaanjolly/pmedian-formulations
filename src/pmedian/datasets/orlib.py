"""Load OR-Library graphs and derive customer-specific distance levels."""

from pathlib import Path

import numpy as np


def generate_params(path: str, verbose=False):
    """Load a bundled graph and compute all-pairs shortest paths.

    Parameters
    ----------
    path : str
        Bundled instance stem, for example "pmed2".
    verbose : bool
        Enable diagnostic output.

    Returns
    -------
    tuple
        Vertex count, edge count, facility budget, distance matrix, sorted
        distance levels, level counts and the last level list.
    """
    source = Path(__file__).with_name("data") / f"{path}.txt"
    with open(source, encoding="utf-8") as stream:
        n, m, p = map(int, stream.readline().split())
        d = np.full((n, n), np.inf)
        np.fill_diagonal(d, 0)
        for _ in range(m):
            i, j, weight = map(int, stream.readline().split())
            # OR-Library uses one-based vertices and the last duplicate edge.
            d[i - 1, j - 1] = d[j - 1, i - 1] = weight

    floyd_marshall(d)
    if verbose:
        print(d)
    levels = [np.unique(row).tolist() for row in d]
    return n, m, p, d, levels, list(map(len, levels)), levels[-1]


def floyd_marshall(distance_matrix):
    """Compute all-pairs shortest paths in place using Floyd-Warshall.

    Parameters
    ----------
    distance_matrix : numpy.ndarray
        Square cost matrix updated in place. Missing arcs have infinite cost.

    Returns
    -------
    numpy.ndarray
        The input matrix containing shortest-path distances.

    Notes
    -----
    The matrix is modified in place. Use a copy to retain the input.
    """
    via = np.empty_like(distance_matrix)
    for k in range(distance_matrix.shape[0]):
        np.add(distance_matrix[:, k:k + 1], distance_matrix[k, :], out=via)
        np.minimum(distance_matrix, via, out=distance_matrix)
    return distance_matrix
