"""Exercise both optimization modes and solver backends."""

import pytest
from itertools import combinations

from importlib.util import find_spec


class TestMode:
    """Exercise both optimization modes and solver backends."""

    @pytest.mark.skipif(not find_spec("gurobipy"), reason="Gurobi is optional")
    def test_gurobi(self):
        """Check both Gurobi formulations on a graph with an integrality gap."""
        from pmedian.formulations.classical import p_median
        from pmedian.formulations.radius import p_median_reformulation
        self.check_gap(p_median, p_median_reformulation)

    @pytest.mark.skipif(not find_spec("highspy"), reason="HiGHS is optional")
    def test_highs(self):
        """Check both HiGHS formulations on a graph with an integrality gap."""
        from pmedian.solvers.highs import p_median, p_median_reformulation
        self.check_gap(p_median, p_median_reformulation)

    def check_gap(self, p_median, p_median_reformulation):
        # Two four-cycles. Three fractional openings can cover every node
        # within distance one, while three whole openings cannot.
        """Check fractional bounds and integer decisions against enumeration.

        Parameters
        ----------
        p_median : callable
            First formulation to check.
        p_median_reformulation : callable
            Second formulation to check.
        """
        def distance(i, j):
            """Evaluate distance on two four-cycles with fixed inter-cycle cost.

            Parameters
            ----------
            i : int
                Source vertex.
            j : int
                Destination vertex.

            Returns
            -------
            int
                Shortest-path distance in the test graph.
            """
            if i // 4 != j // 4:
                return 5
            return min(abs(i - j), 4 - abs(i - j))

        d = [[distance(i, j) for j in range(8)] for i in range(8)]
        levels = [sorted(set(row)) for row in d]
        args = (8, 12, 3, d, levels, list(map(len, levels)), levels[-1])

        def cost(sites):
            """Price an opening set independently of the model.

            Parameters
            ----------
            sites : collection of int
                Zero-based open site indices.

            Returns
            -------
            float
                Total nearest-site distance.
            """
            return sum(min(row[j] for j in sites) for row in d)

        optimum = min(cost(s) for s in combinations(range(8), 3))
        for model in (p_median, p_median_reformulation):
            _, bound, _, weights = model(*args)
            _, objective, _, sites = model(*args, mode="integer")
            assert bound == pytest.approx(5, abs=1e-7)
            assert sum(weights.values()) == pytest.approx(3, abs=1e-7)
            assert any(0 < w < 1 for w in weights.values())
            assert bound < objective
            assert objective == pytest.approx(optimum, abs=1e-7)
            assert len(sites) == 3
            assert cost(sites) == optimum
            with pytest.raises(ValueError):
                model(*args, mode="unknown")

    @pytest.mark.skipif(not find_spec("gurobipy"), reason="Gurobi is optional")
    def test_sparse_shells(self):
        """Compare shell and cumulative constraints on repeated distances."""
        from pmedian.formulations.strengthened import p_median_reformulation as sparse
        from pmedian.formulations.radius import p_median_reformulation as cumulative

        self.check_gap(cumulative, sparse)
        for d in ([[0, 0], [0, 0]], [[0, 1, 1], [1, 0, 2], [1, 2, 0]]):
            levels = [sorted(set(row)) for row in d]
            for p in range(1, len(d) + 1):
                args = len(d), 0, p, d, levels, list(map(len, levels)), levels[-1]
                for mode in ("lp", "integer"):
                    assert sparse(*args, mode=mode)[1] == pytest.approx(cumulative(*args, mode=mode)[1], abs=1e-7)
