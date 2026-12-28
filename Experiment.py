"""Compare the classical and radius models on the bundled p-median instances."""

from math import isclose
from pathlib import Path

INSTANCES = tuple(f"pmed{i}" for i in range(1, 41))


def compare(name, params, classical, radius):
    t1, obj1, it1, _ = classical(*params)
    t2, obj2, it2, _ = radius(*params)
    return {
        "Instance": name, "n": params[0], "p": params[2],
        "Classical objective": obj1, "Radius objective": obj2,
        "Classical iterations": it1, "Radius iterations": it2,
        "Classical seconds": t1, "Radius seconds": t2,
        "Check": "OK" if isclose(obj1, obj2, rel_tol=1e-9, abs_tol=1e-6) else "MISMATCH",
    }


def plot_matches(rows):
    import matplotlib.pyplot as plt

    output = Path("Image")
    output.mkdir(exist_ok=True)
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


def main():
    from prettytable import PrettyTable
    from Parser import generate_params
    from Base_P_median_model import p_median
    from Reformulation_model import p_median_reformulation

    rows = [compare(name, generate_params(name), p_median, p_median_reformulation)
            for name in INSTANCES]
    table = PrettyTable(list(rows[0]))
    for row in rows:
        table.add_row(list(row.values()))
    print(table)
    matches = [row for row in rows if row["Check"] == "OK"]
    if matches:
        plot_matches(matches)
    if len(matches) != len(rows):
        raise SystemExit(f"{len(rows) - len(matches)} objective mismatches excluded from plots")


if __name__ == "__main__":
    main()
