# PDF benchmark

Median of 3 runs.

| Renderer | Documents | Total (ms) | ms per doc | Startup (ms) | Peak RAM, USS (MB) | Peak RAM, RSS (MB) |
|---|---:|---:|---:|---:|---:|---:|
| typst-cli | 1 | 313 | 312.8 | 0 | 15 | 37 |
| typst-cli | 10 | 1713 | 171.3 | 0 | 17 | 40 |
| typst-cli | 100 | 10337 | 103.4 | 0 | 17 | 41 |
| typst-py | 1 | 199 | 199.4 | 65 | 13 | 32 |
| typst-py | 10 | 307 | 30.7 | 62 | 31 | 51 |
| typst-py | 100 | 1550 | 15.5 | 59 | 39 | 59 |
| puppeteer | 1 | 1180 | 1180.3 | 467 | 133 | 437 |
| puppeteer | 10 | 2637 | 263.7 | 478 | 267 | 989 |
| puppeteer | 100 | 14212 | 142.1 | 479 | 297 | 1089 |

## Environment
- os: Windows 10
- cpu: AMD64 Family 23 Model 96 Stepping 1, AuthenticAMD (Zen 2, 16 threads)
- ram_gb: 15.4
- python: 3.13.3
- typst_cli: typst 0.14.2 (b33de9de)
- typst_py: 0.15.2
- node: v26.13.0
- puppeteer: 26.0.0
