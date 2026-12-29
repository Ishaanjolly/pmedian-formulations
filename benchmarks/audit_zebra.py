"""Reprice both sets of decisions and summarize paired wall times without Gurobi."""

import argparse
import json
from pathlib import Path
from statistics import geometric_mean, median

from pmedian import load_instance
from pmedian.analysis.references import OPTIMA, close

HERE = Path(__file__).resolve().parent


def verify(row, instance, root):
    """Check both incumbents, tree accounting and the certified LP value.

    Parameters
    ----------
    row : dict
        One paired benchmark record.
    instance : tuple
        Graph inputs loaded independently of the benchmark.
    root : float
        LP cost from the Benders benchmark.

    Raises
    ------
    ValueError
        Recorded decisions, timings, bounds or counters are inconsistent.
    """
    name = row["instance"]
    n, _, p, d, *_ = instance
    if (row["n"] != n or row["p"] != p or not close(row["root_bound"], root)
            or row["optimum"] != OPTIMA[name]):
        raise ValueError(f"{name}: inconsistent metadata or bound")
    for method in ("adaptive", "zebra"):
        sites = row[f"{method}_sites"]
        if (len(sites) != p or len(set(sites)) != p or not set(sites).issubset(range(n))
                or not close(d[:, sites].min(axis=1).sum(), OPTIMA[name])):
            raise ValueError(f"{name}: invalid {method} decision")
    a, z = row["adaptive_seconds"], row["zebra_seconds"]
    if a <= 0 or z <= 0 or not close(a/z, row["adaptive_over_zebra"]):
        raise ValueError(f"{name}: invalid timing")
    if (row["nodes"] != 2*row["branches"] + 1 or row["zebra_lp_solves"] < row["nodes"]
            or not 0 <= row["reliable_choices"] <= row["branches"]
            or not 0 <= row["limited_probes"] <= row["probes"] or row["probes"] % 2):
        raise ValueError(f"{name}: inconsistent tree counters")


def main():
    """Validate all paired decisions and report separate results for branched trees."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=HERE / "zebra.json")
    rows = json.loads(parser.parse_args().input.read_text())
    roots = {r["instance"]: r["lp_bound"] for r in json.loads((HERE / "benders.json").read_text())}
    if [r["instance"] for r in rows] != list(OPTIMA):
        raise ValueError("Expected 40 ordered pairs")
    for i, row in enumerate(rows):
        name = row["instance"]
        if row["first"] != ("zebra" if i % 2 else "adaptive"):
            raise ValueError(f"{name}: unexpected method order")
        verify(row, load_instance(name), roots[name])
    print("Verified both solutions on 40 graphs.")
    for label, group in [("All", rows), ("Root only", [r for r in rows if not r["branches"]]),
                         ("Branched", [r for r in rows if r["branches"]])]:
        if not group:
            continue
        ratios = [r["adaptive_over_zebra"] for r in group]
        print(label, len(group), "ZEBRA faster", sum(r > 1 for r in ratios),
              "median ratio", median(ratios), "geometric mean", geometric_mean(ratios))
        for method in ("adaptive", "zebra"):
            times = [r[f"{method}_seconds"] for r in group]
            print(method, "total", sum(times), "median", median(times))


if __name__ == "__main__":
    main()
