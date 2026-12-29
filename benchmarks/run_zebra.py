"""Compare dynamic branching with adaptive integer solves on matched graphs."""

import argparse
import json
from pathlib import Path

import gurobipy as gp

from pmedian import load_instance
from pmedian.algorithms.adaptive_radius import solve as adaptive
from pmedian.algorithms.zebra import solve as zebra
from pmedian.analysis.references import OPTIMA, close
from pmedian.analysis.results import export

HERE = Path(__file__).resolve().parent


def compare(name, instance, first, lp_bound):
    """Run one pair and independently check decisions and root relaxation.

    Parameters
    ----------
    name : str
        OR-Library graph identifier.
    instance : tuple
        Graph data prepared outside the timing windows.
    first : {"adaptive", "zebra"}
        Method to run first on this graph.
    lp_bound : float
        Independent relaxation bound from Benders decomposition.

    Returns
    -------
    dict
        Paired timings, decisions and custom branching counters.
    """
    n, _, p, distances, *_ = instance
    if first == "adaptive":
        a = adaptive(instance)
        z = zebra(instance)
    else:
        z = zebra(instance)
        a = adaptive(instance)
    for sites, obj in ((a.facilities, a.objective), (z["facilities"], z["objective"])):
        if len(sites) != p or len(set(sites)) != p or not set(sites).issubset(range(n)):
            raise ValueError(f"{name} invalid sites")
        cost = distances[:, sites].min(axis=1).sum()
        if not close(obj, cost) or not close(cost, OPTIMA[name]):
            raise ValueError(f"{name} wrong objective")
    if not close(z["root_bound"], lp_bound):
        raise ValueError(f"{name} incorrect root relaxation")
    return dict(instance=name, n=n, p=p, first=first, optimum=OPTIMA[name],
                adaptive_seconds=a.seconds, zebra_seconds=z["seconds"],
                adaptive_over_zebra=a.seconds/z["seconds"],
                adaptive_generated=a.generated_radii, zebra_generated=z["generated"],
                adaptive_rounds=a.generation_rounds, root_bound=z["root_bound"],
                nodes=z["nodes"], branches=z["branches"], probes=z["probes"],
                limited_probes=z["limited_probes"], reliable_choices=z["reliable_choices"],
                zebra_lp_solves=z["lp_solves"], adaptive_sites=list(a.facilities), zebra_sites=z["facilities"])


def main():
    """Alternate method order and checkpoint each completed graph."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results/zebra"))
    parser.add_argument("--instances", nargs="+", choices=list(OPTIMA), default=list(OPTIMA))
    args = parser.parse_args()
    bounds = {r["instance"]: r["lp_bound"] for r in json.loads((HERE / "benders.json").read_text())}
    print("Gurobi", gp.gurobi.version(), flush=True)
    with gp.Model() as warmup:
        warmup.Params.OutputFlag = 0
        warmup.addVar()
        warmup.optimize()
    rows = []
    for index, name in enumerate(args.instances):
        first = "adaptive" if index % 2 == 0 else "zebra"
        row = compare(name, load_instance(name), first, bounds[name])
        rows.append(row)
        export(rows, args.output)
        print(name, first, row["adaptive_seconds"], row["zebra_seconds"], row["branches"], flush=True)


if __name__ == "__main__":
    main()
