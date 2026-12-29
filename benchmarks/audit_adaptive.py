"""Reprice adaptive results from their opening decisions without a solver."""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from pmedian import load_instance
from pmedian.analysis.references import OPTIMA, close

HERE = Path(__file__).resolve().parent


def reprice(instance, record, certificate):
    """Verify the radius certificate and price a unit of demand per customer.

    Parameters
    ----------
    instance : tuple
        Full graph parameters from load_instance.
    record : dict
        Numeric benchmark fields encoded as CSV strings.
    certificate : dict
        Sparse site weights, prefix lengths and restricted bounds.

    Returns
    -------
    float
        Total cost obtained by filling demand from the cheapest sites first.

    Raises
    ------
    ValueError
        Inconsistent metadata, infeasible openings, missing coverage or bounds.
    """
    n, _, p, distances, levels, counts, _ = instance
    weights = np.zeros(n)
    for key, value in certificate["openings"].items():
        if not 0 <= int(key) < n or not -1e-8 <= value <= 1 + 1e-8:
            raise ValueError("Invalid opening weight")
        weights[int(key)] = value
    if not close(weights.sum(), p) or (record["mode"] == "integer"
                                       and not np.array_equal(weights, weights.round())):
        raise ValueError("Opening decisions violate the facility budget or integrality")
    active = certificate["active"]
    bounds = certificate["bounds"]
    if (int(record["n"]) != n or int(record["p"]) != p or len(active) != n
            or sum(active) != int(record["generated"]) or sum(counts)-n != int(record["full"])
            or len(bounds) != int(record["rounds"]) or not bounds
            or not np.isfinite(bounds).all() or np.any(np.diff(bounds) < -1e-5)):
        raise ValueError("Inconsistent model size or bound history")
    total = 0.0
    sites = np.flatnonzero(weights > 0)
    for i, k in enumerate(active):
        if not min(int(record["initial_radii"]), counts[i]-1) <= k < counts[i]:
            raise ValueError("Invalid radius prefix")
        if weights[distances[i] <= levels[i][k]].sum() < 1 - 1e-7:
            raise ValueError("Coverage fails at the first omitted threshold")
        remaining = 1.0
        for j in sites[np.argsort(distances[i, sites])]:
            used = min(remaining, weights[j])
            total += used * distances[i, j]
            remaining -= used
            if remaining <= 0:
                break
    if not close(total, bounds[-1]):
        raise ValueError("Repriced solution differs from the restricted optimum")
    return float(total)


def main():
    """Audit the complete paired benchmark, failing on the first discrepancy."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "adaptive")
    prefix = parser.parse_args().input
    with Path(str(prefix) + ".csv").open(newline="") as stream:
        records = list(csv.DictReader(stream))
    certs = json.loads(Path(str(prefix) + "-certificates.json").read_text())
    lp = {r["instance"]: r["lp_bound"] for r in json.loads((HERE / "benders.json").read_text())}
    expected = [(name, mode) for name in OPTIMA for mode in ("lp", "integer")]
    if [(r["instance"], r["mode"]) for r in records] != expected:
        raise ValueError("Expected one LP and one integer run per OR-Library graph")
    for index, name in enumerate(OPTIMA):
        instance = load_instance(name)
        for row in records[2*index:2*index+2]:
            key = f"{name}-{row['mode']}"
            cost = reprice(instance, row, certs[key])
            target = lp[name] if row["mode"] == "lp" else OPTIMA[name]
            if not all(close(cost, x) for x in (target, float(row["reference"]), float(row["objective"]))):
                raise ValueError(f"Incorrect cost for {key}")
    print(f"Validated {len(records)} adaptive solutions on {len(OPTIMA)} graphs.")


if __name__ == "__main__":
    main()
