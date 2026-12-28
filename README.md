# P-Median with radius reformulation

Choose **p** sites to minimize the total distance from every customer to
their nearest open facility. Compare assignment variables with a model that
charges for each distance threshold a customer must cross.

## Quick start with HiGHS

Run from the repository root in a fresh Python 3.11 environment.
HiGHS is open source and requires no license key.

```bash
python -m pip install -r requirements.txt
python Experiment.py --solver highs --instances pmed2 --mode both --no-plots --output results/example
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
retains completed rows, but restarting does not resume it.
