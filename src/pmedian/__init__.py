"""Discrete p-median models. Gurobi is loaded only when requested."""

from .datasets.orlib import generate_params as load_instance
from .solvers.highs import p_median as classical, p_median_reformulation as radius

__all__ = ["load_instance", "classical", "radius"]
