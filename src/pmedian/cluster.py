"""Exact discrete medoids for small datasets. Install with the ml extra."""

import numpy as np
from sklearn.base import BaseEstimator, ClusterMixin, TransformerMixin
from sklearn.utils.validation import check_array, check_is_fitted, validate_data

from .datasets.synthetic import from_points
from .solvers.highs import p_median, p_median_reformulation


class PMedianClustering(ClusterMixin, TransformerMixin, BaseEstimator):
    """Select discrete medoids by minimizing total nearest-site distance.

    Parameters
    ----------
    n_clusters : int
        Number of input samples to select as medoids.
    metric : {"manhattan", "euclidean", "precomputed"}
        Distance used to compare samples.
    formulation : {"classical", "radius"}
        HiGHS model used during fitting.

    Attributes
    ----------
    medoid_indices_ : numpy.ndarray
        Training indices in lexicographic feature order, or increasing
        index order for precomputed distances.
    cluster_centers_ : numpy.ndarray
        Coordinates of selected samples, or None for precomputed distances.
    labels_ : numpy.ndarray
        Nearest-medoid label for each training sample.
    objective_ : float
        Weighted sum of the training distances to the nearest selected samples.
    n_features_in_ : int
        Number of features seen during fitting.
    """

    def __init__(self, n_clusters=2, *, metric="manhattan", formulation="radius"):
        """Configure the facility budget, metric and formulation.

        Parameters
        ----------
        n_clusters : int
            Number of input samples to select as medoids.
        metric : {"manhattan", "euclidean", "precomputed"}
            Distance used to compare samples.
        formulation : {"classical", "radius"}
            HiGHS model used during fitting.
        """
        self.n_clusters = n_clusters
        self.metric = metric
        self.formulation = formulation

    def __sklearn_tags__(self):
        """Mark precomputed inputs for pairwise slicing in model selection."""
        tags = super().__sklearn_tags__()
        tags.input_tags.pairwise = self.metric == "precomputed"
        return tags

    def fit(self, X, y=None, sample_weight=None):
        """Minimize weighted distance to the nearest selected observation.

        Parameters
        ----------
        X : array_like of shape (n_samples, n_features) or (n_samples, n_samples)
            Features or nonnegative customer-to-site costs with zero diagonal.
            Precomputed costs may be asymmetric.
        y : object, optional
            Ignored for compatibility with scikit-learn.
        sample_weight : array_like of shape (n_samples,), optional
            Nonnegative demand per row. Zero-weight rows receive labels but
            are excluded from both demand and candidate sites.

        Returns
        -------
        self : PMedianClustering
            Fitted estimator.
        """
        x = validate_data(self, X, dtype="numeric")
        x = np.asarray(x, dtype=float)
        weights = _weights(sample_weight, len(x))
        active = np.flatnonzero(weights)
        n = len(active)
        if not n:
            raise ValueError("sample_weight cannot be all zero")
        p = self.n_clusters
        if (isinstance(p, (bool, np.bool_)) or not isinstance(p, (int, np.integer))
                or not 1 <= p <= n):
            raise ValueError(f"Expected 1 <= n_clusters <= n_samples={n} after excluding zero weights")
        if self.formulation not in ("classical", "radius"):
            raise ValueError("formulation must be classical or radius")
        if self.metric == "precomputed":
            if x.shape[0] != x.shape[1] or np.any(x < 0) or np.any(x.diagonal() != 0):
                raise ValueError("Expected a square nonnegative distance matrix with zero diagonal")
            distances = x[np.ix_(active, active)]
        else:
            distances = from_points(x[active], p, metric=self.metric)[3]

        # Row scaling preserves distance order, including tied radius levels.
        costs = distances * weights[active, None]
        if not np.isfinite(costs).all():
            raise ValueError("Weighted distances must be finite")
        levels = [np.unique(row).tolist() for row in costs]
        solver = p_median if self.formulation == "classical" else p_median_reformulation
        _, objective, _, sites = solver(n, None, p, costs, levels, list(map(len, levels)),
                                       levels[-1], mode="integer")
        self.medoid_indices_ = active[sorted(sites)]
        if self.metric == "precomputed":
            self.cluster_centers_ = None
        else:
            # Keep labels stable when observations are shuffled or repeated.
            order = np.lexsort(x[self.medoid_indices_].T[::-1])
            self.medoid_indices_ = self.medoid_indices_[order]
            self.cluster_centers_ = x[self.medoid_indices_]
        self.objective_ = float(objective)
        self.labels_ = self.predict(X)
        return self

    def transform(self, X):
        """Compute unweighted distances to the selected medoids.

        Parameters
        ----------
        X : array_like of shape (n_queries, n_features) or (n_queries, n_samples)
            Query features or distances to all original training rows in order.

        Returns
        -------
        numpy.ndarray of shape (n_queries, n_clusters)
            One column per medoid in medoid_indices_ order.
        """
        check_is_fitted(self, "medoid_indices_")
        x = validate_data(self, X, dtype=float, reset=False)
        if self.metric == "precomputed":
            if np.any(x < 0):
                raise ValueError("Precomputed distances must be nonnegative")
            return x[:, self.medoid_indices_]
        order = 1 if self.metric == "manhattan" else 2
        return np.column_stack([
            np.linalg.norm(x - center, ord=order, axis=1) for center in self.cluster_centers_
        ])

    def predict(self, X):
        """Assign samples to their closest fitted medoid.

        Parameters
        ----------
        X : array_like of shape (n_queries, n_features) or (n_queries, n_samples)
            Query features or distances to all training samples.

        Returns
        -------
        numpy.ndarray of shape (n_queries,)
            Zero-based labels. Ties select the first medoid.
        """
        return self.transform(X).argmin(axis=1)

    def score(self, X, y=None, sample_weight=None):
        """Return negative total distance, following the KMeans score convention.

        Parameters
        ----------
        X : array_like of shape (n_queries, n_features) or (n_queries, n_samples)
            Query features or distances to all training samples.
        y : object, optional
            Ignored for compatibility with scikit-learn.
        sample_weight : array_like of shape (n_queries,), optional
            Nonnegative evaluation weights. Defaults to unit weights.

        Returns
        -------
        float
            Negative weighted sum of nearest-medoid distances. Higher is better.
        """
        nearest = self.transform(X).min(axis=1)
        return -float(_weights(sample_weight, len(nearest)) @ nearest)


def _weights(sample_weight, n):
    """Validate one demand per sample.

    Parameters
    ----------
    sample_weight : array_like or None
        Nonnegative finite weights or None for unit weights.
    n : int
        Number of samples.

    Returns
    -------
    numpy.ndarray of shape (n,)
        Validated weights.
    """
    if sample_weight is None:
        return np.ones(n)
    weights = check_array(sample_weight, ensure_2d=False, dtype=float)
    if weights.shape != (n,) or np.any(weights < 0):
        raise ValueError(f"sample_weight must be nonnegative with shape ({n},)")
    return weights
