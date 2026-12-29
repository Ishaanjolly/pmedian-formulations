"""Reprice all sites and regenerate the structural analysis from a solver snapshot."""

import json
from pathlib import Path

import numpy as np

from pmedian import load_instance
from pmedian.analysis.features import features
from pmedian.analysis.references import OPTIMA, close
from pmedian.analysis.results import export

HERE = Path(__file__).resolve().parent


def audit():
    """Reprice saved site sets and export the verified structural summaries.

    Returns
    -------
    list of dict
        Verified costs, LP gaps and structural features for all instances.

    Raises
    ------
    ValueError
        The snapshot is incomplete or a reference check fails.
    """
    results = json.loads((HERE / "benders.json").read_text())
    if [r["instance"] for r in results] != list(OPTIMA):
        raise ValueError("Expected all 40 instances in order")
    enhanced = json.loads((HERE / "two_phase.json").read_text())
    if [r["instance"] for r in enhanced] != list(OPTIMA):
        raise ValueError("Expected 40 enhanced Benders solutions")
    rows = []
    for index, (r, other) in enumerate(zip(results, enhanced)):
        name = r["instance"]
        n, _, p, d, *_ = load_instance(name)
        sites = r["sites"]
        if (n != r["n"] or p != r["p"] or len(sites) != p or len(set(sites)) != p
                or not set(sites).issubset(range(n))):
            raise ValueError(f"Invalid sites for {name}")
        cost = float(np.min(d[:, sites], axis=1).sum())
        if not all(close(cost, x) for x in (r["objective"], r["reference"], OPTIMA[name])):
            raise ValueError(f"Cost mismatch for {name}")
        bound = r["lp_bound"]
        if not 0 <= bound <= cost + 1e-5:
            raise ValueError(f"Invalid relaxation for {name}")
        chosen = other["sites"]
        if (other["n"] != n or other["p"] != p or len(chosen) != p
                or len(set(chosen)) != p or not set(chosen).issubset(range(n))
                or not close(d[:, chosen].min(axis=1).sum(), cost)
                or not close(other["objective"], cost) or not close(other["lp_bound"], bound)
                or other["upper_bound"] < cost - 1e-5
                or other["enhanced_first"] != bool(index % 2)
                or not 0 < other["phase_one_seconds"] <= other["seconds"]
                or other["baseline_seconds"] <= 0 or not 0 <= other["fixed"] <= n
                or not 0 <= other["removed"] <= other["cuts"] - other["lazy"]):
            raise ValueError(f"Invalid enhanced Benders result for {name}")
        gap = 0 if close(cost, bound) else 100 * (cost - bound) / cost
        rows.append(dict(instance=name, optimum=cost, lp=bound, gap_percent=gap, **features(d, p)))
    export(rows, HERE / "structure")
    return rows


if __name__ == "__main__":
    print("Checked", len(audit()), "instances")
