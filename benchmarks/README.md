# OR-Library benchmark

## Adaptive radius generation

[80 runs](adaptive.csv) · [Opening weights, prefix lengths and bounds](adaptive-certificates.json) · [Algorithm](../docs/guide.md#adaptive-radius-generation)

All 40 LP objectives agree with the independently computed Benders LP bounds.
All 40 integer solutions match the published OR-Library optima. The solver
never reads these reference costs. The runner checks them after each solve.

| Mode | Generated / available increments | Median omitted per graph | Median solves | Median wall time | Total wall time |
|---|---:|---:|---:|---:|---:|
| LP | 248,767 / 950,059 | 83.51% | 5 | 0.134 s | 16.38 s |
| Integer | 248,933 / 950,059 | 83.51% | 6 | 0.333 s | 141.11 s |

The integer runs omitted **73.80%** of all available increments pooled across
the 40 graphs. The median gives each graph equal weight. The slowest integer
solve was pmed36 at 48.94 seconds. On pmed40 the algorithm opened 90 sites
at cost 5,128 using 5,535 of 35,426 increments.

![Generated threshold savings and elapsed time by mode](adaptive.png)

### Protocol and reproduction

The run used Gurobi 14.0.0 on Apple M1, one solver thread, three initial
increments per customer, and a shared 7,200-second budget per mode per graph.
The integer phase disabled presolve and cuts and set both MIP gaps to zero.
Each integer run starts from scratch and includes its own LP phase. Timing
includes model construction, expansion and validation inside the solver
function, excluding graph loading and external reference checks. These are
single observations during concurrent work, unsuitable for speedup claims.

From the repository root, audit without a Gurobi license or recompute with one.

```bash
uv run --locked python benchmarks/audit_adaptive.py
uv run --locked --extra gurobi python benchmarks/run_adaptive.py --output results/adaptive
uv run --locked python benchmarks/audit_adaptive.py --input results/adaptive
```

The audit reads the original graphs, checks opening budgets and prefix
coverage, and reconstructs service costs from nearest available opening
mass. It checks the saved bounds and references without re-solving the models.
Run `uv run --locked python benchmarks/plot_adaptive.py` to redraw the figure.

## Benders and structural counts

[Solutions and open sites](benders.json) · [Structural features and LP gaps](structure.csv)

All 40 integer solutions match the published OR-Library costs. The LP matches
the integer cost on 22 instances. The largest relative gap is 1.021% on pmed38.
All 40 cumulative radius models have more matrix nonzeros than the classical
assignment model, despite using fewer columns.

| pmed40 · 900 customers, 90 sites | Columns | Rows | Matrix nonzeros |
|---|---:|---:|---:|
| Assignment | 810,900 | 810,901 | 2,430,900 |
| Cumulative radius | 36,326 | 35,427 | 14,965,310 |
| Sparse shells | 36,326 | 35,427 | 879,859 |

These are algebraic counts before presolve, excluding variable bounds. They
do not predict a runtime winner. Shell and cumulative columns have the same
objective. Each shell links only to its predecessor and sites in that shell.

## Reproduce the Benders results

From an installed checkout, run `uv run --locked python benchmarks/audit.py` to rebuild the
features and reprice all 40 sets of zero-based sites without Gurobi. The audit
checks costs against the original graphs and the reference values. It checks
that bounds are plausible but does not re-solve the relaxations.

To regenerate solutions with a suitable Gurobi license, run
`uv run --locked --extra gurobi pmedian-benders --output results/benders`. The raw snapshot was generated
with Gurobi 14.0.0 on an Apple M1, one thread per solve, zero MIP gaps, 7200 s
limit, using the algorithm in commit 9d4e9d1. Each timing is a single
observation including cut generation and LP and integer phases. Other jobs
were running concurrently. Do not interpret these as isolated speed tests.

The LP and integer results here come from the Benders master. The original
direct model comparison is a separate experiment.
