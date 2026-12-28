"""Compatibility entry point. New code should import pmedian.formulations.classical."""

from src.pmedian.formulations.classical import p_median

if __name__ == "__main__":
    from Parser import generate_params
    print(p_median(*generate_params("pmed3")))
