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
    rows = []
    for r in results:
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
        gap = 0 if close(cost, bound) else 100 * (cost - bound) / cost
        rows.append(dict(instance=name, optimum=cost, lp=bound, gap_percent=gap, **features(d, p)))
    export(rows, HERE / "structure")
    return rows


if __name__ == "__main__":
    print("Checked", len(audit()), "instances")
