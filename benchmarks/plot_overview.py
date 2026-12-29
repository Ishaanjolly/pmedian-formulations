"""Render the README comparison from the audited OR-Library runs."""

import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt


def main():
    """Compare integer radius model sizes and total paired Benders runtimes."""
    here = Path(__file__).resolve().parent
    with (here / "adaptive.csv").open() as source:
        rows = [r for r in csv.DictReader(source) if r["mode"] == "integer"]
    paired = json.loads((here / "two_phase.json").read_text())
    if len(rows) != 40 or [r["instance"] for r in paired] != [r["instance"] for r in rows]:
        raise ValueError("Expected 40 matched instances")
    fig, axes = plt.subplots(1, 2, figsize=(12, 3.3), facecolor="#f6f5ef")
    fig.subplots_adjust(left=.04, right=.96, top=.70, bottom=.18, wspace=.18)
    fig.text(.04, .86, "OR-LIBRARY    /    40 INTEGER INSTANCES", color="#12675e",
             weight="bold", size=12)
    panels = [
        ("Radius deficit variables", ["All radii", "Adaptive"],
         [sum(int(r[key]) for r in rows) for key in ("full", "generated")], ",d", ""),
        ("Benders wall time", ["Original", "Enhanced"],
         [sum(r[key] for r in paired) for key in ("baseline_seconds", "seconds")], ".2f", " s"),
    ]
    for ax, (title, labels, values, fmt, unit) in zip(axes, panels):
        ax.set_title(title, loc="left", fontsize=16, color="#152f31", weight="bold")
        ax.set(xlim=(0, values[0]), ylim=(-.35, 2))
        ax.axis("off")
        for y, label, value, color in zip([1, 0], labels, values, ["#657889", "#12675e"]):
            ax.barh(y, value, height=.24, color=color)
            ax.text(0, y+.22, label, color="#152f31", size=12)
            ax.text(values[0], y+.22, format(value, fmt)+unit, ha="right", weight="bold",
                    color="#152f31", size=12)
        ax.text(0, -.72, f"{1-values[1]/values[0]:.1%} reduction", color="#12675e",
                size=13, weight="bold")
    fig.savefig(here / "overview.png", dpi=150)


if __name__ == "__main__":
    main()
