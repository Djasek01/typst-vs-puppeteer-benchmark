"""Typst CLI worker: a new `typst compile` process per document.

The simplest (and slowest) way to use Typst, so it works as a baseline.
Prints timing JSON to stdout.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(n: int) -> None:
    typst = shutil.which("typst")
    if not typst:
        sys.exit("Typst CLI not found in PATH (see https://github.com/typst/typst#installation).")
    out_dir = HERE / "out" / "typst-cli"
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    for i in range(1, n + 1):
        name = f"invoice_{i:04d}"
        cmd = [
            typst, "compile",
            "--root", str(HERE),
            "--input", f"data=data/{name}.json",
            str(HERE / "invoice.typ"),
            str(out_dir / f"{name}.pdf"),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            sys.exit(f"Typst error for {name}:\n{res.stderr}")
    t1 = time.perf_counter()
    print(json.dumps({"startup_ms": 0.0, "render_ms": (t1 - t0) * 1000}))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
