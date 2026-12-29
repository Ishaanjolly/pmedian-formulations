"""Plots and the standalone interactive radius example."""

from pathlib import Path


def explorer_path():
    """Return the packaged offline HTML demo, or its source checkout path.

    Returns
    -------
    pathlib.Path
        Location of the self-contained HTML document.
    """
    html = Path(__file__).with_name("radius.html")
    if html.exists():
        return html
    return Path(__file__).resolve().parents[3] / "docs" / "radius.html"
