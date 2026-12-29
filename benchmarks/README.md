# OR-Library benchmark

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

## Reproduce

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
