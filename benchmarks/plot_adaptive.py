"""Plot threshold generation and elapsed time for the 40 adaptive runs per mode."""

import csv
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import PercentFormatter

HERE = Path(__file__).resolve().parent


def main():
    """Save a paired chart from the published adaptive CSV without running a solver."""
    with (HERE / "adaptive.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.3))
    fig.subplots_adjust(left=0.075, right=0.97, top=0.72, bottom=0.20, wspace=0.24)
    fig.text(0.055, 0.895, "Adaptive radius generation", fontsize=17, weight="bold", color="#16324b")
    fig.text(0.055, 0.815, "40 OR-Library graphs  /  three initial thresholds per customer",
             color="#46586a", fontsize=10)
    for mode, label, color, marker in [
        ("integer", "Integer", "#12665b", "o"), ("lp", "LP", "#c44c1b", "x")
    ]:
        data = [r for r in rows if r["mode"] == mode]
        share = [int(r["p"]) / int(r["n"]) for r in data]
        omitted = [float(r["omitted_pct"]) for r in data]
        seconds = [float(r["seconds"]) for r in data]
        left.scatter(share, omitted, s=34, color=color, alpha=.82, marker=marker, label=label)
        right.scatter(np.arange(1, len(data)+1), seconds, s=26, color=color, alpha=.82, marker=marker)
    for ax in (left, right):
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=6, colors="#46586a", labelsize=9)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#dae3ea")
    left.set(xlabel="Facilities as a share of sites (p/n)", ylabel="Radius variables omitted")
    left.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    left.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    right.set(yscale="log", xlabel="Instance number", ylabel="Wall time (seconds, log scale)")
    fig.legend(loc="upper right", bbox_to_anchor=(.98, .97), frameon=False, ncol=2)
    fig.text(.055, .035, "Single observations on shared hardware. Integer time includes the LP phase.",
             fontsize=9, color="#46586a")
    fig.savefig(HERE / "adaptive.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    main()
