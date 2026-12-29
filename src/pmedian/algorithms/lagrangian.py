"""Experimental Lagrangian relaxation of customer coverage constraints."""

import gurobipy as gp

from ..formulations.radius import p_median_reformulation as solve_radius


def p_median_lagrangian(n, p, d, D, Gi, lambda_ik):
    """Build a relaxed model. Multipliers and deficit indices start at one."""
    model = gp.Model()
    y = model.addVars(n, vtype=gp.GRB.BINARY)
    z = {i: model.addVars(range(1, Gi[i]), vtype=gp.GRB.BINARY) for i in range(n)}
    model.addConstr(y.sum() == p)
    objective = gp.LinExpr()
    for i in range(n):
        for k in range(1, Gi[i]):
            lower = D[i][k - 1]
            covered = gp.quicksum(y[j] for j in range(n) if d[i][j] <= lower)
            objective += (D[i][k] - lower) * z[i][k]
            objective += lambda_ik[i][k] * (1 - z[i][k] - covered)
    model.setObjective(objective)
    return model, z, y


def p_median_reformulation(n, p, d, D, Gi):
    """Return the integer reference cost used in the subgradient step."""
    return solve_radius(n, None, p, d, D, Gi, None, mode="integer")[1]


def subgradient_optimization(Gi, n, p, d, D, max_iter=1000, epsilon=1e-6):
    """Return dual bounds, stopping at the original 1.5% relative gap target."""
    upper = p_median_reformulation(n, p, d, D, Gi)
    multipliers = {i: {k: 0.01 for k in range(1, Gi[i])} for i in range(n)}
    history = []
    best, scale, stale = float("-inf"), 10.0, 0
    for _ in range(max_iter):
        model, z, y = p_median_lagrangian(n, p, d, D, Gi, multipliers)
        with model:
            model.Params.OutputFlag = 0
            model.Params.MIPGap = 0
            model.Params.MIPGapAbs = 0
            model.optimize()
            if model.Status != gp.GRB.OPTIMAL:
                raise RuntimeError(f"Relaxed solve failed with status {model.Status}")
            lower = model.ObjVal
            history.append(lower)
            if upper - lower <= max(epsilon, 0.015 * abs(upper)):
                break
            gradient = {
                (i, k): 1 - z[i][k].X - sum(
                    y[j].X for j in range(n) if d[i][j] <= D[i][k - 1]
                )
                for i in range(n) for k in multipliers[i]
            }
        norm_squared = sum(value ** 2 for value in gradient.values())
        if norm_squared <= epsilon ** 2:
            break
        if lower > best:
            best, stale = lower, 0
            scale *= 0.995
        else:
            stale += 1
            if stale == 10:
                scale *= 0.5
                stale = 0
        step = scale * (upper - lower) / norm_squared
        for (i, k), value in gradient.items():
            multipliers[i][k] = max(0, multipliers[i][k] + step * value)
    return history
