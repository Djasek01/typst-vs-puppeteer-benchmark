"""Benchmark: the same invoice rendered by Typst (CLI and in-process) and Puppeteer.

For each renderer and document count (1, 10, 100) it runs a worker as a
separate process and measures wall time (ms) and peak memory of the whole
process tree (e.g. node + every Chrome process). Results are printed and
saved to results.json and results.md.

Run:      python run_bench.py
Options:  python run_bench.py --counts 1 10 100 --repeats 3 --engines typst-cli typst-py puppeteer
"""
import argparse
import json
import platform
import shutil
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

import psutil

HERE = Path(__file__).resolve().parent

ENGINES = {
    "typst-cli": [sys.executable, str(HERE / "worker_typst_cli.py")],
    "typst-py": [sys.executable, str(HERE / "worker_typst_py.py")],
    "puppeteer": ["node", str(HERE / "worker_puppeteer.mjs")],
}


def tree_memory(proc: psutil.Process) -> tuple[int, int]:
    """(RSS, USS) summed over a process and all its descendants, in bytes.

    RSS includes shared memory, so for multi-process Chrome the RSS sum
    overstates real usage. USS is memory owned only by that process and is
    the fairer metric for comparison.
    """
    rss = uss = 0
    try:
        procs = [proc] + proc.children(recursive=True)
    except psutil.NoSuchProcess:
        return 0, 0
    for p in procs:
        try:
            info = p.memory_full_info()
            rss += info.rss
            uss += getattr(info, "uss", info.rss)
        except psutil.AccessDenied:
            try:
                r = p.memory_info().rss
                rss += r
                uss += r
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        except psutil.NoSuchProcess:
            pass
    return rss, uss


def run_once(engine: str, n: int, interval: float) -> dict:
    cmd = ENGINES[engine] + [str(n)]
    peak_rss = peak_uss = 0
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, cwd=HERE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    ps = psutil.Process(proc.pid)
    done = threading.Event()

    def sample() -> None:
        nonlocal peak_rss, peak_uss
        while not done.is_set():
            rss, uss = tree_memory(ps)
            peak_rss, peak_uss = max(peak_rss, rss), max(peak_uss, uss)
            time.sleep(interval)

    sampler = threading.Thread(target=sample, daemon=True)
    sampler.start()
    stdout, stderr = proc.communicate()
    wall_ms = (time.perf_counter() - t0) * 1000
    done.set()
    sampler.join()

    if proc.returncode != 0:
        raise RuntimeError(f"{engine} (n={n}) failed:\n{stderr.strip() or stdout.strip()}")
    inner = json.loads(stdout.strip().splitlines()[-1])
    return {
        "wall_ms": wall_ms,
        "startup_ms": inner["startup_ms"],
        "render_ms": inner["render_ms"],
        "peak_uss_mb": peak_uss / 1024 / 1024,
        "peak_rss_mb": peak_rss / 1024 / 1024,
    }


def version(cmd: list[str]) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=30).stdout.strip().splitlines()[0]
    except Exception:
        return "n/a"


def env_info() -> dict:
    pkg = HERE / "node_modules" / "puppeteer" / "package.json"
    try:
        import typst
        typst_py = getattr(typst, "__version__", "?")
    except ImportError:
        typst_py = "not installed"
    return {
        "os": f"{platform.system()} {platform.release()}",
        "cpu": platform.processor() or platform.machine(),
        "cpu_cores": psutil.cpu_count(logical=True),
        "ram_gb": round(psutil.virtual_memory().total / 1024**3, 1),
        "python": platform.python_version(),
        "typst_cli": version(["typst", "--version"]) if shutil.which("typst") else "not in PATH",
        "typst_py": typst_py,
        "node": version(["node", "--version"]) if shutil.which("node") else "not in PATH",
        "puppeteer": json.loads(pkg.read_text(encoding="utf-8"))["version"] if pkg.exists() else "not installed",
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--counts", type=int, nargs="+", default=[1, 10, 100])
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--engines", nargs="+", default=list(ENGINES), choices=list(ENGINES))
    ap.add_argument("--interval", type=float, default=0.01, help="memory sampling interval in seconds")
    args = ap.parse_args()

    subprocess.run([sys.executable, str(HERE / "gen_data.py"), str(max(args.counts))], check=True)
    env = env_info()
    print("\nEnvironment:", json.dumps(env, indent=2, ensure_ascii=False))

    results = []
    for engine in args.engines:
        print(f"\n== {engine}: warm-up (not counted)")
        run_once(engine, 1, args.interval)
        for n in args.counts:
            runs = []
            for r in range(args.repeats):
                res = run_once(engine, n, args.interval)
                runs.append(res)
                print(f"   n={n:<4} run {r + 1}: {res['wall_ms']:.0f} ms, "
                      f"USS {res['peak_uss_mb']:.0f} MB, RSS {res['peak_rss_mb']:.0f} MB")
            med = {k: statistics.median(x[k] for x in runs) for k in runs[0]}
            results.append({"engine": engine, "docs": n, **med, "ms_per_doc": med["wall_ms"] / n, "runs": runs})

    header = ("| Renderer | Documents | Total (ms) | ms per doc | Startup (ms) "
              "| Peak RAM, USS (MB) | Peak RAM, RSS (MB) |")
    sep = "|---|---:|---:|---:|---:|---:|---:|"
    rows = [
        f"| {r['engine']} | {r['docs']} | {r['wall_ms']:.0f} | {r['ms_per_doc']:.1f} | {r['startup_ms']:.0f} "
        f"| {r['peak_uss_mb']:.0f} | {r['peak_rss_mb']:.0f} |"
        for r in results
    ]
    table = "\n".join([header, sep, *rows])
    print("\nRESULTS (median of", args.repeats, "runs)\n")
    print(table)

    env_lines = "\n".join(f"- {k}: {v}" for k, v in env.items())
    (HERE / "results.md").write_text(
        f"# PDF benchmark\n\nMedian of {args.repeats} runs.\n\n{table}\n\n## Environment\n{env_lines}\n",
        encoding="utf-8",
    )
    (HERE / "results.json").write_text(json.dumps({"env": env, "results": results}, indent=2), encoding="utf-8")
    print("\nSaved: results.md and results.json")


if __name__ == "__main__":
    main()
