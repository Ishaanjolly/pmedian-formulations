"""Exact discrete medoids for small datasets. Install with the ml extra."""

import numpy as np
from sklearn.base import BaseEstimator, ClusterMixin
from sklearn.utils.validation import check_is_fitted, validate_data

from .datasets.synthetic import from_points
from .solvers.highs import p_median, p_median_reformulation


class PMedianClustering(ClusterMixin, BaseEstimator):
    """Select discrete medoids by minimizing total nearest-site distance.

    Parameters
    ----------
    n_clusters : int
        Number of input samples to select as medoids.
    metric : {"manhattan", "euclidean"}
        Distance used to compare samples.
    formulation : {"classical", "radius"}
        HiGHS model used during fitting.

    Attributes
    ----------
    medoid_indices_ : numpy.ndarray
        Selected training row indices in increasing order.
    cluster_centers_ : numpy.ndarray
        Coordinates of the selected samples.
    labels_ : numpy.ndarray
        Nearest-medoid label for each training sample.
    objective_ : float
        Sum of the training distances to the nearest selected samples.
    n_features_in_ : int
        Number of features seen during fitting.
    """

    def __init__(self, n_clusters=2, *, metric="manhattan", formulation="radius"):
        """Configure the facility budget, metric and formulation.

        Parameters
        ----------
        n_clusters : int
            Number of input samples to select as medoids.
        metric : {"manhattan", "euclidean"}
            Distance used to compare samples.
        formulation : {"classical", "radius"}
            HiGHS model used during fitting.
        """
        self.n_clusters = n_clusters
        self.metric = metric
        self.formulation = formulation

    def fit(self, X, y=None):
        """Select input rows minimizing total distance to the nearest medoid.

        Parameters
        ----------
        X : array_like of shape (n_samples, n_features)
            Samples in the same feature space as the candidate medoids.
        y : object, optional
            Ignored for compatibility with the scikit-learn estimator API.

        Returns
        -------
        self : PMedianClustering
            Fitted estimator.
        """
        x = validate_data(self, X, dtype=float)
        params = from_points(x, self.n_clusters, metric=self.metric)
        if self.formulation not in ("classical", "radius"):
            raise ValueError("formulation must be classical or radius")
        solver = p_median if self.formulation == "classical" else p_median_reformulation
        _, self.objective_, _, sites = solver(*params, mode="integer")
        self.medoid_indices_ = np.array(sorted(sites))
        self.cluster_centers_ = x[self.medoid_indices_].copy()
        self.labels_ = self.predict(x)
        return self

    def predict(self, X):
        """Assign samples to their closest fitted medoid.

        Parameters
        ----------
        X : array_like of shape (n_samples, n_features)
            Samples in the same feature space as the candidate medoids.

        Returns
        -------
        numpy.ndarray of shape (n_samples,)
            Zero-based nearest-medoid labels. Ties select the first medoid.
        """
        check_is_fitted(self, "cluster_centers_")
        x = validate_data(self, X, dtype=float, reset=False)
        order = 1 if self.metric == "manhattan" else 2
        return np.argmin(np.column_stack([
            np.linalg.norm(x - center, ord=order, axis=1) for center in self.cluster_centers_
        ]), axis=1)
