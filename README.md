# P-Median with radius reformulation

Choose **p** facilities to minimize total travel distance. Compare assignment
and radius models in Python, inspect fractional LP solutions, and verify
integer decisions against 40 OR-Library instances.

[Interactive example](docs/radius.html) · [Notebook](notebooks/radius.ipynb) · [Benchmark results](benchmarks/README.md) · [Formulation guide](docs/guide.md)

Compare [enhanced two-phase Benders](docs/guide.md#enhanced-two-phase-benders) with the [original multi-cut solver on 40 graphs](benchmarks/README.md#enhanced-two-phase-benders).

Explore [ZEBRA-style dynamic reliability branching](docs/guide.md#dynamic-reliability-branching) and the [40 paired integer solves](benchmarks/README.md#zebra-style-branching-vs-adaptive-generation).

The radius model follows Sergio García, Martine Labbé and Alfredo Marín
(2011), [Solving Large p-Median Problems with a Radius Formulation](https://doi.org/10.1287/ijoc.1100.0418),
*INFORMS Journal on Computing*, 23(4), 546–556.

## Quick start

From a checkout with [uv](https://docs.astral.sh/uv/), install the package and run the
open-source HiGHS solver. No commercial license is needed.

```bash
uv sync --locked
uv run --locked pmedian-benchmark --solver highs --instances pmed2 --mode both --no-plots
```

Both models should return **4088.5** for the LP relaxation and **4093** for
the integer problem. To save CSV and JSON, append `--output results/example`.

```python
from pmedian import load_instance, radius

seconds, cost, iterations, sites = radius(*load_instance("pmed2"), mode="integer")
print(cost, sorted(sites))
```

## Adaptive radius generation

[Run the adaptive solver](docs/guide.md#adaptive-radius-generation) with Gurobi
or [inspect the 80 results](benchmarks/README.md#adaptive-radius-generation).
Across 40 integer runs it generated 248,933 of 950,059 possible deficit
variables and matched every published optimum. The LP runs matched all
40 independently computed Benders bounds.

## Explore the results

All 40 [Benders solutions](benchmarks/benders.json) match the published
integer costs. On 22 instances the LP already attains that cost. The largest
relative gap is 1.021% on pmed38. These are separate from the ongoing
direct-model timing comparison.

- Open [radius.html](docs/radius.html) locally to change the facility budget.
- Run the [worked example](notebooks/radius.ipynb) or [Python script](examples/solve.py).
- Reprice every stored facility set with `uv run --locked python benchmarks/audit.py`.
- See the [guide](docs/guide.md) for model equations, Gurobi, Benders and checkpointing.

## Development

Source lives in [src/pmedian](src/pmedian), including [datasets](src/pmedian/datasets),
[formulations](src/pmedian/formulations), [algorithms](src/pmedian/algorithms),
[solvers](src/pmedian/solvers), [analysis](src/pmedian/analysis) and
[visualization](src/pmedian/visualization). Run the suite with pytest. Optional backend tests skip when their dependencies are absent.

```bash
uv run --locked pytest
uv run --locked --extra ml pytest
uv run --locked --extra ml --extra gurobi pytest  # requires a Gurobi license
uv run --locked --extra notebooks jupyter lab
```

Commit `uv.lock` alongside dependency changes. CI tests the built package with
the ML extra on Python 3.11 and 3.12.

[MIT license](LICENSE) · [Citation](CITATION.cff) · [OR-Library data source](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/pmedinfo.html)

Use NumPy-style docstrings for Python modules, classes and functions.
Document array shapes, units, return values and solver-specific behavior
where relevant. Run `uv run --locked pytest tests/test_docstrings.py` to
check coverage and parameter names without loading a solver.
