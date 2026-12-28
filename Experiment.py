"""Compatibility entry point. New code should import pmedian.analysis.benchmark."""

from src.pmedian.analysis.benchmark import main, compare, INSTANCES, plot_matches

if __name__ == "__main__":
    main()
