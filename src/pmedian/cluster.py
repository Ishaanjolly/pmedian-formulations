"""Exact discrete medoids for small datasets. Install with the ml extra."""

import numpy as np
from sklearn.base import BaseEstimator, ClusterMixin
from sklearn.utils.validation import check_is_fitted, validate_data

from .datasets.synthetic import from_points
from .solvers.highs import p_median, p_median_reformulation


class PMedianClustering(ClusterMixin, BaseEstimator):
    """Choose k input rows minimizing total distance with HiGHS."""

    def __init__(self, n_clusters=2, *, metric="manhattan", formulation="radius"):
        self.n_clusters = n_clusters
        self.metric = metric
        self.formulation = formulation

    def fit(self, X, y=None):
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
        check_is_fitted(self, "cluster_centers_")
        x = validate_data(self, X, dtype=float, reset=False)
        order = 1 if self.metric == "manhattan" else 2
        return np.argmin(np.column_stack([
            np.linalg.norm(x - center, ord=order, axis=1) for center in self.cluster_centers_
        ]), axis=1)
