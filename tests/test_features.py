"""Verify analytical model counts."""


from pmedian.analysis.features import features


class TestFeature:
    """Verify analytical model counts."""

    def test_tied_radii(self):
        """Count one auxiliary variable per distinct positive level."""
        f = features([[0, 1, 1], [1, 0, 2], [1, 2, 0]], 1)
        assert f["radius_variables"] == 5
        assert f["classical_nonzeros"] == 30
        assert f["radius_nonzeros"] == 15
        assert features([[0]], 1)["shell_nonzeros"] == 1
