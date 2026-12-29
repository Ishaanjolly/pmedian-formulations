# Moving from the standalone scripts

Install once with `python -m pip install -e .`. The package can then be used
from any directory. The old top-level Python files are no longer shipped.

| Previous entry | Replacement |
| --- | --- |
| requirements.txt | pyproject.toml and optional extras |
| Experiment.py | `pmedian-benchmark` with the same flags |
| benders.py | `pmedian-benders` or `pmedian.algorithms.benders` |
| Parser.generate_params | `pmedian.load_instance` |
| Data.py and Data/ | 40 graphs bundled in `pmedian/datasets/data` |
| Base_P_median_model | `pmedian.formulations.classical` |
| Reformulation_model | `pmedian.formulations.radius` |
| Tigher_reformulation or strengthened | `pmedian.formulations.strengthened` |
| LR_tighter_reformulation | `pmedian.algorithms.lagrangian` |
| Experiments_LR.py | [Lagrangian example](../examples/lagrangian.py) |
| solve and highs_models | `pmedian.solvers.gurobi` and `pmedian.solvers.highs` |
| references and results | `pmedian.analysis.references` and `pmedian.analysis.results` |

The CLI keeps its original Gurobi default. Use `--solver highs` for the free
backend. The top-level Python functions `pmedian.classical` and
`pmedian.radius` use HiGHS.
