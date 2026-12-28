import unittest
from unittest.mock import mock_open, patch

import numpy as np

from Parser import generate_params


class DistanceTests(unittest.TestCase):
    def parse(self, graph):
        with patch("builtins.open", mock_open(read_data=graph)):
            return generate_params("example")

    def test_last_edge_and_sink_diagonal(self):
        graph = "3 3 1\n1 2 2\n1 3 9\n2 3 3\n"
        _, _, _, d, levels, counts, _ = self.parse(graph)
        np.testing.assert_array_equal(d, [[0, 2, 5], [2, 0, 3], [5, 3, 0]])
        self.assertEqual(levels[2], [0, 3, 5])
        self.assertEqual(counts, [3, 3, 3])

    def test_last_duplicate_wins_in_both_directions(self):
        _, _, _, d, *_ = self.parse("2 2 1\n1 2 3\n2 1 7\n")
        np.testing.assert_array_equal(d, [[0, 7], [7, 0]])
