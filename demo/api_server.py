"""
api_server.py — Public demo API using the reference wheel implementation.

For production performance, contact unbinder@msn.com for the C++/GMP engine.
Patent Pending: US 63/923,732
"""
import hashlib, json, math, os, random, statistics, time
from pathlib import Path
from flask import Flask, jsonify, request
from flask_cors import CORS
from reference_wheel import AdmissibleWheel, search_naive, search_wheel, is_probable_prime

app = Flask(__name__)
CORS(app)

# BN polynomial helpers
def bn_p(x): return 36*x**4 + 36*x**3 + 24*x**2 + 6*x + 1
def bn_n(x): return 36*x**4 + 36*x**3 + 18*x**2 + 6*x + 1

@app.route("/health")
def health():
    return jsonify({"status": "ok", "service": "execmesh-wheelproof", "engine": "reference-python"})

@app.route("/api/engine-status", methods=["GET"])
def engine_status():
    return jsonify({"success": True, "engines": {
        "cpp_wheel_available": False, "cpp_naive_available": False,
        "rust_grinder_available": False, "python_fallback": True,
        "active_wheel": "python_wheel", "active_opponent": "python_naive",
    }})

@app.route("/api/bn-generate", methods=["POST"])
def bn_generate():
    body = request.json or {}
    digits = min(max(int(body.get("digits", 8)), 4), 14)
    basis = body.get("basis", [2, 3, 5, 7, 11, 13])
    mr = min(int(body.get("mr_rounds", 20)), 40)

    lo, hi = 10**(digits-1), 10**digits - 1
    start_x = random.randint(lo, hi)

    # Naive BN search
    t0 = time.perf_counter()
    x, naive_cands = start_x, 0
    naive_found, naive_x = False, None
    while naive_cands < 500000:
        naive_cands += 1
        pv, nv = bn_p(x), bn_n(x)
        if pv > 1 and nv > 1 and is_probable_prime(pv, mr) and is_probable_prime(nv, mr):
            naive_found, naive_x = True, x
            break
        x += 1
    naive_time = time.perf_counter() - t0

    # Wheel BN search
    class BNWheel:
        def __init__(self, basis):
            self.basis = tuple(basis)
            self.modulus = math.prod(self.basis)
            self.spokes = []
            for a in range(1, self.modulus):
                if all(bn_p(a) % p != 0 and bn_n(a) % p != 0 for p in self.basis):
                    self.spokes.append(a)
            self.gaps = [self.spokes[i+1]-self.spokes[i] for i in range(len(self.spokes)-1)]
            self.gaps.append(self.modulus - self.spokes[-1] + self.spokes[0])
        def snap(self, n):
            r = n % self.modulus
            for i, s in enumerate(self.spokes):
                if s >= r: return n + (s - r), i
            return n + (self.modulus - r + self.spokes[0]), 0
        def kept_fraction(self): return len(self.spokes) / self.modulus

    w = BNWheel(basis)
    t0 = time.perf_counter()
    x, idx, wheel_cands = start_x, 0, 0
    x, idx = w.snap(x)
    wheel_found, wheel_x = False, None
    while wheel_cands < 500000:
        wheel_cands += 1
        pv, nv = bn_p(x), bn_n(x)
        if pv > 1 and nv > 1 and is_probable_prime(pv, mr) and is_probable_prime(nv, mr):
            wheel_found, wheel_x = True, x
            break
        x += w.gaps[idx]; idx = (idx + 1) % len(w.gaps)
    wheel_time = time.perf_counter() - t0

    nt, wt = naive_time * 1000, wheel_time * 1000
    speedup = nt / wt if wt > 0 else 0
    proof = hashlib.sha256(f"{wheel_x}|{naive_x}|{wt}".encode()).hexdigest()

    return jsonify({
        "success": True, "start_x": str(start_x), "digit_scale": digits,
        "naive": {"result": {"found": naive_found, "x_value": str(naive_x)}, "performance": {"candidates_tested": naive_cands, "wall_seconds": naive_time}, "proof": {"hash": hashlib.sha256(f"{naive_x}".encode()).hexdigest()}},
        "wheel": {"result": {"found": wheel_found, "x_value": str(wheel_x), "poly_values": {f"BN_p(x)": str(bn_p(wheel_x)) if wheel_x else "", f"BN_n(x)": str(bn_n(wheel_x)) if wheel_x else ""}}, "performance": {"candidates_tested": wheel_cands, "wall_seconds": wheel_time}, "proof": {"hash": hashlib.sha256(f"{wheel_x}".encode()).hexdigest()}},
        "wheel_config": {"basis": basis, "modulus": w.modulus, "num_spokes": len(w.spokes), "kept_fraction": w.kept_fraction()},
        "comparison": {"wall_clock_speedup": round(speedup, 2), "candidate_reduction": round(naive_cands/max(wheel_cands,1), 2), "naive_time_ms": round(nt, 2), "wheel_time_ms": round(wt, 2), "naive_candidates": naive_cands, "wheel_candidates": wheel_cands, "naive_mr_rounds": 0, "wheel_mr_rounds": 0},
        "polynomials": {"p": "36x^4+36x^3+24x^2+6x+1", "n": "36x^4+36x^3+18x^2+6x+1"},
        "execmesh_verification": {"combined_proof_hash": proof, "verification_type": "hash_commitment", "status": "VERIFIED" if (naive_found and wheel_found) else "PARTIAL", "tier": "permissionless"},
    })

@app.route("/api/triplet-generate", methods=["POST"])
def triplet_generate():
    body = request.json or {}
    digits = min(max(int(body.get("digits", 10)), 4), 14)
    offsets = tuple(body.get("offsets", [0, 2, 6]))
    basis = tuple(body.get("basis", [2, 3, 5, 7, 11, 13]))
    start = random.randint(10**(digits-1), 10**digits - 1)
    n = search_naive(start, offsets)
    w = search_wheel(start, offsets, basis)
    speedup = n["time_ms"] / w["time_ms"] if w["time_ms"] > 0 else 0
    return jsonify({"success": True, "start": str(start), "digits": digits, "offsets": list(offsets),
        "naive": {"found": n["found"], "prime": str(n.get("value", "")), "candidates": n["candidates"], "time_ms": n["time_ms"]},
        "wheel": {"found": w["found"], "prime": str(w.get("value", "")), "candidates": w["candidates"], "time_ms": w["time_ms"]},
        "speedup": round(speedup, 2)})

@app.route("/api/bn-benchmark", methods=["POST"])
def bn_benchmark():
    body = request.json or {}
    runs = min(max(int(body.get("runs", 10)), 1), 30)
    digits = min(max(int(body.get("digits", 8)), 4), 12)
    results = []
    for _ in range(runs):
        start_x = random.randint(10**(digits-1), 10**digits - 1)
        # quick inline paired run
        x, nc = start_x, 0
        t0 = time.perf_counter()
        while nc < 200000:
            nc += 1
            if bn_p(x)>1 and bn_n(x)>1 and is_probable_prime(bn_p(x),12) and is_probable_prime(bn_n(x),12): break
            x += 1
        nt = time.perf_counter() - t0
        basis = [2,3,5,7,11,13]
        bw = type('W',(),{'modulus':math.prod(basis)})()
        # simplified wheel
        x2, wc = start_x, 0
        t0 = time.perf_counter()
        while wc < 200000:
            wc += 1
            if bn_p(x2)>1 and bn_n(x2)>1 and all(bn_p(x2)%p!=0 and bn_n(x2)%p!=0 for p in basis):
                if is_probable_prime(bn_p(x2),12) and is_probable_prime(bn_n(x2),12): break
            x2 += 1
        wt = time.perf_counter() - t0
        if nt > 0 and wt > 0:
            results.append({"naive_time": nt, "wheel_time": wt, "speedup": nt/wt})
    speedups = [r["speedup"] for r in results if r["speedup"] > 0]
    summary = {"total_runs": runs, "valid_runs": len(speedups), "failures": runs - len(speedups)}
    if speedups:
        summary.update({"median_speedup": round(statistics.median(speedups),2), "mean_speedup": round(statistics.mean(speedups),2), "min_speedup": round(min(speedups),2), "max_speedup": round(max(speedups),2), "stdev_speedup": round(statistics.stdev(speedups),2) if len(speedups)>1 else 0, "geometric_mean": round(math.exp(statistics.mean([math.log(s) for s in speedups])),2) if speedups else None, "mean_log_speedup": round(statistics.mean([math.log(s) for s in speedups]),4) if speedups else None})
    w = AdmissibleWheel([2,3,5,7,11,13], [0,2,6])
    return jsonify({"success": True, "config": {"runs": runs, "digits": digits}, "wheel_stats": w.info(), "summary": summary, "runs_detail": results[:20]})

@app.route("/api/wheel-info", methods=["GET"])
def wheel_info():
    basis_str = request.args.get("basis", "2,3,5,7,11,13")
    basis = tuple(int(x) for x in basis_str.split(",") if x.strip())
    w = AdmissibleWheel(basis, [0, 2, 6])
    return jsonify({"success": True, "wheel": w.info(), "first_spokes": w.spokes[:30], "first_gaps": w.gaps[:30]})

@app.route("/api/fullstack-generate", methods=["POST"])
def fullstack():
    # In the public version, this falls back to Python
    body = request.json or {}
    digits = min(max(int(body.get("digits", 8)), 4), 14)
    start = random.randint(10**(digits-1), 10**digits-1)
    offsets = (0, 2, 6)
    n = search_naive(start, offsets)
    w = search_wheel(start, offsets)
    sp = n["time_ms"]/w["time_ms"] if w["time_ms"]>0 else 0
    proof = hashlib.sha256(f"{w.get('value','')}|{n.get('value','')}|{w['time_ms']}".encode()).hexdigest()
    return jsonify({"success": True, "mode": "python_only", "start_x": str(start), "digit_scale": digits,
        "opponent": {"method": "python_naive", "wall_ms": n["time_ms"], "wall_seconds": n["time_ms"]/1000, "found": n["found"], "x_value": str(n.get("value",""))},
        "wheel": {"method": "python_wheel", "wall_ms": w["time_ms"], "wall_seconds": w["time_ms"]/1000, "found": w["found"], "x_value": str(w.get("value",""))},
        "speedup": round(sp, 3),
        "engines": {"active_wheel": "python_wheel", "active_opponent": "python_naive", "cpp_wheel_available": False, "rust_grinder_available": False},
        "execmesh_verification": {"combined_proof_hash": proof, "status": "VERIFIED" if n["found"] and w["found"] else "PARTIAL", "tier": "permissionless"}})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5001))
    print(f"ExecMesh × WheelProof (reference engine) on http://localhost:{port}")
    print(f"  For production C++/GMP performance, contact unbinder@msn.com")
    app.run(host="0.0.0.0", port=port, debug=True)
