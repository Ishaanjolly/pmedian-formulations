"""Plot paired integer solve times by OR-Library instance."""

import json
from pathlib import Path

import matplotlib.pyplot as plt


def main():
    """Render the saved ratios with parity at one and color by tree type."""
    here = Path(__file__).resolve().parent
    rows = json.loads((here / "zebra.json").read_text())
    fig, ax = plt.subplots(figsize=(12, 4.6), layout="constrained")
    ax.set_title("Adaptive time / ZEBRA-style solver time    •    Above 1× favors the ZEBRA-style solver",
                 loc="left", pad=18, weight="bold")
    ax.set_yscale("log", base=2)
    ax.axhline(1, color="#20334c", lw=1)
    for branched, color, label in [(False, "#517ba3", "Root only"),
                                   (True, "#c45119", "Branched")]:
        points = [(i, row["adaptive_over_zebra"]) for i, row in enumerate(rows, 1)
                  if bool(row["branches"]) == branched]
        if points:
            x, y = zip(*points)
            ax.vlines(x, 1, y, color=color, lw=2)
            ax.scatter(x, y, color=color, label=label)
    ax.set_xticks(range(1, len(rows) + 1))
    ax.set_xlabel("OR-Library instance number (pmed)", labelpad=10)
    ax.set_yticks([0.125, 0.25, 0.5, 1, 2, 4], ["⅛×", "¼×", "½×", "1×", "2×", "4×"])
    ax.grid(axis="y", alpha=0.2)
    ax.spines[:].set_visible(False)
    ax.legend(loc="lower left", ncols=2, frameon=False)
    fig.savefig(here / "zebra.png", dpi=140)


if __name__ == "__main__":
    main()
