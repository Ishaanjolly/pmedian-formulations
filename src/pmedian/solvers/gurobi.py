"""Common solve settings and result handling for the two p-median models."""

import gurobipy as gp


def opening_type(mode):
    if mode == "lp":
        return gp.GRB.CONTINUOUS
    if mode == "integer":
        return gp.GRB.BINARY
    raise ValueError("mode must be 'lp' or 'integer'")


def solve(model, openings, mode):
    model.Params.TimeLimit = 7200
    model.Params.Threads = 1
    if mode == "integer":
        model.Params.MIPGap = 0
        model.Params.MIPGapAbs = 0
    model.optimize()
    if model.Status != gp.GRB.OPTIMAL:
        raise RuntimeError(f"{mode} solve did not reach optimality (status {model.Status})")

    # A fractional LP solution does not identify a set of p open sites.
    values = {i: var.X for i, var in openings.items()}
    facilities = {i for i, value in values.items() if value > 0.5} if mode == "integer" else values
    return model.Runtime, model.ObjVal, model.IterCount, facilities
