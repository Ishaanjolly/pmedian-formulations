"""ZEBRA-style adaptive radius branch-and-bound with dynamic reliability branching."""

from math import ceil, isfinite
from time import perf_counter

import gurobipy as gp
import numpy as np

from .adaptive_radius import Prefixes
from .branching import Reliability


def solve(instance, *, initial_radii=3, timeout=7200, verbose=False):
    """Search binary opening decisions using LPs and directional pseudocosts.

    Parameters
    ----------
    instance : tuple
        Seven inputs from load_instance or from_points.
    initial_radii : int
        Initial number of distance increments per customer.
    timeout : float
        Shared budget in seconds for the full search including probes.
    verbose : bool
        Enable Gurobi logging.

    Returns
    -------
    dict
        Verified objective, facilities, root bound, search counts and elapsed
        seconds. Node counts exclude probes and repeated generation solves.

    Raises
    ------
    ValueError
        Invalid graph, budget or initial prefix.
    TimeoutError
        Search stopped without proving optimality.
    RuntimeError
        LP failure or inconsistent bounds.
    """
    start = perf_counter()
    n, _, p, d, *_ = instance
    d = np.asarray(d, dtype=float)
    if (not isinstance(p, (int, np.integer)) or not 1 <= p <= n
            or not isinstance(initial_radii, (int, np.integer)) or initial_radii < 1
            or not np.isfinite(timeout) or timeout <= 0 or d.shape != (n, n)
            or not np.isfinite(d).all() or np.any(d.min(axis=1) != 0)):
        raise ValueError("Invalid p-median input")
    prefixes = Prefixes(d, initial_radii)
    rule = Reliability(n)
    whole = np.equal(d, np.floor(d)).all()
    incumbent = float("inf")
    solution = None
    nodes = solves = limited = 0
    stack = [((), None)]
    with gp.Model() as model:
        model.Params.OutputFlag = int(verbose)
        model.Params.Threads = 1
        model.Params.Method = 1
        model.Params.FeasibilityTol = 1e-8
        model.Params.OptimalityTol = 1e-8
        y = list(model.addVars(n, ub=1).values())
        model.addConstr(gp.quicksum(y) == p)

        def optimize():
            """Solve one LP within the remaining global time budget."""
            remaining = timeout - (perf_counter() - start)
            if remaining <= 0:
                raise TimeoutError("ZEBRA search budget exhausted")
            model.Params.TimeLimit = remaining
            model.optimize()
            if model.Status == gp.GRB.TIME_LIMIT:
                raise TimeoutError("ZEBRA search budget exhausted")
            # A relaxed node with a fractional parent and integral budget
            # always admits either fixing. Deficits are unbounded above.
            if model.Status not in (gp.GRB.OPTIMAL, gp.GRB.ITERATION_LIMIT):
                raise RuntimeError(f"ZEBRA LP stopped with status {model.Status}")

        while stack:
            path, parent = stack.pop()
            nodes += 1
            for j, side in path:
                y[j].LB = y[j].UB = side
            while True:
                prefixes.extend(model, y)
                optimize()
                solves += 1
                if model.Status != gp.GRB.OPTIMAL:
                    raise RuntimeError("Uncertified node relaxation")
                weights = np.array(model.getAttr("X", y))
                if not prefixes.needs_expansion(weights):
                    break
            bound = model.ObjVal
            if parent is None:
                root = bound
            else:
                j, side = path[-1]
                rule.observe(j, side, parent[1], bound - parent[0])

            # Rounding only supplies a feasible upper bound. Always price it
            # with the original distances, including any omitted shells.
            sites = np.argsort(-weights, kind="stable")[:p]
            cost = float(d[:, sites].min(axis=1).sum())
            if cost < incumbent:
                incumbent, solution = cost, sorted(sites.tolist())
            lower = ceil(bound - 1e-6) if whole else bound
            if lower < incumbent - 1e-7:
                if not np.any((weights > 1e-7) & (weights < 1 - 1e-7)):
                    raise RuntimeError("Integral node could not be certified")
                variables, rows = model.getVars(), model.getConstrs()
                basis = model.getAttr("VBasis", variables), model.getAttr("CBasis", rows)

                def probe(site):
                    """Estimate directional gains on a fixed restricted basis.

                    Parameters
                    ----------
                    site : int
                        Fractional candidate being evaluated.

                    Returns
                    -------
                    list
                        Down and up estimates. Missing values are ignored.
                    """
                    nonlocal limited
                    estimates = []
                    var = y[site]
                    try:
                        model.Params.IterationLimit = 75
                        for side in (0, 1):
                            var.LB = var.UB = side
                            model.update()
                            model.setAttr("VBasis", variables, basis[0])
                            model.setAttr("CBasis", rows, basis[1])
                            optimize()
                            if model.Status == gp.GRB.ITERATION_LIMIT:
                                limited += 1
                            try:
                                gain = model.ObjVal - bound
                            except AttributeError:
                                gain = float("nan")
                            estimates.append(max(0.0, gain) if isfinite(gain) else None)
                    finally:
                        var.LB, var.UB = 0, 1
                        model.Params.IterationLimit = gp.GRB.INFINITY
                    return estimates

                j = rule.choose(weights, probe)
                preferred = int(weights[j] >= 0.5)
                for side in (1 - preferred, preferred):
                    stack.append((path + ((j, side),), (bound, weights[j])))
            for j, _ in path:
                y[j].LB, y[j].UB = 0, 1

    return dict(objective=incumbent, facilities=solution, root_bound=root, nodes=nodes,
                branches=rule.branches, probes=rule.probes, limited_probes=limited,
                reliable_choices=rule.reliable_choices, lp_solves=solves,
                generated=int(prefixes.active.sum()), seconds=perf_counter() - start)
