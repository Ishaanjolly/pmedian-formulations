"""Select three representative observations with HiGHS and scikit-learn."""

import numpy as np
from sklearn.datasets import make_blobs
from sklearn.metrics import pairwise_distances

from pmedian.cluster import PMedianClustering


def main():
    """Fit an exact discrete clustering and independently reprice assignments."""
    points, _ = make_blobs(n_samples=30, centers=3, random_state=42)
    model = PMedianClustering(n_clusters=3, metric="euclidean").fit(points)
    distances = pairwise_distances(points, points[model.medoid_indices_])
    np.testing.assert_allclose(distances.min(axis=1).sum(), model.objective_, atol=1e-6)
    print("Representative rows", model.medoid_indices_)
    print("Cluster sizes", np.bincount(model.labels_))
    print("Total distance", round(model.objective_, 3))


if __name__ == "__main__":
    main()
