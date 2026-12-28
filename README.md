# P-Median with radius reformulation

Compare the classical assignment and radius formulations on the bundled graphs.
Run from the repository root with NumPy, PrettyTable and a licensed Gurobi
installation (gurobipy). Plotting also requires Matplotlib.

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
each mode. Plots go to `Image/lp` and `Image/integer`. Each solve uses one thread
and a two-hour limit. A non-optimal solver status stops the run.

Both Python model functions accept a keyword-only `mode="lp"` or
`mode="integer"` and return solver seconds, objective, simplex iterations and
opening decisions. **API change:** LP now returns a dictionary of all opening
weights instead of a thresholded set. Integer mode returns a set of open site
indices. Site indices start at zero.

Run the tests with `python -m unittest discover`. The mode test uses Gurobi.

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
