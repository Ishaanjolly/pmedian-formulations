"""Write a complete snapshot after each benchmark row."""

import csv
import json
from pathlib import Path
from tempfile import NamedTemporaryFile


def export(rows, prefix):
    for suffix in (".csv", ".json"):
        path = Path(str(prefix) + suffix)
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile("w", dir=path.parent, delete=False, newline="",
                                encoding="utf-8") as stream:
            tmp = Path(stream.name)
            try:
                if suffix == ".csv":
                    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                    writer.writeheader()
                    writer.writerows(rows)
                else:
                    json.dump(rows, stream, allow_nan=False, indent=2)
                    stream.write("\n")
            except Exception:
                tmp.unlink(missing_ok=True)
                raise
        tmp.replace(path)


def load_checkpoint(prefix, solver, requests):
    """Continue only an ordered prefix of the requested comparisons."""
    path = Path(str(prefix) + ".json")
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list) or len(rows) > len(requests):
        raise ValueError("Checkpoint does not match the requested run")
    for row, (instance, mode) in zip(rows, requests):
        if (row["Solver"], row["Instance"], row["Mode"]) != (solver, instance, mode):
            raise ValueError("Use the original solver, instance order and mode when resuming")
        if row["Check"] != "OK":
            raise ValueError(f"Review failed validation for {instance} before resuming")
    return rows
