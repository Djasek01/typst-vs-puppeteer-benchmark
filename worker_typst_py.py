"""Typst in-process worker (the `typst` Python package).

One Compiler for the whole batch (fonts load once), the way an API server
would run it. Prints timing JSON to stdout.
"""
import json
import sys
import time
from pathlib import Path

import typst

HERE = Path(__file__).resolve().parent


def main(n: int) -> None:
    out_dir = HERE / "out" / "typst-py"
    out_dir.mkdir(parents=True, exist_ok=True)

    t0 = time.perf_counter()
    compiler = typst.Compiler(str(HERE / "invoice.typ"), root=str(HERE))
    t1 = time.perf_counter()
    for i in range(1, n + 1):
        name = f"invoice_{i:04d}"
        compiler.compile(
            output=str(out_dir / f"{name}.pdf"),
            sys_inputs={"data": f"data/{name}.json"},
        )
    t2 = time.perf_counter()
    print(json.dumps({"startup_ms": (t1 - t0) * 1000, "render_ms": (t2 - t1) * 1000}))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
