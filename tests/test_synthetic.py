"""Check geometry generation and medoid estimation."""

import pytest
from importlib.util import find_spec
from itertools import combinations

import numpy as np

from pmedian.datasets.synthetic import from_points, generate_points


class TestPoint:
    """Check geometry generation and medoid estimation."""

    def test_families(self):
        """Check point generator reproducibility and invalid facility budgets."""
        for family in ("ring", "uniform", "grid", "clustered"):
            x = generate_points(8, family=family, seed=5)
            np.testing.assert_equal(x, generate_points(8, family=family, seed=5))
            assert x.shape == (8, 2)
        with pytest.raises(ValueError):
            from_points(x, 9)

    @pytest.mark.skipif(not find_spec("sklearn"), reason="install the ml extra")
    def test_medoids(self):
        """Compare estimator predictions with exhaustive medoid selection."""
        from pmedian.cluster import PMedianClustering
        from sklearn.base import clone
        x = generate_points(8)
        for metric in ("manhattan", "euclidean"):
            d = from_points(x, 2, metric=metric)[3]
            best = min(d[:, s].min(axis=1).sum() for s in combinations(range(8), 2))
            for kind in ("classical", "radius"):
                model = clone(PMedianClustering(2, metric=metric, formulation=kind))
                labels = model.fit_predict(x)
                assert model.objective_ == pytest.approx(best, abs=1e-7)
                assert d[np.arange(8), model.medoid_indices_[labels]].sum() == pytest.approx(best, abs=1e-7)
                np.testing.assert_equal(labels, model.predict(x))
