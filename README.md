# pmedian-formulations

[![PyPI version](https://img.shields.io/pypi/v/pmedian-formulations)](https://pypi.org/project/pmedian-formulations/)
[![Download files from PyPI](https://img.shields.io/badge/downloads-PyPI-3776AB)](https://pypi.org/project/pmedian-formulations/#files)
[![Tests](https://github.com/Ishaanjolly/pmedian-formulations/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Ishaanjolly/pmedian-formulations/actions/workflows/tests.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-315b81)](pyproject.toml)
[![License MIT](https://img.shields.io/badge/license-MIT-12675e)](LICENSE)
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/Ishaanjolly/pmedian-formulations/blob/main/notebooks/medoids.ipynb)

**Pick p locations that minimize total distance to the nearest one.**
Choose warehouses from candidate sites or representative records from a dataset.
Solve both problems in Python with the open-source HiGHS solver, then explore
how radius generation and Benders decomposition change the optimization.

[Interactive demo](docs/radius.html) · [Clustering notebook](notebooks/medoids.ipynb) · [Benchmark data](benchmarks/README.md) · [Algorithm guide](docs/guide.md)

## What changes when you generate only the radii you need?

![Across 40 instances adaptive generation used 248,933 of 950,059 deficit variables. Enhanced Benders took 36.14 seconds versus 57.08 seconds for the original.](benchmarks/overview.png)

Both experiments recovered **40 of 40 published integer optima**.
The left chart counts variables before presolve. The right compares two
Benders implementations in one paired run on an Apple M1 with one Gurobi
thread. Enhanced Benders was faster on 39 graphs. [See the exception, timings and methodology](benchmarks/README.md#enhanced-two-phase-benders).

## Solve your first instance

From a checkout with [uv](https://docs.astral.sh/uv/), run both the assignment
and radius formulations. No commercial license or data download is needed.

```bash
uv sync --locked
uv run --locked pmedian-benchmark --solver highs --instances pmed2 --mode both --no-plots
```

Both models should return **4088.5** for the LP relaxation and **4093** for
the integer problem. Append `--output results/example` to save CSV and JSON.

```python
from pmedian import load_instance, radius

seconds, cost, iterations, sites = radius(*load_instance("pmed2"), mode="integer")
print(cost, sorted(sites))
```

Download [radius.html](docs/radius.html) and open it locally to vary the
facility budget and see which distance increments contribute to the cost.
For a worked mathematical example, open the [radius notebook](notebooks/radius.ipynb).

## Select representative observations

A medoid is an actual row of your dataset. Fit the scikit-learn-compatible
estimator on a small dataset with `uv run --locked --extra ml python examples/medoids.py`.

```python
from pmedian.cluster import PMedianClustering
from sklearn.datasets import make_blobs

X, _ = make_blobs(n_samples=30, centers=3, random_state=42)
model = PMedianClustering(n_clusters=3, metric="euclidean").fit(X)
print(model.medoid_indices_)  # [21 28 12]
print(model.predict([[0, 0]]))
```

[Explore the assignments](notebooks/medoids.ipynb) and check the cost with a
second formulation. The example uses a dense distance matrix, so memory grows
quadratically with sample count. Colab installs a pinned GitHub revision and
requires public access to the repository.

Use `sample_weight` to represent demand, `transform(X)` to build distance
features, and `score(X)` for negative total distance. With
`metric="precomputed"`, pass a square training matrix and query distances
to every training row. See the [weighted example and pipeline](docs/guide.md#weighted-clustering-and-custom-distances).

## Compare solvers

| Approach | Backend | What to investigate |
|---|---|---|
| [Assignment and radius](docs/guide.md) | HiGHS or Gurobi | Compare LP bounds, integer choices and model sizes |
| [Adaptive radius generation](docs/guide.md#adaptive-radius-generation) | Gurobi | Generate distance increments only when needed |
| [ZEBRA-style search](docs/guide.md#dynamic-reliability-branching) | Gurobi LPs | Inspect branching choices and [root-only cases](benchmarks/README.md#zebra-style-branching-vs-adaptive-generation) |
| [Two-phase Benders](docs/guide.md#enhanced-two-phase-benders) | Gurobi | Compare rounding, cut reduction and variable fixing |

The research implementations adapt [García, Labbé and Marín (2011)](https://doi.org/10.1287/ijoc.1100.0418)
and [Durán-Mateluna, Ales and Elloumi (2023)](https://www.sciencedirect.com/science/article/pii/S0377221722008864).
The guide describes differences from the authors’ implementations. Reproducing
the advanced runs requires a suitable Gurobi license. Audit the published
solutions without one.

```bash
uv run --locked python benchmarks/audit.py
uv run --locked python benchmarks/audit_adaptive.py
uv run --locked python benchmarks/audit_zebra.py
uv run --locked python benchmarks/plot_overview.py
```

## Development

```bash
uv run --locked pytest
uv run --locked --extra ml pytest
uv run --locked --extra ml --extra gurobi pytest
uv run --locked --extra notebooks --extra ml jupyter lab
```

CI tests the installed package on Python 3.11 and 3.12. Tests for unavailable
optional solvers skip. Keep `uv.lock` in sync and use NumPy-style docstrings.
See [source](src/pmedian), [examples](examples) and [tests](tests).

[MIT license](LICENSE) · [Cite the software](CITATION.cff) · [OR-Library source](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/pmedinfo.html) · [Dataset license](src/pmedian/datasets/data/LICENSE)
