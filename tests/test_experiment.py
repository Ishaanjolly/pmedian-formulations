"""Test benchmark reporting and checkpoint integrity."""

import pytest
from pathlib import Path

from pmedian.analysis.benchmark import INSTANCES, compare


class TestBenchmark:
    """Test benchmark reporting and checkpoint integrity."""

    def test_all_bundled_instances_once(self):
        """Check that each bundled graph appears exactly once."""
        data = Path(__file__).parents[1] / "src" / "pmedian" / "datasets" / "data"
        assert sorted(INSTANCES) == sorted([p.stem for p in data.glob("pmed*.txt")])
        assert "pmed40" in INSTANCES

    def row(self, objective):
        """Create a comparison with a configurable second objective.

        Parameters
        ----------
        objective : float
            Radius objective reported by the test double.

        Returns
        -------
        dict
            Comparison record for the synthetic instance.
        """
        return compare("example", (100, 200, 5), lambda *args, mode: (0.1, 42, 17, set()),
                       lambda *args, mode: (0.2, objective, 23, set()))

    def test_columns(self):
        """Check the names and order-independent contents of benchmark fields."""
        assert self.row(42) == {
            "Instance": "example", "Mode": "lp", "n": 100, "p": 5,
            "Classical objective": 42, "Radius objective": 42,
            "Classical iterations": 17, "Radius iterations": 23,
            "Classical seconds": 0.1, "Radius seconds": 0.2, "Check": "OK",
            "Known optimum": None, "LP gap %": None,
        }

    def test_mismatch_survives_display_rounding(self):
        """Detect meaningful differences before rounding displayed values."""
        row = self.row(42.001)
        assert row["Check"] == "MISMATCH"
        assert row["Radius objective"] == 42.001
        assert self.row(42.0000001)["Check"] == "OK"

    def test_reference_checks(self):
        """Reject invalid bounds, opening sets and integer costs."""
        from pmedian.analysis.references import OPTIMA
        assert set(OPTIMA) == set(INSTANCES)

        def run(value, mode="lp", sites=None):
            """Check the same synthetic cost against both formulations.

            Parameters
            ----------
            value : float
                Cost reported by both test solvers.
            mode : {"lp", "integer"}
                Relax opening decisions or require exactly p binary openings.
            sites : collection of int
                Zero-based open site indices.

            Returns
            -------
            dict
                Validation results for the supplied objective and sites.
            """
            def solver(*args, mode):
                """Return a deterministic solver result.

                Parameters
                ----------
                *args : tuple
                    Positional model inputs ignored by the test double.
                mode : {"lp", "integer"}
                    Relax opening decisions or require exactly p binary openings.

                Returns
                -------
                tuple
                    Stub runtime, objective, iteration count and decisions.
                """
                return 0, value, 0, sites
            return compare("pmed1", (2, 1, 1, [[0, 5819], [5819, 0]]), solver, solver, mode)

        assert run(5819 * 0.9)["LP gap %"] == pytest.approx(10, abs=1e-7)
        assert run(5820)["Check"] == "invalid LP bound"
        assert run(5819, "integer", {0})["Check"] == "OK"
        assert "invalid sites" in run(5819, "integer", {2})["Check"]
        assert "wrong integer cost" in run(5818, "integer", {1})["Check"]

    def test_export_replaces_snapshot(self, tmp_path):
        """Check that both export formats replace the previous snapshot.

        Parameters
        ----------
        tmp_path : pathlib.Path
            Isolated output directory supplied by pytest.
        """
        import csv
        import json
        from pmedian.analysis.results import export
        prefix = tmp_path / "nested" / "run"
        rows = [self.row(42), self.row(43)]
        export(rows[:1], prefix)
        export(rows, prefix)
        assert json.loads(prefix.with_suffix(".json").read_text()) == rows
        with prefix.with_suffix(".csv").open() as stream:
            assert [r["Check"] for r in csv.DictReader(stream)] == ["OK", "MISMATCH"]

    def test_resume_requires_the_same_run(self, tmp_path):
        """Reject mismatched solvers, request order and failed checkpoints.

        Parameters
        ----------
        tmp_path : pathlib.Path
            Isolated output directory supplied by pytest.
        """
        from pmedian.analysis.results import export, load_checkpoint
        prefix = tmp_path / "run"
        row = dict(self.row(42), Solver="highs")
        requests = [("example", "lp"), ("example", "integer")]
        export([row], prefix)
        assert load_checkpoint(prefix, "highs", requests) == [row]
        for solver, sequence in [("gurobi", requests), ("highs", requests[::-1]), ("highs", [])]:
            with pytest.raises(ValueError):
                load_checkpoint(prefix, solver, sequence)
        export([dict(row, Check="MISMATCH")], prefix)
        with pytest.raises(ValueError):
            load_checkpoint(prefix, "highs", requests)
