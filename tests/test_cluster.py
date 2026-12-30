"""Exercise weighted medoid optimization and scikit-learn interoperability."""

from itertools import combinations

import numpy as np
import pytest

pytest.importorskip("sklearn")
from sklearn.base import clone
from sklearn.exceptions import NotFittedError
from sklearn.metrics import pairwise_distances
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.utils.estimator_checks import check_estimator

from pmedian.cluster import PMedianClustering


@pytest.mark.parametrize("kind", ["radius", "classical"])
def test_weighted(kind):
    """Compare weighted objectives against enumeration and row replication.

    Parameters
    ----------
    kind : str
        HiGHS formulation under test.
    """
    x = np.array([[0.], [2.], [5.], [9.], [13.]])
    w = np.array([0, 1, 6, 1, 4])
    d = pairwise_distances(x)
    best = min(w @ d[:, s].min(axis=1) for s in combinations(range(1, 5), 2))
    model = PMedianClustering(2, formulation=kind)
    labels = model.fit_predict(x, sample_weight=w)
    assert model.objective_ == pytest.approx(best)
    assert model.score(x, sample_weight=w) == pytest.approx(-best)
    assert clone(model).fit(x.repeat(w, axis=0)).objective_ == pytest.approx(best)
    np.testing.assert_array_equal(model.medoid_indices_, [2, 4])
    np.testing.assert_allclose(model.transform(x), d[:, [2, 4]])
    np.testing.assert_array_equal(labels, model.transform(x).argmin(axis=1))
    assert model.score([[4], [13]]) == pytest.approx(-1)


@pytest.mark.parametrize("kind", ["radius", "classical"])
def test_asymmetric_costs(kind):
    """Check directed costs and rectangular queries with a zero-weight row.

    Parameters
    ----------
    kind : str
        HiGHS formulation under test.
    """
    d = np.array([[0, 3, 1], [4, 0, 9], [1, 8, 0]])
    model = PMedianClustering(1, metric="precomputed", formulation=kind)
    distances = model.fit_transform(d, sample_weight=[1.5, 0, 2])
    assert model.cluster_centers_ is None
    assert model.objective_ == pytest.approx(1.5)
    np.testing.assert_array_equal(distances, d[:, [2]])
    assert model.score([[3, 4, 7]]) == -7
    with pytest.raises(ValueError):
        model.predict([[3, 4]])
    with pytest.raises(ValueError):
        model.transform([[1, 2, -3]])


def test_pairwise_cross_validation():
    """Check scikit-learn slices both axes for held-out distance matrices."""
    x = np.arange(9).reshape(-1, 1)
    d = pairwise_distances(x)
    a = cross_val_score(PMedianClustering(1), x, cv=3, error_score="raise")
    b = cross_val_score(PMedianClustering(1, metric="precomputed"), d, cv=3,
                        error_score="raise")
    np.testing.assert_allclose(a, b)


def test_validation_and_pipeline():
    """Reject invalid weights and training matrices and support pipeline output."""
    x = [[0], [3], [5]]
    model = PMedianClustering(2)
    for weights in ([1, 2], [0, 0, 1], [1, -1, 2], [1, np.nan, 2], [[1], [1], [1]]):
        with pytest.raises(ValueError):
            model.fit(x, sample_weight=weights)
    for matrix in ([[1, 2], [2, 0]], [[0, -1], [1, 0]], [[0], [0]]):
        with pytest.raises(ValueError):
            PMedianClustering(metric="precomputed").fit(matrix)
    with pytest.raises(NotFittedError):
        PMedianClustering().score(x)
    pipe = make_pipeline(StandardScaler(), PMedianClustering())
    assert pipe.fit_transform(x).shape == (3, 2)
    assert pipe.score(x) == pytest.approx(-pipe[-1].objective_)


def test_stable_columns_and_weights():
    """Preserve transform columns after shuffling and repeating observations."""
    x = np.array([[10.], [0.], [2.], [4.]])
    model = PMedianClustering(2).fit(x, sample_weight=[3, 2, 1, 0])
    repeated = PMedianClustering(2).fit([[0], [0], [2], [10], [10], [10]])
    np.testing.assert_allclose(model.transform(x), repeated.transform(x))
    np.testing.assert_array_equal(model.predict(x), repeated.predict(x))
    with pytest.raises(ValueError, match="zero"):
        model.fit(x, sample_weight=np.zeros(4))
    with pytest.raises(ValueError, match="sample_weight"):
        repeated.score(x, sample_weight=[1, 2])


@pytest.mark.parametrize("kind", ["classical", "radius"])
def test_sklearn_compatibility(kind):
    """Run the official scikit-learn estimator contract for each formulation.

    Parameters
    ----------
    kind : str
        HiGHS formulation under test.
    """
    check_estimator(PMedianClustering(formulation=kind))
