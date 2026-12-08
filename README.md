# Typst vs Puppeteer: PDF generation benchmark

The same A4 invoice (12–20 line items) rendered three ways, measured for speed and memory at 1, 10 and 100 documents.

| Renderer | How it runs |
|---|---|
| `typst-cli` | a new `typst compile` process per document |
| `typst-py` | Typst in-process via the [`typst`](https://pypi.org/project/typst/) Python package, one compiler reused for the batch (how a server would run it) |
| `puppeteer` | one headless Chrome reused for the batch, a new page per document (the usual server setup) |

## Results (100 invoices)

| | Typst (in-process) | Puppeteer | Difference |
|---|---:|---:|---:|
| Total time | **1.55 s** | 14.2 s | **~9× faster** |
| Per document | **15.5 ms** | 142 ms | ~9× |
| Startup | **~60 ms** | ~475 ms | ~8× |
| Peak memory (USS) | **39 MB** | 297 MB | **~7.5× less** |

Full table for 1, 10 and 100 documents, plus environment details: [`results.md`](results.md).
Measured on Windows 10, AMD Ryzen (Zen 2, 16 threads), 16 GB RAM.

## Methodology

- Every renderer gets identical pre-computed JSON data, so the comparison covers layout and PDF output only, not arithmetic.
- Each run is a separate process. Wall time covers the whole run, including the runtime (Python or Node) starting up.
- Memory is the peak of the whole process tree (e.g. node + every Chrome process), sampled every 10 ms. **USS** (memory owned only by those processes) is the headline number. RSS is reported too, but for multi-process Chrome it double-counts shared memory.
- One warm-up run per renderer is discarded. Each data point is the median of 3 runs.
- Rendering is sequential.

## Caveats

- Puppeteer could be tuned further (reusing pages, rendering in parallel). Typst can run in parallel too. PRs with fair optimisations for either side are welcome.
- `typst-cli` is slow per document because every new process reloads fonts. For servers, run Typst in-process.
- Typst CLI (0.14.2) and the Python package (0.15.2) were different versions in this run.
- Your numbers will differ. Run it on your own hardware.

## Run it yourself

Requirements: Python 3.10+, Node.js 18+ and the [Typst CLI](https://github.com/typst/typst#installation).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate    macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
npm install          # installs Puppeteer and its Chrome
python run_bench.py  # writes results.md and results.json
```

Quick run: `python run_bench.py --counts 1 10 --repeats 1`

Generated PDFs land in `out/`. Compare `out/typst-py/invoice_0001.pdf` and `out/puppeteer/invoice_0001.pdf` to check that they match.

## Files

- `invoice.typ`: Typst invoice template
- `worker_puppeteer.mjs`: the same invoice as HTML/CSS, rendered by Puppeteer
- `worker_typst_cli.py`, `worker_typst_py.py`: Typst workers
- `gen_data.py`: deterministic test data
- `run_bench.py`: runs everything and measures time and memory

## License

MIT
