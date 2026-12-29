"""Generate exact p-median radius prefixes and reoptimize after each expansion."""

from dataclasses import dataclass
from time import perf_counter

import gurobipy as gp
import numpy as np


@dataclass(frozen=True)
class AdaptiveResult:
    """Store the final certificate and the search trajectory.

    Attributes
    ----------
    objective : float
        Full service cost, recomputed from the opening decisions.
    facilities : tuple of int or None
        Selected indices in integer mode, otherwise None.
    weights : tuple of float
        Opening mass at each candidate site.
    active : tuple of int
        Final number of generated increments per customer.
    full_radii : int
        Total number of increments in the full formulation.
    bounds : tuple of float
        Optimal restricted costs in solve order, including LP warm-up.
    seconds : float
        Wall time including model construction and all solver rounds.
    """

    objective: float
    facilities: tuple[int, ...] | None
    weights: tuple[float, ...]
    active: tuple[int, ...]
    full_radii: int
    bounds: tuple[float, ...]
    seconds: float

    @property
    def generated_radii(self):
        """Count the generated deficit variables.

        Returns
        -------
        int
            Sum of all customer prefix lengths.
        """
        return sum(self.active)

    @property
    def generation_rounds(self):
        """Count restricted optimizations, including the final certificate.

        Returns
        -------
        int
            Number of solved models.
        """
        return len(self.bounds)


def solve(instance, *, mode="integer", initial_radii=3, timeout=7200, verbose=False):
    """Solve a sequence of restricted radius models with Gurobi.

    Parameters
    ----------
    instance : tuple
        Seven fields from load_instance or from_points. Distances must be
        finite, nonnegative and include zero in every row.
    mode : {"lp", "integer"}
        Stop at the LP certificate or proceed to binary facility decisions.
    initial_radii : int
        Positive number of increments to include initially per customer.
    timeout : float
        Shared wall-clock budget in seconds for all rounds.
    verbose : bool
        Display Gurobi progress when True.

    Returns
    -------
    AdaptiveResult
        Verified service cost, decisions, prefix counts and solve history.

    Raises
    ------
    ValueError
        Invalid data, mode, initial prefix length or time budget.
    TimeoutError
        The shared time budget expired without a certificate.
    RuntimeError
        A solve failed or the full cost disagreed with the restricted bound.

    Notes
    -----
    If opening mass reaches one at the first omitted threshold then all
    subsequent deficits can be zero. Otherwise the next round adds the
    missing increments through the first covering distance.
    """
    start = perf_counter()
    n, _, p, d, *_ = instance
    d = np.asarray(d, dtype=float)
    if (mode not in ("lp", "integer") or not np.isfinite(timeout) or timeout <= 0
            or not isinstance(initial_radii, (int, np.integer)) or initial_radii < 1
            or not isinstance(p, (int, np.integer)) or not 1 <= p <= n
            or d.shape != (n, n) or not np.isfinite(d).all() or np.any(d.min(axis=1) != 0)):
        raise ValueError("Invalid instance, mode, radius count or timeout")

    order = d.argsort(axis=1)
    sorted_d = np.take_along_axis(d, order, axis=1)
    levels = [np.unique(row) for row in sorted_d]
    full = np.array([len(row) - 1 for row in levels])
    active = np.zeros(n, dtype=int)
    target = np.minimum(initial_radii, full)
    bounds = []
    binary = False
    with gp.Model() as model:
        model.Params.OutputFlag = int(verbose)
        model.Params.Threads = 1
        model.Params.MIPGap = 0
        model.Params.MIPGapAbs = 0
        model.Params.FeasibilityTol = 1e-8
        model.Params.IntFeasTol = 1e-8
        y = list(model.addVars(n, ub=1).values())
        model.addConstr(gp.quicksum(y) == p)
        previous = [1.0] * n
        while True:
            for i in np.flatnonzero(target > active):
                row = levels[i]
                for k in range(active[i], target[i]):
                    z = model.addVar(obj=float(row[k + 1] - row[k]))
                    shell = np.flatnonzero(d[i] == row[k])
                    model.addConstr(z + gp.quicksum(y[j] for j in shell) >= previous[i])
                    previous[i] = z
                active[i] = target[i]

            remaining = timeout - (perf_counter() - start)
            if remaining <= 0:
                raise TimeoutError("Adaptive radius budget exhausted")
            model.Params.TimeLimit = remaining
            model.optimize()
            if model.Status == gp.GRB.TIME_LIMIT:
                raise TimeoutError("Adaptive radius budget exhausted")
            if model.Status != gp.GRB.OPTIMAL:
                raise RuntimeError(f"Restricted solve stopped with status {model.Status}")
            bounds.append(model.ObjVal)
            weights = np.asarray(model.getAttr("X", y))
            if binary:
                weights = np.rint(weights)
            if abs(weights.sum() - p) > 1e-6:
                raise RuntimeError("Invalid opening mass")

            # Fractional service fills one unit in increasing distance order.
            mass = np.cumsum(weights[order], axis=1)
            first = (mass >= 1 - 1e-8).argmax(axis=1)
            cap = sorted_d[np.arange(n), first]
            required = np.array([np.searchsorted(row, r) for row, r in zip(levels, cap)])
            if np.any(required > active):
                target = np.maximum(active, required)
                continue

            sites = None
            if binary:
                sites = tuple(np.flatnonzero(weights).tolist())
                cost = float(d[:, sites].min(axis=1).sum())
            else:
                cost = float((np.diff(sorted_d) * np.maximum(0, 1 - mass[:, :-1])).sum())
            if not np.isclose(cost, bounds[-1], rtol=1e-9, atol=1e-5):
                raise RuntimeError(f"Full cost {cost} disagrees with bound {bounds[-1]}")
            if mode == "lp" or binary:
                return AdaptiveResult(cost, sites, tuple(weights.tolist()), tuple(active.tolist()),
                                      int(full.sum()), tuple(bounds), perf_counter() - start)
            binary = True
            for var in y:
                var.VType = gp.GRB.BINARY
            model.Params.Cuts = 0
            model.Params.Presolve = 0
