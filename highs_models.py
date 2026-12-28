"""HiGHS implementations using the same variables and bounds as the Gurobi models."""

import highspy as hs


def _solve(n, p, d, levels, mode, *, radius):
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
    return _solve(n, p, d, D, mode, radius=False)


def p_median_reformulation(n, m, p, d, D, Gi, temp, *, mode="lp"):
    return _solve(n, p, d, D, mode, radius=True)
