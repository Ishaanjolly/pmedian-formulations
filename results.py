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
