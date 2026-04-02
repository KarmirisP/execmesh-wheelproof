"""
reference_wheel.py — Reference implementation of the Admissible Residue Torus.

This is a simplified, educational version demonstrating the mathematical concept.
The production engine (proprietary, C++/GMP) includes multi-threaded search,
optimized gap tables, and architecture-specific tuning.

Patent Pending: US 63/923,732
"""
from __future__ import annotations

import math
import random
import time
from typing import Dict, List, Sequence, Tuple

SMALL_PRIMES = (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)


def is_probable_prime(n: int, rounds: int = 20) -> bool:
    """Miller-Rabin primality test."""
    if n < 2:
        return False
    if n < 4:
        return True
    if n % 2 == 0:
        return False
    for p in SMALL_PRIMES:
        if n == p:
            return True
        if n % p == 0:
            return False
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    rng = random.Random(n % (2**32))
    for _ in range(rounds):
        a = rng.randrange(2, n - 1)
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1:
                break
        else:
            return False
    return True


class AdmissibleWheel:
    """Admissible Residue Torus for a prime k-tuple.

    Given a set of offsets H = {h1, ..., hk} and a prime basis P = {p1, ..., pm},
    constructs the set of residue classes mod M = prod(P) where no offset
    forces divisibility by any basis prime.
    """

    def __init__(self, basis: Sequence[int], offsets: Sequence[int]):
        self.basis = tuple(basis)
        self.offsets = tuple(offsets)
        self.modulus = math.prod(self.basis)

        # Build admissible spoke list
        self.spokes = []
        for a in range(1, self.modulus):
            if all(
                (a + h) % p != 0
                for p in self.basis
                for h in self.offsets
            ):
                self.spokes.append(a)

        if not self.spokes:
            raise ValueError("No admissible residue classes found")

        # Precompute gap table for O(1) traversal
        self.gaps = [
            self.spokes[i + 1] - self.spokes[i]
            for i in range(len(self.spokes) - 1)
        ]
        self.gaps.append(self.modulus - self.spokes[-1] + self.spokes[0])

    @property
    def kept_fraction(self) -> float:
        return len(self.spokes) / self.modulus

    @property
    def compression(self) -> float:
        return 1.0 / self.kept_fraction

    def snap_forward(self, n: int) -> Tuple[int, int]:
        """Snap n to the nearest admissible spoke >= n. Returns (value, index)."""
        r = n % self.modulus
        for i, spoke in enumerate(self.spokes):
            if spoke >= r:
                return n + (spoke - r), i
        return n + (self.modulus - r + self.spokes[0]), 0

    def info(self) -> Dict:
        return {
            "basis": list(self.basis),
            "offsets": list(self.offsets),
            "modulus": self.modulus,
            "num_spokes": len(self.spokes),
            "kept_fraction": round(self.kept_fraction, 6),
            "compression": f"{self.compression:.1f}x",
        }


def search_naive(
    start: int, offsets: Sequence[int], mr_rounds: int = 20, max_cand: int = 500_000
) -> Dict:
    """Naive odd-step search."""
    t0 = time.perf_counter()
    p = start | 1
    tested = 0
    while tested < max_cand:
        tested += 1
        if all(is_probable_prime(p + h, mr_rounds) for h in offsets):
            return {
                "found": True, "value": p, "candidates": tested,
                "time_ms": round((time.perf_counter() - t0) * 1000, 2),
            }
        p += 2
    return {"found": False, "candidates": tested, "time_ms": round((time.perf_counter() - t0) * 1000, 2)}


def search_wheel(
    start: int, offsets: Sequence[int],
    basis: Sequence[int] = (2, 3, 5, 7, 11, 13),
    mr_rounds: int = 20, max_cand: int = 500_000,
) -> Dict:
    """Wheel-sieve search using the Admissible Residue Torus."""
    wheel = AdmissibleWheel(basis, offsets)
    t0 = time.perf_counter()
    p, idx = wheel.snap_forward(start)
    tested = 0
    while tested < max_cand:
        tested += 1
        if all(is_probable_prime(p + h, mr_rounds) for h in offsets):
            return {
                "found": True, "value": p, "candidates": tested,
                "time_ms": round((time.perf_counter() - t0) * 1000, 2),
                "wheel": wheel.info(),
            }
        p += wheel.gaps[idx]
        idx = (idx + 1) % len(wheel.gaps)
    return {"found": False, "candidates": tested, "time_ms": round((time.perf_counter() - t0) * 1000, 2)}


# ── Quick self-test ──
if __name__ == "__main__":
    import statistics

    print("Admissible Residue Torus — Reference Implementation")
    print("=" * 55)

    offsets = (0, 2, 6)
    basis = (2, 3, 5, 7, 11, 13)
    wheel = AdmissibleWheel(basis, offsets)
    print(f"\nWheel for triplets {{0,2,6}}:")
    print(f"  Basis:       {list(basis)}")
    print(f"  Modulus:     {wheel.modulus}")
    print(f"  Spokes:      {len(wheel.spokes)}")
    print(f"  Kept:        {wheel.kept_fraction:.4f}")
    print(f"  Compression: {wheel.compression:.1f}x")

    print(f"\nRunning 10 paired trials at 10-digit scale...")
    speedups = []
    for i in range(10):
        start = random.randint(10**9, 10**10)
        n = search_naive(start, offsets, mr_rounds=12)
        w = search_wheel(start, offsets, basis, mr_rounds=12)
        if n["found"] and w["found"] and w["time_ms"] > 0:
            sp = n["time_ms"] / w["time_ms"]
            speedups.append(sp)
            cr = n["candidates"] / max(w["candidates"], 1)
            print(f"  [{i+1:>2}] naive={n['candidates']:>5} cands  wheel={w['candidates']:>5} cands  "
                  f"ratio={cr:>5.1f}x  speedup={sp:>5.1f}x")

    if speedups:
        print(f"\n  Median speedup: {statistics.median(speedups):.1f}x")
        print(f"  Mean speedup:   {statistics.mean(speedups):.1f}x")
    print(f"\nPatent Pending: US 63/923,732")
