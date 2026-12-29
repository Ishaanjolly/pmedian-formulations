# P-Median with radius reformulation

Choose **p** facilities to minimize total travel distance. Compare assignment
and radius models in Python, inspect fractional LP solutions, and verify
integer decisions against 40 OR-Library instances.

[Interactive example](docs/radius.html) · [Notebook](notebooks/radius.ipynb) · [Benchmark results](benchmarks/README.md) · [Formulation guide](docs/guide.md)

## Quick start

From a checkout with Python 3.11 or newer, install the package and run the
open-source HiGHS solver. No commercial license is needed.

```bash
python -m pip install -e .
pmedian-benchmark --solver highs --instances pmed2 --mode both --no-plots
```

Both models should return **4088.5** for the LP relaxation and **4093** for
the integer problem. To save CSV and JSON, append `--output results/example`.

```python
from pmedian import load_instance, radius

seconds, cost, iterations, sites = radius(*load_instance("pmed2"), mode="integer")
print(cost, sorted(sites))
```

## Explore the results

All 40 [Benders solutions](benchmarks/benders.json) match the published
integer costs. On 22 instances the LP already attains that cost. The largest
relative gap is 1.021% on pmed38. These are separate from the ongoing
direct-model timing comparison.

- Open [radius.html](docs/radius.html) locally to change the facility budget.
- Run the [worked example](notebooks/radius.ipynb) or [Python script](examples/solve.py).
- Reprice every stored facility set with `python benchmarks/audit.py`.
- See the [guide](docs/guide.md) for model equations, Gurobi, Benders and checkpointing.

## Development

Source lives in [src/pmedian](src/pmedian), including [datasets](src/pmedian/datasets),
[formulations](src/pmedian/formulations), [algorithms](src/pmedian/algorithms),
[solvers](src/pmedian/solvers), [analysis](src/pmedian/analysis) and
[visualization](src/pmedian/visualization). Run `python -m unittest discover`
after installation. Optional extras are `ml`, `notebooks` and `gurobi`.

Earlier scripts have moved into the package. See the [migration table](docs/migration.md).

[MIT license](LICENSE) · [Citation](CITATION.cff) · [OR-Library data source](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/pmedinfo.html)
