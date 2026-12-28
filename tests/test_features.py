import unittest

from pmedian.analysis.features import features


class FeatureTests(unittest.TestCase):
    def test_tied_radii(self):
        f = features([[0, 1, 1], [1, 0, 2], [1, 2, 0]], 1)
        self.assertEqual(f["radius_variables"], 5)
        self.assertEqual(f["classical_nonzeros"], 30)
        self.assertEqual(f["radius_nonzeros"], 15)
        self.assertEqual(features([[0]], 1)["shell_nonzeros"], 1)
