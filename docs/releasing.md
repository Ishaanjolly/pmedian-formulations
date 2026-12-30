# Publishing pmedian-formulations

The distribution name is `pmedian-formulations`. The import name stays
`pmedian`. A GitHub release does not automatically publish a Python package.

## First release

1. Sign in to [PyPI publishing settings](https://pypi.org/manage/account/publishing/).
   Add a pending GitHub publisher for project `pmedian-formulations`, owner
   `Ishaanjolly`, repository `pmedian-formulations`, workflow `publish.yml`
   and environment `pypi`. No API token is needed.
2. Review the public contents of the source distribution and wheel, including
   the dataset notice. Check that the version in pyproject.toml matches
   CITATION.cff and that CI passed on the intended main commit.
3. After making the repository public, open Actions → Publish to PyPI →
   Run workflow on main. This manual action publishes a permanent version.
   The workflow tests the built wheel before requesting publishing credentials.
4. Verify the release from outside the checkout in a clean environment.

```bash
uv run --isolated --no-project --with 'pmedian-formulations[ml]==0.1.0' python -c 'from pmedian.cluster import PMedianClustering; print(PMedianClustering())'
```

Use the same commit for the GitHub release. Replace any earlier draft wheel
with the exact published wheel from the workflow's distributions artifact.
For subsequent releases, bump the version and run `uv lock` before publishing.
