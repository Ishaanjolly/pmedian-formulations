"""Multi-cut Benders decomposition for uncapacitated p-median."""

from time import perf_counter

import numpy as np
import gurobipy as gp


def benders(d, p, *, mode="integer", timeout=7200, verbose=False):
    """Solve the continuous master, then optionally enforce binary openings.

    At level r the customer cost is at least r - sum_j (r-d_ij)_+ y_j.
    The first radius containing one unit of opening mass maximizes this bound.
    """
    d = np.asarray(d, dtype=float)
    if (d.ndim != 2 or not d.size or not np.isfinite(d).all() or np.any(d < 0)
            or not 1 <= p <= d.shape[1] or int(p) != p or mode not in ("lp", "integer")):
        raise ValueError("Expected finite nonnegative distances, valid p and mode")
    start = perf_counter()
    n, m = d.shape
    order = np.argsort(d, axis=1)
    with gp.Model() as master:
        master.Params.OutputFlag = int(verbose)
        master.Params.Threads = 1
        master.Params.MIPGap = 0
        master.Params.MIPGapAbs = 0
        y = list(master.addVars(m, ub=1).values())
        cost = list(master.addVars(n, obj=1).values())
        master.addConstr(gp.quicksum(y) == p)
        cuts = iterations = 0

        def separate(values, estimates, add):
            nonlocal cuts
            masses = np.cumsum(np.asarray(values)[order], axis=1)
            first = (masses >= 1 - 1e-9).argmax(axis=1)
            radius = d[np.arange(n), order[np.arange(n), first]]
            violations = radius - np.maximum(radius[:, None] - d, 0) @ values - estimates
            count = 0
            for i in np.flatnonzero(violations > 1e-6):
                r = radius[i]
                ids = np.flatnonzero(d[i] < r)
                saving = gp.LinExpr((r - d[i, ids]).tolist(), [y[j] for j in ids])
                add(cost[i] + saving >= float(r))
                count += 1
            cuts += count
            return count

        def optimize(callback=None):
            nonlocal iterations
            master.Params.TimeLimit = max(0, timeout - (perf_counter() - start))
            master.optimize(callback)
            iterations += master.IterCount
            if master.Status != gp.GRB.OPTIMAL:
                raise RuntimeError(f"Benders stopped with status {master.Status}")

        while True:
            optimize()
            if not separate(master.getAttr("X", y), master.getAttr("X", cost), master.addConstr):
                break
        bound = master.ObjVal
        if mode == "integer":
            for var in y:
                var.VType = gp.GRB.BINARY
            master.Params.LazyConstraints = 1
            errors = []

            def callback(model, where):
                if where == gp.GRB.Callback.MIPSOL:
                    try:
                        separate(model.cbGetSolution(y), model.cbGetSolution(cost), model.cbLazy)
                    except Exception as exc:
                        errors.append(exc)
                        model.terminate()

            try:
                optimize(callback)
            finally:
                if errors:
                    raise errors[0]
        weights = master.getAttr("X", y)
        sites = [j for j, value in enumerate(weights) if value > 0.5] if mode == "integer" else None
        if sites is not None and (len(sites) != p or not np.isclose(
                d[:, sites].min(axis=1).sum(), master.ObjVal, rtol=1e-9, atol=1e-5)):
            raise RuntimeError("Benders incumbent failed independent cost check")
        return dict(objective=master.ObjVal, lp_bound=bound, sites=sites, weights=weights,
                    cuts=cuts, iterations=iterations, nodes=master.NodeCount,
                    seconds=perf_counter() - start)


def main():
    import argparse
    from ..datasets.orlib import generate_params
    from ..analysis.references import OPTIMA, close
    from ..analysis.results import export

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instances", nargs="+", choices=list(OPTIMA), default=list(OPTIMA))
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    rows = []
    for name in args.instances:
        n, _, p, d, *_ = generate_params(name)
        result = benders(d, p)
        result.pop("weights")
        if not close(result["objective"], OPTIMA[name]) or result["lp_bound"] > OPTIMA[name] + 1e-5:
            raise RuntimeError(f"{name} failed reference validation")
        rows.append(dict(instance=name, n=n, p=p, reference=OPTIMA[name], **result))
        export(rows, args.output)
        print(name, result["objective"], result["seconds"], flush=True)


if __name__ == "__main__":
    main()
