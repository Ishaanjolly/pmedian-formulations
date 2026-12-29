"""Time the original and enhanced Benders solvers in alternating order."""

from pathlib import Path

import gurobipy as gp

from pmedian import load_instance
from pmedian.algorithms.benders import benders
from pmedian.analysis.references import OPTIMA, close
from pmedian.analysis.results import export


def main():
    """Save paired results after checking each objective and relaxation."""
    print(gp.gurobi.version())
    with gp.Model() as warmup:
        warmup.Params.OutputFlag = 0
        warmup.optimize()
    rows = []
    for index, (name, optimum) in enumerate(OPTIMA.items()):
        n, _, p, d, *_ = load_instance(name)
        pair = {}
        for enhanced in (bool(index % 2), not bool(index % 2)):
            result = benders(d, p, enhanced=enhanced)
            del result["weights"]
            if not close(result["objective"], optimum):
                raise RuntimeError(f"{name} objective mismatch")
            pair[enhanced] = result
        if not close(pair[False]["lp_bound"], pair[True]["lp_bound"]):
            raise RuntimeError(f"{name} relaxation mismatch")
        rows.append(dict(instance=name, n=n, p=p, enhanced_first=bool(index % 2),
                         baseline_seconds=pair[False]["seconds"],
                         baseline_cuts=pair[False]["cuts"], **pair[True]))
        export(rows, Path("results/two_phase"))
        print(name, pair[False]["seconds"], pair[True]["seconds"], flush=True)


if __name__ == "__main__":
    main()
