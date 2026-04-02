#!/usr/bin/env python3
"""
benchmark_cli.py — Standalone paired benchmark: Wheel vs Naive for BN curves + Triplets.

Generates publication-grade statistics, CSV output, and a text report.
Run independently of the web server.

Usage:
    python benchmark_cli.py --mode bn --digits 8 --runs 20
    python benchmark_cli.py --mode triplet --digits 12 --runs 20
    python benchmark_cli.py --mode both --digits 8 --runs 15
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os
import random
import statistics
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

from wheel_engine import (
    DEFAULT_BN_POLYS,
    PolynomialWheel,
    ConstellationWheel,
    search_bn_naive,
    search_bn_wheel,
    search_triplet_naive,
    search_triplet_wheel,
)


def bootstrap_ci(values, reps=5000, alpha=0.05, seed=12345):
    rng = random.Random(seed)
    n = len(values)
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    means = []
    for _ in range(reps):
        sample = [values[rng.randint(0, n - 1)] for _ in range(n)]
        means.append(statistics.mean(sample))
    means.sort()
    lo_idx = int(reps * alpha / 2)
    hi_idx = int(reps * (1 - alpha / 2))
    return statistics.mean(values), means[lo_idx], means[hi_idx]


def _bn_worker(args):
    seed, digits, basis_list, mr_rounds, max_cand = args
    rng = random.Random(seed)
    lo = 10 ** (digits - 1)
    hi = 10**digits - 1
    start_x = rng.randint(lo, hi)
    basis = tuple(basis_list)

    naive = search_bn_naive(start_x, DEFAULT_BN_POLYS, mr_rounds, max_cand)
    wheel = search_bn_wheel(start_x, DEFAULT_BN_POLYS, basis, mr_rounds, max_cand)

    return {
        "start_x": start_x,
        "naive_time": naive.wall_seconds,
        "wheel_time": wheel.wall_seconds,
        "naive_cands": naive.candidates_tested,
        "wheel_cands": wheel.candidates_tested,
        "naive_found": naive.found_x is not None,
        "wheel_found": wheel.found_x is not None,
        "naive_mr": naive.mr_rounds,
        "wheel_mr": wheel.mr_rounds,
    }


def _triplet_worker(args):
    seed, digits, basis_list, offsets_list, mr_rounds, max_cand = args
    rng = random.Random(seed)
    lo = 10 ** (digits - 1)
    hi = 10**digits - 1
    start = rng.randint(lo, hi)
    basis = tuple(basis_list)
    offsets = tuple(offsets_list)

    naive = search_triplet_naive(start, offsets, mr_rounds, max_cand)
    wheel = search_triplet_wheel(start, offsets, basis, mr_rounds, max_cand)

    return {
        "start": start,
        "naive_time": naive.wall_seconds,
        "wheel_time": wheel.wall_seconds,
        "naive_cands": naive.candidates_tested,
        "wheel_cands": wheel.candidates_tested,
        "naive_found": naive.found_x is not None,
        "wheel_found": wheel.found_x is not None,
    }


def run_bn_benchmark(digits, runs, basis, mr_rounds, max_cand, workers, outdir):
    print(f"\n{'='*60}")
    print(f" BN-CURVE BENCHMARK: {runs} runs at {digits}-digit scale")
    print(f" Basis: {basis}  MR rounds: {mr_rounds}")
    print(f"{'='*60}\n")

    # Wheel stats
    wheel = PolynomialWheel(basis, DEFAULT_BN_POLYS)
    print(f"  Wheel modulus:       {wheel.modulus}")
    print(f"  Admissible spokes:   {len(wheel.spokes)}")
    print(f"  Kept fraction:       {wheel.kept_fraction():.4f}")
    print(f"  Compression ratio:   {1/wheel.kept_fraction():.2f}x\n")

    base_seed = int(time.time() * 1000) % (2**31)
    tasks = [
        (base_seed + i, digits, list(basis), mr_rounds, max_cand)
        for i in range(runs)
    ]

    results = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(_bn_worker, t) for t in tasks]
        for i, f in enumerate(as_completed(futures), 1):
            try:
                r = f.result()
                results.append(r)
                if r["naive_found"] and r["wheel_found"] and r["wheel_time"] > 0:
                    sp = r["naive_time"] / r["wheel_time"]
                    cr = r["naive_cands"] / max(r["wheel_cands"], 1)
                    print(f"  [{i:>3}/{runs}] speedup={sp:>7.2f}x  cand_ratio={cr:>6.1f}x  "
                          f"naive={r['naive_time']*1000:>8.1f}ms  wheel={r['wheel_time']*1000:>8.1f}ms")
                else:
                    print(f"  [{i:>3}/{runs}] INCOMPLETE (naive_found={r['naive_found']} wheel_found={r['wheel_found']})")
            except Exception as e:
                print(f"  [{i:>3}/{runs}] ERROR: {e}")

    return _summarize(results, "bn", digits, basis, outdir)


def run_triplet_benchmark(digits, runs, basis, offsets, mr_rounds, max_cand, workers, outdir):
    print(f"\n{'='*60}")
    print(f" TRIPLET BENCHMARK: {runs} runs at {digits}-digit scale")
    print(f" Offsets: {offsets}  Basis: {basis}")
    print(f"{'='*60}\n")

    wheel = ConstellationWheel(basis, offsets)
    print(f"  Wheel modulus:       {wheel.modulus}")
    print(f"  Admissible spokes:   {len(wheel.spokes)}")
    print(f"  Kept fraction:       {wheel.kept_fraction():.4f}")
    print(f"  Compression ratio:   {1/wheel.kept_fraction():.2f}x\n")

    base_seed = int(time.time() * 1000) % (2**31)
    tasks = [
        (base_seed + i, digits, list(basis), list(offsets), mr_rounds, max_cand)
        for i in range(runs)
    ]

    results = []
    with ProcessPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(_triplet_worker, t) for t in tasks]
        for i, f in enumerate(as_completed(futures), 1):
            try:
                r = f.result()
                results.append(r)
                if r["naive_found"] and r["wheel_found"] and r["wheel_time"] > 0:
                    sp = r["naive_time"] / r["wheel_time"]
                    cr = r["naive_cands"] / max(r["wheel_cands"], 1)
                    print(f"  [{i:>3}/{runs}] speedup={sp:>7.1f}x  cand_ratio={cr:>6.1f}x  "
                          f"naive={r['naive_time']*1000:>8.1f}ms  wheel={r['wheel_time']*1000:>8.1f}ms")
                else:
                    print(f"  [{i:>3}/{runs}] INCOMPLETE")
            except Exception as e:
                print(f"  [{i:>3}/{runs}] ERROR: {e}")

    return _summarize(results, "triplet", digits, basis, outdir)


def _summarize(results, mode, digits, basis, outdir):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    valid = [
        r for r in results
        if r.get("naive_found") and r.get("wheel_found")
        and r["wheel_time"] > 0 and r["naive_time"] > 0
    ]

    speedups = [r["naive_time"] / r["wheel_time"] for r in valid]
    cand_ratios = [r["naive_cands"] / max(r["wheel_cands"], 1) for r in valid]

    # CSV
    csv_path = outdir / f"{mode}_{digits}d_paired.csv"
    if valid:
        with csv_path.open("w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(valid[0].keys()) + ["speedup", "cand_ratio"])
            w.writeheader()
            for r, sp, cr in zip(valid, speedups, cand_ratios):
                row = dict(r)
                row["speedup"] = round(sp, 4)
                row["cand_ratio"] = round(cr, 4)
                w.writerow(row)

    summary = {}
    if speedups:
        log_sp = [math.log(s) for s in speedups]
        mean_sp, ci_lo, ci_hi = bootstrap_ci(log_sp, reps=5000)
        summary = {
            "mode": mode,
            "digits": digits,
            "basis": list(basis),
            "total_runs": len(results),
            "valid_runs": len(valid),
            "median_speedup": round(statistics.median(speedups), 3),
            "mean_speedup": round(statistics.mean(speedups), 3),
            "geometric_mean_speedup": round(math.exp(statistics.mean(log_sp)), 3),
            "stdev_speedup": round(statistics.stdev(speedups), 3) if len(speedups) > 1 else 0,
            "min_speedup": round(min(speedups), 3),
            "max_speedup": round(max(speedups), 3),
            "ci95_log_speedup": [round(ci_lo, 4), round(ci_hi, 4)],
            "median_cand_ratio": round(statistics.median(cand_ratios), 2),
        }
    else:
        summary = {"mode": mode, "digits": digits, "valid_runs": 0, "error": "no valid runs"}

    # JSON summary
    json_path = outdir / f"{mode}_{digits}d_summary.json"
    json_path.write_text(json.dumps(summary, indent=2))

    # Text report
    txt_path = outdir / f"{mode}_{digits}d_report.txt"
    with txt_path.open("w") as f:
        f.write(f"ExecMesh × WheelProof — {mode.upper()} Benchmark Report\n")
        f.write(f"{'='*60}\n\n")
        f.write(f"Mode:            {mode}\n")
        f.write(f"Digit scale:     {digits}\n")
        f.write(f"Basis:           {list(basis)}\n")
        f.write(f"Total runs:      {len(results)}\n")
        f.write(f"Valid runs:      {len(valid)}\n\n")

        if speedups:
            f.write(f"SPEEDUP STATISTICS\n")
            f.write(f"  Median:          {summary['median_speedup']}x\n")
            f.write(f"  Mean:            {summary['mean_speedup']}x\n")
            f.write(f"  Geometric mean:  {summary['geometric_mean_speedup']}x\n")
            f.write(f"  Std dev:         {summary['stdev_speedup']}\n")
            f.write(f"  Range:           [{summary['min_speedup']}x, {summary['max_speedup']}x]\n")
            f.write(f"  95% CI (log):    {summary['ci95_log_speedup']}\n\n")
            f.write(f"CANDIDATE REDUCTION\n")
            f.write(f"  Median ratio:    {summary['median_cand_ratio']}x\n\n")

        f.write(f"Files:\n")
        f.write(f"  {csv_path.name}\n")
        f.write(f"  {json_path.name}\n")
        f.write(f"  {txt_path.name}\n")

    # Print summary
    print(f"\n{'─'*60}")
    print(f" RESULTS: {mode.upper()} at {digits}-digit scale")
    print(f"{'─'*60}")
    if speedups:
        print(f"  Valid runs:        {len(valid)} / {len(results)}")
        print(f"  Median speedup:    {summary['median_speedup']}x")
        print(f"  Geometric mean:    {summary['geometric_mean_speedup']}x")
        print(f"  Range:             [{summary['min_speedup']}x — {summary['max_speedup']}x]")
        print(f"  Cand. reduction:   {summary['median_cand_ratio']}x (median)")
    else:
        print(f"  No valid runs.")
    print(f"\n  Output: {outdir}/")
    print()

    return summary


def main():
    parser = argparse.ArgumentParser(
        description="ExecMesh × WheelProof Paired Benchmark",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python benchmark_cli.py --mode bn --digits 8 --runs 20
  python benchmark_cli.py --mode triplet --digits 10 --runs 20
  python benchmark_cli.py --mode both --digits 8 --runs 15 --outdir results
        """,
    )
    parser.add_argument("--mode", choices=["bn", "triplet", "both"], default="both")
    parser.add_argument("--digits", type=int, default=8, help="Digit scale for x (BN) or prime (triplet)")
    parser.add_argument("--runs", type=int, default=15, help="Number of paired trials")
    parser.add_argument("--basis", default="2,3,5,7,11,13", help="Comma-separated prime basis")
    parser.add_argument("--offsets", default="0,2,6", help="Triplet offsets")
    parser.add_argument("--mr-rounds", type=int, default=20, help="Miller-Rabin rounds")
    parser.add_argument("--max-candidates", type=int, default=500000)
    parser.add_argument("--workers", type=int, default=0, help="Parallel workers (0=auto)")
    parser.add_argument("--outdir", default="benchmark_output")
    args = parser.parse_args()

    basis = tuple(int(x.strip()) for x in args.basis.split(","))
    offsets = tuple(int(x.strip()) for x in args.offsets.split(","))
    workers = args.workers or max(1, (os.cpu_count() or 2) - 1)

    print("═" * 60)
    print(" ExecMesh × WheelProof — Paired Benchmark Suite")
    print(" Patent Pending: US 63/923,732")
    print("═" * 60)

    summaries = []

    if args.mode in ("bn", "both"):
        s = run_bn_benchmark(
            args.digits, args.runs, basis, args.mr_rounds,
            args.max_candidates, workers, args.outdir,
        )
        summaries.append(s)

    if args.mode in ("triplet", "both"):
        td = min(args.digits + 2, 14)  # triplets need slightly larger scale for drama
        s = run_triplet_benchmark(
            td, args.runs, basis, offsets, args.mr_rounds,
            args.max_candidates, workers, args.outdir,
        )
        summaries.append(s)

    # Combined summary
    if len(summaries) > 1:
        combined_path = Path(args.outdir) / "combined_summary.json"
        combined_path.write_text(json.dumps(summaries, indent=2))
        print(f"\nCombined summary: {combined_path}")

    print("\nDone.")


if __name__ == "__main__":
    main()
