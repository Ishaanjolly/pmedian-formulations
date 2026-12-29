"""Check NumPy docstrings without importing optional solver backends."""

import ast
import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SOURCES = sorted(
    file.relative_to(ROOT)
    for folder in ("src", "examples", "benchmarks", "tests")
    for file in (ROOT / folder).rglob("*.py")
)


@pytest.mark.parametrize("source", SOURCES, ids=str)
def test_documented_signatures(source):
    """Check module coverage and parameter names against Python signatures.

    Parameters
    ----------
    source : pathlib.Path
        Python source path relative to the repository root.
    """
    tree = ast.parse((ROOT / source).read_text(encoding="utf-8"))
    assert ast.get_docstring(tree), source
    for node in ast.walk(tree):
        if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        doc = ast.get_docstring(node)
        assert doc, node.name
        if isinstance(node, ast.ClassDef):
            continue
        args = node.args
        signature = [*args.posonlyargs, *args.args, args.vararg, *args.kwonlyargs, args.kwarg]
        expected = [a.arg for a in signature if a and a.arg not in ("self", "cls")]
        section = doc.partition("\nParameters\n----------\n")[2].split("\n\n", 1)[0]
        documented = re.findall(r"^\*{0,2}(\w+) : ", section, re.MULTILINE)
        assert documented == expected, node.name
