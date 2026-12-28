"""
Parses through the text files and generates the params based on the input file.

"""

import numpy as np
from pathlib import Path
import copy
from typing import List, Tuple

def generate_params(path: str, verbose = False):
    """
    Generates parameters d, D, G from the paper.

    """
    data = Path(__file__).with_name("data")
    if not data.is_dir():
        data = Path(__file__).resolve().parents[3] / "Data"
    with open(data / f"{path}.txt", "r") as in_file:
        read_lines = [line.rstrip() for line in in_file]
        n = int(read_lines[0].split()[0])
        m = int(read_lines[0].split()[1])
        p = int(read_lines[0].split()[2])
        print(f"The value of n: {n}") # Size of problem, number of customers
        print(f"The value of p: {p}") # Facilities to locate value using value in the file

        d = np.full((n, n), np.inf)
        np.fill_diagonal(d, 0)
        for edge in range(1, m + 1):
            i, j, weight = map(int, read_lines[edge].split())
            # OR-Library numbers vertices from one. Later duplicate edges overwrite earlier ones.
            d[i - 1, j - 1] = d[j - 1, i - 1] = weight

        if verbose:
            print(d)
        d = floyd_marshall(d)

        D = []
        Gi = [[] for _ in range(n)]
        for i in range(n):
            dist_temp = []
            temp = copy.copy(d[i])
            #temp.sort()            # Sort the distances in ascending order.
            temp = list(set(temp))  # Eliminates repeated distances
            temp.sort()
            Gi[i] = len(temp)
            D.append(temp)

    return n,m,p, d, D, Gi,temp


def floyd_marshall(distance_matrix):
    """Compute all-pairs shortest paths in place using Floyd-Warshall."""
    via = np.empty_like(distance_matrix)
    for k in range(distance_matrix.shape[0]):
        np.add(distance_matrix[:, k:k + 1], distance_matrix[k, :], out=via)
        np.minimum(distance_matrix, via, out=distance_matrix)
    return distance_matrix
