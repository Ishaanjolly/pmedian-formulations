import unittest
from pathlib import Path

from Experiment import INSTANCES, compare


class BenchmarkTests(unittest.TestCase):
    def test_all_bundled_instances_once(self):
        data = Path(__file__).parent / "Data"
        self.assertCountEqual(INSTANCES, [p.stem for p in data.glob("pmed*.txt")])
        self.assertIn("pmed40", INSTANCES)

    def row(self, objective):
        return compare("example", (100, 200, 5), lambda *args, mode: (0.1, 42, 17, set()),
                       lambda *args, mode: (0.2, objective, 23, set()))

    def test_columns(self):
        self.assertEqual(self.row(42), {
            "Instance": "example", "Mode": "lp", "n": 100, "p": 5,
            "Classical objective": 42, "Radius objective": 42,
            "Classical iterations": 17, "Radius iterations": 23,
            "Classical seconds": 0.1, "Radius seconds": 0.2, "Check": "OK",
        })

    def test_mismatch_survives_display_rounding(self):
        row = self.row(42.001)
        self.assertEqual(row["Check"], "MISMATCH")
        self.assertEqual(row["Radius objective"], 42.001)
        self.assertEqual(self.row(42.0000001)["Check"], "OK")
