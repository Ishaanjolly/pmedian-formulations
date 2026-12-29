"""Common solve settings and result handling for the two p-median models."""

import gurobipy as gp


def opening_type(mode):
    """Select the variable type for opening decisions.

    Parameters
    ----------
    mode : {"lp", "integer"}
        Relax opening decisions or require exactly p binary openings.

    Returns
    -------
    str
        Gurobi type code for continuous or binary openings.

    Raises
    ------
    ValueError
        The mode is neither lp nor integer.
    """
    if mode == "lp":
        return gp.GRB.CONTINUOUS
    if mode == "integer":
        return gp.GRB.BINARY
    raise ValueError("mode must be 'lp' or 'integer'")


def solve(model, openings, mode):
    """Optimize the model and extract decisions only after optimality.

    Parameters
    ----------
    model : gurobipy.Model
        Gurobi model being solved.
    openings : mapping
        Zero-based site indices mapped to Gurobi opening variables.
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

    Raises
    ------
    RuntimeError
        The solver failed to certify an optimum.
    """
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
