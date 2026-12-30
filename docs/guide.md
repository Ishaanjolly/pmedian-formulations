# Formulations and experiments

## Explore the radius formulation

The cumulative model follows [García, Labbé and Marín (2011)](https://doi.org/10.1287/ijoc.1100.0418).
The HiGHS and Gurobi implementations build all distance thresholds up front.
The paper also describes a column-generation algorithm embedded in
branch-and-bound, which these implementations do not reproduce.

Open [the interactive explorer](radius.html) locally in a browser. It works offline.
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

## Gurobi

The default solver remains Gurobi for existing scripts. Install gurobipy
separately and configure a license suitable for the instance size.

```bash
uv run --locked --extra gurobi pmedian-benchmark --instances pmed1 --mode both --no-plots
uv run --locked --extra gurobi pmedian-benchmark --mode lp
uv run --locked --extra gurobi pmedian-benchmark --mode integer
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

Run the tests with `uv run --locked pytest`. Mode tests run for each installed solver.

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

## Weighted clustering and custom distances

Install the ML extra with `uv sync --locked --extra ml`. Both the radius and
classical formulations use HiGHS. For features, choose Manhattan (default)
or Euclidean distance. For routes, embeddings or another dissimilarity,
pass a precomputed matrix.

```python
import numpy as np
from pmedian.cluster import PMedianClustering

# Three sites on a line, with demand concentrated at the last one.
D = np.array([[0, 2, 5], [2, 0, 3], [5, 3, 0]])
w = np.array([1, 1, 4])
model = PMedianClustering(1, metric="precomputed")
model.fit(D, sample_weight=w)
print(model.medoid_indices_)               # [2]
print(model.transform([[4, 2, 1]]))       # [[1.]]
print(model.score(D, sample_weight=w))     # -8.0
assert np.isclose(model.score(D, sample_weight=w), -model.objective_)
```

- Fit with a finite, nonnegative square matrix. Entry `D[i, j]` is the cost
  from observation i to candidate j. The diagonal must be zero. Directed
  costs are allowed. In this mode `cluster_centers_` is `None`.
- To predict, transform or score a new batch, supply one column per original
  training observation in its original order, including zero-weight rows.
  For feature metrics, pass the original feature columns instead.
- `sample_weight` supplies one nonnegative demand per observation. Zero-weight
  rows are omitted from optimization but still get a label. At least
  `n_clusters` rows must have positive weight.
- `transform` returns raw distances with shape `(n_queries, n_clusters)`.
  Column j corresponds to `medoid_indices_[j]`. Feature-based medoids are
  ordered lexicographically by coordinates. Precomputed medoids are ordered
  by training index. Ties in prediction go to the first column.
- `score` returns the negative sum of nearest distances. Supply evaluation
  weights explicitly, even on the training set. Larger scores are better.
  Compare on the same observations and weights at a fixed cluster count.
  Increasing the cluster budget can improve this objective by construction.

Use the estimator as a feature transformer in a scikit-learn pipeline.

```python
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from pmedian.cluster import PMedianClustering

pipeline = make_pipeline(StandardScaler(), PMedianClustering(2))
features = pipeline.fit_transform([[0], [1], [8], [10]])
assert features.shape == (4, 2)
```

Run `uv run --locked --extra ml pytest tests/test_cluster.py` for the official
estimator checks and dedicated tests of directed distances, cross-validation
and weighting.

## Multi-cut Benders decomposition

With Gurobi installed, run the following from the repository root.

```bash
uv run --locked --extra gurobi pmedian-benders --instances pmed1 pmed2 --output results/benders
```

Omit `--instances` to run all 40. The master has one opening variable per
candidate and one service cost per customer. For any radius $r$, the service
cost is at least $r-\sum_j\max(0,r-d_{ij})y_j$. The first radius containing
one unit of opening mass maximizes this bound. The algorithm adds violated
cuts to the continuous master, then uses lazy cuts at integer incumbents.
It checks the final site count, recomputes the cost and verifies it against
the published optimum. Timings include cut generation and both solve phases,
so they are not directly comparable to the solver-only times in `pmedian-benchmark`.

### Enhanced two-phase Benders

Use `benders(d, p, enhanced=True)` or add `--enhanced` to the CLI.
Use `mode="lp"` in Python to stop after the continuous phase.

```bash
uv run --locked --extra gurobi pmedian-benders --enhanced --instances pmed6 --output results/enhanced
```

This adapts [Durán-Mateluna, Ales and Elloumi (2023)](https://www.sciencedirect.com/science/article/pii/S0377221722008864),
following [Section 3.4 and Algorithm 3 of the preprint](https://arxiv.org/pdf/2111.13405).

1. Seed a cut for each customer from a greedy feasible opening set. Scan
   sorted facilities in doubling prefixes until each customer sees one unit
   of opening mass. Whenever the evaluated relaxation improves, round the
   largest p openings and keep the cheapest feasible assignment.
2. For each customer, remove cuts beyond its largest tight radius. Fix a
   variable at its LP bound when moving to the opposite bound would raise
   the reduced-cost lower bound above the incumbent. Pass the best rounded
   solution to Gurobi and separate lazy cuts at integer candidates.

This version uses greedy insertion instead of POPSTAR and Gurobi instead
of CPLEX. It retains dense distances and sorted indices, so storage scales
with customers times candidate sites. The OR-Library experiments cover up
to 900 sites and do not establish performance at the paper's largest scale.

## Sparse distance shells

`pmedian.formulations.strengthened.p_median_reformulation` has the same signature as the cumulative
radius model. For each successive radius it requires the new deficit plus
openings **at that exact distance** to cover the previous deficit (initially
one). Adding these inequalities recovers the cumulative constraints. Conversely,
for fixed openings the smallest deficits are the positive parts of one minus
cumulative opening mass, which satisfy all shell inequalities. Thus this
strengthens the extended constraints without improving the optimal LP bound.
Each opening appears at most once per customer in these rows.

## Adaptive radius generation

Install the Gurobi extra and use a license that supports the instance size.
The algorithm generates **prefixes of sparse shell constraints**. It does
not reproduce the custom search tree or reliability branching of ZEBRA.

```python
from pmedian import load_instance
from pmedian.algorithms.adaptive_radius import solve

instance = load_instance("pmed2")
for mode in ("lp", "integer"):
    result = solve(instance, mode=mode, initial_radii=3)
    print(mode, result.objective, result.generated_radii, result.full_radii)
    print(result.generation_rounds, result.facilities)
```

Each customer starts with at most three increments. At a restricted optimum,
let k be the number included. If the sites at distance at most D[k] carry
less than one unit of opening mass, extend the prefix through the first
distance that reaches one. Each addition creates a deficit variable and
a constraint linking it to the previous deficit and openings at that shell.

Omitting nonnegative costs and their constraints gives a lower bound.
Once every customer reaches one unit at or before D[k], setting all omitted
deficits to zero is feasible and preserves cost. This certifies equality
with the full optimum within solver tolerances. The implementation checks
that cost independently before returning. A timeout raises an exception.

Integer mode solves the LP first, switches openings to binary, then repeats
the coverage test after each restricted MIP solve. Its time and round count
include the LP phase. A round means one optimization, including the final
one. No benchmark reference is used to warm-start or terminate a solve.

## Dynamic reliability branching

Use the ZEBRA-style search for **integer** decisions. Gurobi solves continuous
relaxations. Python controls the tree, so the method can choose the branching
variable itself. For LP-only work use the adaptive solver above.

```python
from pmedian import load_instance
from pmedian.algorithms.zebra import solve

result = solve(load_instance("pmed6"), initial_radii=3)
print(result["objective"], result["facilities"], result["probes"])
```

The search builds on the radius approach of [García, Labbé and Marín
(2011)](https://doi.org/10.1287/ijoc.1100.0418) and the branching rule in
[the authors' ZEBRA research materials](https://sites.google.com/site/sergiogarciaquiles/the-p-median-facility-location-problem).
It uses the following conventions.

1. Reoptimize at each node until the first omitted threshold is covered
   for every customer. Keep added shell rows globally. Round the largest
   p openings and reprice them to get a feasible incumbent.
2. For each fractional site maintain separate mean bound gains per unit of
   movement toward zero and one. Use the average over observed sites for a
   missing direction, starting at one. Require at least
   $\max(1,\lfloor(\log_{10} n)^2\rfloor)$ observations in **each** direction.
3. Rank by the product of predicted gains floored at 0.001. If any product
   falls below 1 plus tolerance, use 99% of the smaller gain and 1% of the
   larger. Compare reliable candidates against two-direction LP probes of
   unreliable candidates. Each probe restores the parent basis and uses at
   most 75 simplex iterations on the restricted model.
4. Start lookahead at half the reliability threshold rounded up. An improvement
   at the last opportunity expands it, while a run of non-improvements shrinks
   it. This implementation caps lookahead at twice its initial value.
5. Visit the child nearest to the fractional decision first, depth first.
   Update pseudocosts again from solved children. Probe estimates never prune
   a node. Only certified node bounds can do so, rounded up within tolerance
   when every distance is integral.

This implementation uses Gurobi, sparse shell prefixes and a simple rounding
incumbent. It does not reproduce the original CPLEX driver or POPSTAR heuristic.
The comparison measures the two complete integer solvers. It cannot isolate
the effect of the branching rule alone.

### How closely does this follow ZEBRA?

The [authors' implementation notes](https://sites.google.com/site/sergiogarciaquiles/the-p-median-facility-location-problem)
describe C++ with CPLEX 11.0 and POPSTAR for an initial solution on some
instances. Here the tree runs in Python and Gurobi solves the node LPs.
The adaptive solver and our ZEBRA-style solver share the same radius generator.

The reference C++ headers we inspected initialize a maximum lookahead in
`root_node.h`, but the increment in `ReliabilityChooseBranchingy` in
`model_functions.h` does not enforce it. Our implementation enforces that
maximum. Even with identical LP bounds, this can change which facilities get
probed. Matching the optimum checks solution quality. It does not establish
that the two implementations visited the same nodes or chose the same branches.
