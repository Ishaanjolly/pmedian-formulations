"""OR-Library reference costs for the original, unmodified pmed instances.

https://people.brunel.ac.uk/~mastjjb/jeb/orlib/files/pmedopt.txt
"""

from math import isclose

OPTIMA = {f"pmed{i}": cost for i, cost in enumerate((
    5819, 4093, 4250, 3034, 1355, 7824, 5631, 4445, 2734, 1255,
    7696, 6634, 4374, 2968, 1729, 8162, 6999, 4809, 2845, 1789,
    9138, 8579, 4619, 2961, 1828, 9917, 8307, 4498, 3033, 1989,
    10086, 9297, 4700, 3013, 10400, 9934, 5057, 11060, 9423, 5128,
), start=1)}


def close(a, b):
    """Compare two costs using relative and absolute tolerances.

    Parameters
    ----------
    a : float
        First objective value.
    b : float
        Second objective value.

    Returns
    -------
    bool
        Whether the difference is within relative or absolute solver
        tolerance.
    """
    return isclose(a, b, rel_tol=1e-9, abs_tol=1e-6)


def validate(row, params, solutions):
    """Check both models, independently pricing integer facility decisions.

    Parameters
    ----------
    row : dict
        Comparison record updated in place with validation results.
    params : tuple
        Seven model inputs returned by load_instance.
    solutions : tuple
        Opening decisions from the classical and radius models, in order.
    """
    costs = [row[f"{model} objective"] for model in ("Classical", "Radius")]
    issues = [] if close(*costs) else ["MISMATCH"]
    optimum = OPTIMA.get(row["Instance"])
    row["Known optimum"] = optimum
    row["LP gap %"] = None
    if row["Mode"] == "integer":
        n, _, p, distances = params[:4]
        for label, sites, cost in zip(("Classical", "Radius"), solutions, costs):
            if (len(sites) != p or not set(sites).issubset(range(n))
                    or not close(cost, sum(min(d[j] for j in sites) for d in distances))):
                issues.append(f"{label} invalid sites")
        if optimum is not None and not all(close(c, optimum) for c in costs):
            issues.append("wrong integer cost")
    elif optimum is not None:
        if any(c > optimum and not close(c, optimum) for c in costs):
            issues.append("invalid LP bound")
        if not issues:
            row["LP gap %"] = 0.0 if close(costs[0], optimum) else 100 * (optimum - costs[0]) / optimum
    row["Check"] = ", ".join(issues) or "OK"
