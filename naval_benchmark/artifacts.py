"""Atomic, exclusive publication of versioned local JSON records."""
import json
import os
import tempfile
from pathlib import Path


def publish(path, record):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, suffix=".tmp") as handle:
        temporary = Path(handle.name)
    try:
        with temporary.open("w", encoding="utf-8", newline="\n") as out:
            json.dump(record, out, separators=(",", ":"), sort_keys=True, allow_nan=False)
            out.flush()
            os.fsync(out.fileno())
        os.link(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
