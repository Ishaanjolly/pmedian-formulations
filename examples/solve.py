"""Run with uv run --locked python examples/solve.py after installing pmedian-formulations."""

from pmedian import load_instance, radius

params = load_instance("pmed2")
for mode in ("lp", "integer"):
    seconds, value, _, openings = radius(*params, mode=mode)
    print(f"{mode} objective {value:g} in {seconds:.3f}s")
    if mode == "integer":
        print("Open sites", sorted(openings))
