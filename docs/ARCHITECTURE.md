# Architecture

## System Overview

```
┌─────────────────────────────────────────────┐
│                Frontend (React)              │
│  Dashboard · Benchmark charts · Proof viewer │
└──────────────────┬──────────────────────────┘
                   │ REST API
┌──────────────────▼──────────────────────────┐
│              API Server (Flask)              │
│  /bn-generate · /bn-benchmark · /verify     │
└──────────────────┬──────────────────────────┘
                   │
    ┌──────────────┼──────────────┐
    ▼              ▼              ▼
┌────────┐  ┌───────────┐  ┌──────────┐
│ Wheel  │  │  Naive    │  │ ExecMesh │
│ Engine │  │  Engine   │  │ Verifier │
│(C++/GMP│  │(Rust/rug) │  │(SHA-256) │
│or Py)  │  │(or C++/Py)│  │          │
└────────┘  └───────────┘  └──────────┘
    │              │              │
    └──────────────┼──────────────┘
                   ▼
         Verification Record
         (JSON + proof hash)
```

## Engine Hierarchy

The system auto-detects available engines at startup:

| Priority | Wheel Engine | Opponent Engine | Notes |
|----------|-------------|-----------------|-------|
| 1 (best) | C++/GMP `poly_engine` | Rust `rug` crate | Production performance |
| 2 | C++/GMP `poly_engine` | C++/GMP `naive_poly_engine` | No Rust needed |
| 3 | Python `wheel_engine.py` | Python naive | No compilation needed |

## Admissible Residue Torus

For a k-tuple H = {h₁, ..., hₖ} and prime basis P = {p₁, ..., pₘ}:

1. Compute modulus M = ∏pᵢ
2. For each residue class a ∈ [1, M), check if (a + hⱼ) ≡ 0 (mod p) for any p ∈ P, any j
3. Discard classes that force composite — these are "dead spokes"
4. Surviving classes form the admissible torus
5. Precompute gap table for O(1) traversal

The kept fraction equals ∏(1 - νₕ(p)/p), which is the numerator of the Hardy-Littlewood singular series.

## ExecMesh Verification

Each search produces a SHA-256 commitment:
```
hash = SHA256(x_value | poly_values | method | wall_time)
```

This serves as a Tier 1 (permissionless) proof in the ExecMesh architecture.
Full ZK-SNARK proofs are available for tasks under 10K constraints.
