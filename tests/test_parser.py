"""Check OR-Library parsing and graph distances."""

from unittest.mock import mock_open, patch

import numpy as np

from pmedian.datasets.orlib import floyd_marshall, generate_params


class TestDistance:
    """Check OR-Library parsing and graph distances."""

    def parse(self, graph):
        """Parse an in-memory graph through the public loader.

        Parameters
        ----------
        graph : str
            OR-Library graph text supplied instead of a data file.

        Returns
        -------
        tuple
            Vertex count, edge count, facility budget, distance matrix, sorted
            distance levels, level counts and the last level list.
        """
        with patch("builtins.open", mock_open(read_data=graph)):
            return generate_params("example")

    def test_last_edge_and_sink_diagonal(self):
        """Include the final edge and initialize all self-distances."""
        graph = "3 3 1\n1 2 2\n1 3 9\n2 3 3\n"
        _, _, _, d, levels, counts, _ = self.parse(graph)
        np.testing.assert_array_equal(d, [[0, 2, 5], [2, 0, 3], [5, 3, 0]])
        assert levels[2] == [0, 3, 5]
        assert counts == [3, 3, 3]

    def test_last_duplicate_wins_in_both_directions(self):
        """Apply the last duplicate edge weight symmetrically."""
        _, _, _, d, *_ = self.parse("2 2 1\n1 2 3\n2 1 7\n")
        np.testing.assert_array_equal(d, [[0, 7], [7, 0]])

    def test_directed_paths_and_unreachable_vertices(self):
        """Preserve unreachable distances during in-place shortest-path updates."""
        inf = np.inf
        graph = np.array([[0, 2, inf, 9], [inf, 0, 1, inf],
                          [inf, inf, 0, 3], [inf, inf, inf, 0]])
        assert floyd_marshall(graph) is graph
        np.testing.assert_array_equal(graph, [
            [0, 2, 3, 6], [inf, 0, 1, 4],
            [inf, inf, 0, 3], [inf, inf, inf, 0],
        ])
