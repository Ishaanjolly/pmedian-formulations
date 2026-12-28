"""Sparse radius formulation using only facilities in the next distance shell."""

import gurobipy as gp

from ..solvers.gurobi import opening_type, solve


def p_median_reformulation(n, m, p, d, D, Gi, temp, *, mode="lp"):
    """Strengthen the extended feasible set while preserving its optimal LP value."""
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
