"""Run both adaptive modes and compare with independent OR-Library references."""

import argparse
import json
from pathlib import Path

from pmedian import load_instance
from pmedian.algorithms.adaptive_radius import solve
from pmedian.analysis.references import OPTIMA, close
from pmedian.analysis.results import export

HERE = Path(__file__).resolve().parent


def main():
    """Record complete, verified results and per-instance solution certificates."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results/adaptive"))
    parser.add_argument("--instances", nargs="+", choices=list(OPTIMA), default=list(OPTIMA))
    parser.add_argument("--initial-radii", type=int, default=3)
    args = parser.parse_args()
    references = {r["instance"]: r for r in json.loads((HERE / "benders.json").read_text())}
    rows = []
    certificates = {}
    for name in args.instances:
        instance = load_instance(name)
        n, _, p, *_ = instance
        for mode in ("lp", "integer"):
            result = solve(instance, mode=mode, initial_radii=args.initial_radii)
            reference = references[name]["lp_bound"] if mode == "lp" else OPTIMA[name]
            if not close(reference, result.objective):
                raise RuntimeError(f"{name} {mode}: {result.objective} != {reference}")
            rows.append(dict(
                instance=name, mode=mode, n=n, p=p, initial_radii=args.initial_radii,
                objective=result.objective, reference=reference, rounds=result.generation_rounds,
                generated=result.generated_radii, full=result.full_radii,
                omitted_pct=100 * (1 - result.generated_radii/result.full_radii),
                seconds=result.seconds,
            ))
            certificates[f"{name}-{mode}"] = dict(
                openings={j: w for j, w in enumerate(result.weights) if w != 0},
                active=result.active, bounds=result.bounds,
            )
            export(rows, args.output)
            target = Path(str(args.output) + "-certificates.json")
            temp = target.with_suffix(".tmp")
            temp.write_text(json.dumps(certificates, allow_nan=False) + "\n")
            temp.replace(target)
            print(f"{len(rows):2} {name} {mode} {result.objective:g} "
                  f"{result.generated_radii}/{result.full_radii} {result.seconds:.2f}s", flush=True)


if __name__ == "__main__":
    main()
