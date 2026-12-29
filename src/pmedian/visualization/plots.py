"""Plot iteration counts and runtime comparisons."""

from pathlib import Path


def plot_matches(rows):
    """Save and display five plots for a single solver and mode.

    Parameters
    ----------
    rows : list of dict
        Nonempty sequence of benchmark records with matching fields.
    """
    import matplotlib.pyplot as plt

    output = Path("Image") / rows[0]["Solver"] / rows[0]["Mode"]
    output.mkdir(parents=True, exist_ok=True)
    for x, y, filename in [
        ("n", "Classical iterations", "n_iterations_count1.png"),
        ("n", "Radius iterations", "n_iterations_count2.png"),
        ("n", "Classical seconds", "n_T1.png"),
        ("n", "Radius seconds", "n_T2.png"),
        ("Classical seconds", "Radius seconds", "T1_T2.png"),
    ]:
        plt.plot([r[x] for r in rows], [r[y] for r in rows])
        plt.xlabel(x)
        plt.ylabel(y)
        plt.title(f"{x} vs {y}")
        plt.savefig(output / filename)
        plt.show()
        plt.close()
