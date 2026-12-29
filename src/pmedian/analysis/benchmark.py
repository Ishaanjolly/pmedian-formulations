"""Compare the classical and radius models on the bundled p-median instances."""

import argparse
from ..visualization.plots import plot_matches
from ..analysis.references import validate
from ..analysis.results import export, load_checkpoint
from pathlib import Path

INSTANCES = tuple(f"pmed{i}" for i in range(1, 41))


def compare(name, params, classical, radius, mode="lp"):
    """Compare both formulations and check the resulting objectives.

    Parameters
    ----------
    name : str
        Instance identifier used to look up a reference cost.
    params : tuple
        Seven model inputs returned by load_instance.
    classical : callable
        Assignment solver accepting the model inputs and mode.
    radius : callable
        Radius solver accepting the same inputs as the assignment solver.
    mode : {"lp", "integer"}
        Relax opening decisions or require exactly p binary openings.

    Returns
    -------
    dict
        Objectives, iteration counts, solve times and validation fields.
    """
    t1, obj1, it1, sites1 = classical(*params, mode=mode)
    t2, obj2, it2, sites2 = radius(*params, mode=mode)
    row = {
        "Instance": name, "Mode": mode, "n": params[0], "p": params[2],
        "Classical objective": obj1, "Radius objective": obj2,
        "Classical iterations": it1, "Radius iterations": it2,
        "Classical seconds": t1, "Radius seconds": t2,
    }
    validate(row, params, (sites1, sites2))
    return row


def main():
    """Compare the selected solver and modes from the command line."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solver", choices=("gurobi", "highs"), default="gurobi")
    parser.add_argument("--mode", choices=("lp", "integer", "both"), default="lp")
    parser.add_argument("--instances", nargs="+", choices=INSTANCES, default=INSTANCES)
    parser.add_argument("--no-plots", action="store_true")
    parser.add_argument("--output", type=Path, help="Prefix for CSV and JSON snapshots")
    parser.add_argument("--resume", action="store_true", help="Continue a matching JSON snapshot")
    args = parser.parse_args()
    if args.resume and not args.output:
        parser.error("--resume needs --output")
    modes = ("lp", "integer") if args.mode == "both" else (args.mode,)

    from prettytable import PrettyTable
    from ..datasets.orlib import generate_params
    if args.solver == "highs":
        from ..solvers.highs import p_median, p_median_reformulation
    else:
        from ..formulations.classical import p_median
        from ..formulations.radius import p_median_reformulation

    requests = [(name, mode) for name in args.instances for mode in modes]
    rows = load_checkpoint(args.output, args.solver, requests) if args.resume else []
    previous = None
    for name, mode in requests[len(rows):]:
        print(f"[{len(rows)+1}/{len(requests)}] {name} {mode}", flush=True)
        if name != previous:
            params = generate_params(name)
            previous = name
        rows.append(compare(name, params, p_median, p_median_reformulation, mode))
        rows[-1]["Solver"] = args.solver
        if args.output:
            export(rows, args.output)
    if args.resume:
        export(rows, args.output)  # Rebuild CSV if the two snapshots were interrupted.
    table = PrettyTable(list(rows[0]))
    for row in rows:
        table.add_row(list(row.values()))
    print(table)
    matches = [row for row in rows if row["Check"] == "OK"]
    if not args.no_plots:
        for mode in modes:
            subset = [row for row in matches if row["Mode"] == mode]
            if subset:
                plot_matches(subset)
    if len(matches) != len(rows):
        raise SystemExit(f"{len(rows) - len(matches)} failed validation checks")


if __name__ == "__main__":
    main()
