"""HiGHS implementations using the same variables and bounds as the Gurobi models."""

import highspy as hs


def _solve(n, p, d, levels, mode, *, radius):
    """Build and solve the selected HiGHS model.

    Parameters
    ----------
    n : int
        Number of customers and candidate sites.
    p : int
        Number of facilities to open.
    d : array_like of shape (n, n)
        Nonnegative customer-to-site distances with zero diagonal.
    levels : sequence of sequences
        Sorted unique customer distances.
    mode : {"lp", "integer"}
        Relax opening decisions or require exactly p binary openings.
    radius : bool
        Use radius deficits instead of assignment variables.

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
    if mode not in ("lp", "integer"):
        raise ValueError("mode must be 'lp' or 'integer'")
    h = hs.Highs()
    for key, value in (("output_flag", False), ("threads", 1), ("time_limit", 7200.0),
                       ("mip_rel_gap", 0.0), ("mip_abs_gap", 0.0)):
        if h.setOptionValue(key, value) != hs.HighsStatus.kOk:
            raise RuntimeError(f"HiGHS could not set {key}")

    kind = hs.HighsVarType.kInteger if mode == "integer" else hs.HighsVarType.kContinuous
    y = h.addVariables(n, lb=0, ub=1, type=kind)
    h.addConstr(h.qsum(y[j] for j in range(n)) == p)
    for i in range(n):
        if radius:
            for lower, upper in zip(levels[i], levels[i][1:]):
                z = h.addVariable(lb=0, obj=float(upper - lower))
                covered = h.qsum(y[j] for j in range(n) if d[i][j] <= lower)
                h.addConstr(z + covered >= 1)
        else:
            x = h.addVariables(n, lb=0, ub=1, obj=list(map(float, d[i])))
            h.addConstr(h.qsum(x[j] for j in range(n)) == 1)
            for j in range(n):
                h.addConstr(x[j] <= y[j])

    status = h.run()
    if status != hs.HighsStatus.kOk or h.getModelStatus() != hs.HighsModelStatus.kOptimal:
        raise RuntimeError(f"HiGHS {mode} solve failed: {h.getModelStatus()}")
    values = {j: float(h.val(y[j])) for j in range(n)}
    sites = {j for j, value in values.items() if value > 0.5} if mode == "integer" else values
    return h.getRunTime(), h.getObjectiveValue(), h.getInfo().simplex_iteration_count, sites


def p_median(n, m, p, d, D, Gi, temp, *, mode="lp"):
    """Solve the assignment formulation.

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
    return _solve(n, p, d, D, mode, radius=False)


def p_median_reformulation(n, m, p, d, D, Gi, temp, *, mode="lp"):
    """Solve the cumulative radius formulation.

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

    References
    ----------
    .. [1] García, S., Labbé, M., and Marín, A. (2011). Solving Large
       p-Median Problems with a Radius Formulation. INFORMS Journal on
       Computing, 23(4), 546–556. https://doi.org/10.1287/ijoc.1100.0418
    """
    return _solve(n, p, d, D, mode, radius=True)
