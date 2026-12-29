# OR-Library benchmark

## Enhanced two-phase Benders

[Paired timings](two_phase.csv) · [Facility sets and counters](two_phase.json) · [Method and limitations](../docs/guide.md#enhanced-two-phase-benders)

Both versions matched all 40 published optima and agreed on every LP bound.
The enhanced variant took **36.14 s** versus **57.08 s** for the original
multi-cut solver, a 36.7% reduction in total wall time. It was faster on 39
graphs. The exception was pmed18. The median paired baseline-to-enhanced
time ratio was 1.37×.

The enhanced solver fixed 12,406 opening variables across the suite, removed
13,165 master cuts and added 2,243 lazy cuts. Phase one took 4.61 s in total.
Counts are summed across graphs. Each pair used the same distance matrix
with alternating solve order, one Gurobi 14.0.0 thread and a shared Apple M1.
This single pass compares the two Benders variants. The ZEBRA-style experiment
below ran separately, so its timings are outside this paired comparison.

```sh
uv run --locked --extra gurobi python benchmarks/run_two_phase.py
```

The runner saves new results in `results/two_phase.{json,csv}`. Run
`uv run --locked python benchmarks/audit.py` to verify the published snapshots
without Gurobi.

## ZEBRA-style branching vs adaptive generation

Both solvers matched all 40 published optima. The ZEBRA-style solver was
faster on 34 graphs, but adaptive generation finished the suite sooner.
On pmed36 and pmed38 alone, the custom tree took about 112 extra seconds.

| ZEBRA-style search | Graphs | ZEBRA-style wins | Adaptive total (s) | ZEBRA-style total (s) | Median adaptive / ZEBRA-style |
|---|---:|---:|---:|---:|---:|
| All | 40 | 34 | 162.56 | 254.77 | 1.77× |
| Root only | 21 | 20 | 6.58 | 2.75 | 2.24× |
| Branched | 19 | 14 | 155.98 | 252.01 | 1.48× |

Across 485 branching decisions, 321 selected a facility already considered
reliable. Of 1,590 directional LP probes, 1,340 reached the iteration limit.
Probe scores guide selection and never certify pruning.

[Paired CSV](zebra.csv) · [Decisions and counters](zebra.json) · [Algorithm and differences from ZEBRA](../docs/guide.md#dynamic-reliability-branching)

![Adaptive wall time divided by ZEBRA-style wall time for each instance, with branched trees highlighted](zebra.png)

Each integer solver started with three radii per customer and used one
Gurobi 14.0.0 thread on an Apple M1. We warmed up Gurobi once and alternated
which solver ran first. Timings include the root relaxation and exclude graph
loading and external verification. Other workloads overlapped this single
pass. Treat small differences as provisional.

Both methods generate radii adaptively. The baseline uses Gurobi's integer
optimizer. The ZEBRA-style solver manages its own tree and incumbent.
Only the branched subset exercised the branching rule. A controlled test
of that rule would keep the tree code fixed and swap the selection policy.

Reproduce with a Gurobi license for the solves. The audit and plot work
without a license. The audit recomputes both costs from the saved zero-based
facility indices and checks the ZEBRA-style root bounds against Benders.

```sh
uv run --locked --extra gurobi python benchmarks/run_zebra.py --output benchmarks/zebra
uv run --locked python benchmarks/audit_zebra.py
uv run --locked python benchmarks/plot_zebra.py
```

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
