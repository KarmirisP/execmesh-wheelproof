# ExecMesh × WheelProof

**Admissible Residue Torus Engine for Accelerated Cryptographic Parameter Generation**

[![Patent Pending](https://img.shields.io/badge/Patent-US%2063%2F923%2C732-blue)](https://www.uspto.gov)
[![License](https://img.shields.io/badge/License-Proprietary-red)](#license)

---

## What Is This?

A cryptographic parameter generation system that uses a deterministic geometric sieve — the **Admissible Residue Torus** — to accelerate the discovery of prime constellations and pairing-friendly elliptic curve parameters (BN, BLS curves) used in zero-knowledge proofs.

### Measured Performance

| Target | Scale | Median Speedup | Opponent | Runs |
|--------|-------|----------------|----------|------|
| BN curve (p(x), n(x) both prime) | 10-digit x | **2.0×** | Rust `rug` crate | 20 |
| Prime triplets (p, p+2, p+6) | 100-digit | **7.31×** | C++/GMP naive | 30 |
| Prime triplets (p, p+2, p+6) | 310-digit | **1.47×** | C++/GMP naive | 16 |

100-digit result: mean log-speedup 2.220, bootstrap 95% CI [1.715, 2.773], paired sign-permutation p = 5×10⁻⁵.

### How It Works

For Barreto-Naehrig curves, you need `x` where both polynomials evaluate to primes:
- `p(x) = 36x⁴ + 36x³ + 24x² + 6x + 1`  (field characteristic)
- `n(x) = 36x⁴ + 36x³ + 18x² + 6x + 1`  (curve order)

Instead of testing every `x`, the wheel computes which residue classes mod `M = 2·3·5·7·11·13 = 30030` can **never** produce prime polynomial evaluations, and skips them deterministically.

For BN curves: ~49% of candidates filtered → 2× speedup.
For prime triplets {0,2,6}: ~98% filtered → 7-20× speedup.

---

## Repository Structure

```
execmesh-wheelproof/
├── README.md
├── LICENSE
├── demo/
│   ├── api_server.py           # Flask API (public interface)
│   ├── requirements.txt
│   └── reference_wheel.py      # Reference implementation (educational)
├── benchmark/
│   ├── benchmark_cli.py        # Paired benchmark framework
│   ├── results/
│   │   ├── bn_10d_summary.json
│   │   ├── triplet_100d_summary.json
│   │   └── triplet_100d_paired.csv
│   └── figures/
│       └── log_speedup_hist.png
├── paper/
│   ├── main.tex                # arXiv preprint
│   └── references.bib
├── frontend/
│   ├── src/App.jsx             # React demo dashboard
│   ├── package.json
│   └── index.html
├── docs/
│   ├── ARCHITECTURE.md
│   ├── API.md
│   └── BENCHMARKS.md
└── scripts/
    ├── record_demo.py          # Playwright video recorder
    └── record_video.sh
```

### What's Public (this repo)

- **Benchmark framework** — run paired trials, compute bootstrap CIs, generate reports
- **Reference wheel implementation** — simplified pure-Python version demonstrating the concept
- **Demo API + Frontend** — Flask REST API + React dashboard showing live comparisons
- **Paper** — LaTeX source for the arXiv preprint
- **Benchmark results** — raw CSVs and statistical summaries from our runs

### What's Proprietary (not in this repo)

- **Optimized C++/GMP wheel engine** (`poly_engine`, `prime_engine`) — the production sieve with multi-threaded search, optimized gap tables, and architecture-specific tuning
- **Rust benchmark opponent** — included in sealed benchmark workspaces only
- **ExecMesh smart contracts** — deployed on Ethereum Sepolia, contract address public but source proprietary

The reference implementation demonstrates the mathematical concept. The production engine (available under commercial license) provides the benchmarked performance.

---

## Quick Start

### Run the Demo (Python-only, no compilation needed)

```bash
# Backend
cd demo
pip install -r requirements.txt
python api_server.py

# Frontend (separate terminal)
cd frontend
npm install && npm run dev
```

Open http://localhost:3000 — the demo runs the reference wheel against a naive search in pure Python.

### Run Benchmarks

```bash
cd benchmark
python benchmark_cli.py --mode both --digits 8 --runs 20
```

### Reproduce Paper Results

The benchmark results in `benchmark/results/` were generated on 12-core hardware (AMD Ryzen) using the proprietary C++ engine. The reference Python implementation shows the same algorithmic speedup pattern at smaller scale.

---

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/bn-generate` | POST | Generate BN curve parameters (wheel vs naive) |
| `/api/bn-benchmark` | POST | Multi-run statistical benchmark |
| `/api/triplet-generate` | POST | Prime triplet search comparison |
| `/api/wheel-info` | GET | Wheel topology (spokes, gaps, kept fraction) |
| `/api/engine-status` | GET | Available engine detection |
| `/api/verify/<hash>` | GET | ExecMesh proof record lookup |

See [docs/API.md](docs/API.md) for full documentation.

---

## Citation

If you use this work in academic research:

```bibtex
@article{karmiris2026admissible,
  author  = {Karmiris, Panagiotis},
  title   = {Admissible Residue Conditioning, Measure Invariance, and Accelerated Sampling of Prime $k$-Tuples},
  journal = {arXiv preprint},
  year    = {2026}
}
```

---

## License

**Proprietary.** Patent Pending: US 63/923,732.

The reference implementation and benchmark framework are provided for evaluation and academic purposes. Commercial use of the admissible residue torus engine requires a license.

For licensing inquiries: unbinder@msn.com

© 2026 Panagiotis Karmiris. All rights reserved.
