"""Run the experimental Lagrangian relaxation on one graph with Gurobi."""

from pmedian import load_instance
from pmedian.algorithms.lagrangian import subgradient_optimization

if __name__ == "__main__":
    n, _, p, d, levels, counts, _ = load_instance("pmed1")
    bounds = subgradient_optimization(counts, n, p, d, levels, max_iter=10)
    print("Best lower bound", max(bounds))
