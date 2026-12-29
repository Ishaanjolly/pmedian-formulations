"""Sparse radius formulation using only facilities in the next distance shell."""

import gurobipy as gp

from ..solvers.gurobi import opening_type, solve


def p_median_reformulation(n, m, p, d, D, Gi, temp, *, mode="lp"):
    """Strengthen the extended feasible set while preserving its optimal LP value.

Parameters
----------
n : int
    Number of customers and candidate sites.
m : int or None
    Original edge count, retained for compatibility.
p : int
    Number of facilities to open.
d : array_like of shape (n, n)
    Nonnegative customer-to-site distances with zero diagonal.
D : sequence of sequences
    Distinct distances for each customer in ascending order.
Gi : sequence of int
    Number of distinct distance levels for each customer.
temp : object
    Unused final row retained for compatibility with the graph loader.
mode : {"lp", "integer"}
    Relax opening decisions or require exactly p binary openings.

Returns
-------
seconds : float
    Solver runtime in seconds, excluding Python model construction.
objective : float
    Optimal service cost for the selected mode.
iterations : float
    Reported simplex iteration count.
openings : dict or set
    Site weights in LP mode or zero-based open site indices in integer
    mode.

    Parameters
    ----------
    n : int
        Number of customers and candidate sites.
    m : int or None
        Original edge count, retained for compatibility.
    p : int
        Number of facilities to open.
    d : array_like of shape (n, n)
        Nonnegative customer-to-site distances with zero diagonal.
    D : sequence of sequences
        Distinct distances for each customer in ascending order.
    Gi : sequence of int
        Number of distinct distance levels for each customer.
    temp : object
        Unused final row retained for compatibility with the graph loader.
    mode : {"lp", "integer"}
        Relax opening decisions or require exactly p binary openings.

    Returns
    -------
    seconds : float
        Solver runtime in seconds, excluding Python model construction.
    objective : float
        Optimal service cost for the selected mode.
    iterations : float
        Reported simplex iteration count.
    openings : dict or set
        Site weights in LP mode or zero-based open site indices in integer
        mode.
    """
    kind = opening_type(mode)
    with gp.Model() as model:
        y = model.addVars(n, ub=1, vtype=kind)
        model.addConstr(y.sum() == p)
        for i in range(n):
            shells = {level: [] for level in D[i]}
            for j, distance in enumerate(d[i]):
                shells[distance].append(y[j])
            previous = 1
            for lower, upper in zip(D[i], D[i][1:]):
                deficit = model.addVar(ub=1, obj=float(upper - lower))
                model.addConstr(deficit + gp.quicksum(shells[lower]) >= previous)
                previous = deficit
        return solve(model, y, mode)
