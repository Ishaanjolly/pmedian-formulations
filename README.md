# P-Median with radius reformulation

Choose **p** sites to minimize the total distance from every customer to
their nearest open facility. Compare assignment variables with a model that
charges for each distance threshold a customer must cross.

[40-instance benchmark](benchmarks/README.md) · [Quick start](#quick-start-with-highs) · [Worked example](docs/radius.html) · [Python example](examples/solve.py) · [Citation](CITATION.cff)

## Explore the radius formulation

Open
[`docs/radius.html`](docs/radius.html) locally in a browser. It works offline.
Change the facility budget and inspect any of the eight customers.

With two sites open, one optimum places facilities at D and F for a total
distance of 21. Customer A is 3 units from D. Its distinct distances start
at 0 and 3. At radius 0 no site is open, so A pays the first increment of
3. At radius 3 the facility at D is reachable, so every later increment
contributes zero.

For customer $i$, sort its distinct distances as $0=D_{i0}<\cdots<D_{iK_i}$.
For each $k<K_i$, let $z_{ik}$ cover any shortfall in nearby open sites.

$$
z_{ik} + \sum_{j:d_{ij}\le D_{ik}} y_j \ge 1, \qquad z_{ik} \ge 0.
$$

The radius objective sums $(D_{i,k+1}-D_{ik})z_{ik}$ over customers and
thresholds. With binary openings, the paid increments add up to the
nearest open distance. Fractional openings can pay part of an increment.

## Quick start with HiGHS

Run from the repository root in a fresh Python 3.11 environment.
HiGHS is open source and requires no license key.

```bash
python -m pip install -e .
pmedian-benchmark --solver highs --instances pmed2 --mode both --no-plots --output results/example
```

For pmed2, expect an LP bound of **4088.5**, an integer optimum of **4093**
and a gap of about **0.11%** in both formulations. Solver times vary.
Use small subsets first. Larger graphs can require considerable time and memory.

## Gurobi

The default solver remains Gurobi for existing scripts. Install gurobipy
separately and configure a license suitable for the instance size.

```bash
python Experiment.py --instances pmed1 --mode both --no-plots
python Experiment.py --mode lp
python Experiment.py --mode integer
```

The default is `lp` on all 40 instances. LP allows fractional facility openings
and gives a lower bound. Integer mode opens exactly p sites. Assignment and
radius variables can remain continuous because fixed binary openings allow
each customer to use a nearest open site. The radius model assumes each
customer has a candidate site at distance zero.

`both` reports separate rows and checks agreement between formulations within
each mode. Plots go to `Image/<solver>/lp` and `Image/<solver>/integer`. Each solve uses one thread
and a two-hour limit. A non-optimal solver status stops the run.

Both Python model functions accept a keyword-only `mode="lp"` or
`mode="integer"` and return solver seconds, objective, simplex iterations and
opening decisions. **API change:** LP now returns a dictionary of all opening
weights instead of a thresholded set. Integer mode returns a set of open site
indices. Site indices start at zero.

Run the tests with `python -m unittest discover`. Mode tests run for each installed solver.

## Checking results

Each integer solve must match the [OR-Library optimum](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/files/pmedopt.txt)
and the cost recomputed from exactly p open sites. For LP rows the reported
gap is 100 × (known optimum − LP bound) / known optimum. The check verifies
agreement and a valid bound, not an independent proof of the LP optimum.
Reference costs assume the original bundled instances.

## Saving a run

Append `--output results/run1` to write `results/run1.csv` and
`results/run1.json`. Both files are replaced after each completed comparison,
including failed validation checks. Use a fresh prefix per run. A stopped run
retains completed rows, and adding `--resume` to the same command continues from
the JSON snapshot. Keep the input files, solver version and code unchanged.
The runner checks the solver name, instance order, mode and validation status,
but cannot detect changes to your environment or data.

## Multi-cut Benders decomposition

With Gurobi installed, run the following from the repository root.

```bash
python benders.py --instances pmed1 pmed2 --output results/benders
```

Omit `--instances` to run all 40. The master has one opening variable per
candidate and one service cost per customer. For any radius $r$, the service
cost is at least $r-\sum_j\max(0,r-d_{ij})y_j$. The first radius containing
one unit of opening mass maximizes this bound. The algorithm adds violated
cuts to the continuous master, then uses lazy cuts at integer incumbents.
It checks the final site count, recomputes the cost and verifies it against
the published optimum. Timings include cut generation and both solve phases,
so they are not directly comparable to the solver-only times in Experiment.py.

## Sparse distance shells

`strengthened.p_median_reformulation` has the same signature as the cumulative
radius model. For each successive radius it requires the new deficit plus
openings **at that exact distance** to cover the previous deficit (initially
one). Adding these inequalities recovers the cumulative constraints. Conversely,
for fixed openings the smallest deficits are the positive parts of one minus
cumulative opening mass, which satisfy all shell inequalities. Thus this
strengthens the extended constraints without improving the optimal LP bound.
Each opening appears at most once per customer in these rows. The legacy
`Tigher_reformulation` import now points to this implementation.

## Repository layout

The installable package lives in [src/pmedian](src/pmedian). The original
root modules forward earlier imports and script commands to this package.

| Directory | Contents |
| --- | --- |
| [formulations](src/pmedian/formulations) | Classical, radius and sparse shell Gurobi models |
| [algorithms](src/pmedian/algorithms) | Benders and the original experimental Lagrangian code |
| [solvers](src/pmedian/solvers) | HiGHS models and Gurobi solve settings |
| [datasets](src/pmedian/datasets) | OR-Library graph loading and shortest paths |
| [visualization](src/pmedian/visualization) | Benchmark plots |
| [analysis](src/pmedian/analysis) | Benchmark CLI, reference checks and exports |
| [tests](tests) | Run `python -m unittest discover` after installation |

The software is MIT licensed. The bundled benchmark files come from
[J. E. Beasley's OR-Library](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/pmedinfo.html).
Install optional dependencies with `python -m pip install -e '.[gurobi,ml,notebooks]'`.
