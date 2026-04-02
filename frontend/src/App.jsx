import { useState, useEffect, useRef, useCallback } from "react";

const API = "http://localhost:5001";

// ── Color tokens ──
const C = {
  bg: "#0a0e17",
  surface: "#111827",
  surfaceAlt: "#1a2236",
  border: "#1e293b",
  borderActive: "#3b82f6",
  text: "#e2e8f0",
  textDim: "#64748b",
  accent: "#3b82f6",
  accentGlow: "rgba(59,130,246,0.15)",
  green: "#22c55e",
  greenGlow: "rgba(34,197,94,0.12)",
  red: "#ef4444",
  amber: "#f59e0b",
  amberGlow: "rgba(245,158,11,0.12)",
  cyan: "#06b6d4",
};

// ── Shared styles ──
const card = {
  background: C.surface,
  border: `1px solid ${C.border}`,
  borderRadius: 12,
  padding: 24,
};

const mono = { fontFamily: "'JetBrains Mono', 'Fira Code', 'SF Mono', monospace" };
const label = { fontSize: 11, fontWeight: 600, letterSpacing: "0.08em", textTransform: "uppercase", color: C.textDim };

// ── Animated counter ──
function AnimVal({ value, suffix = "", prefix = "", decimals = 2, color = C.text }) {
  const [display, setDisplay] = useState(value);
  useEffect(() => {
    if (typeof value !== "number" || !isFinite(value)) { setDisplay(value); return; }
    const start = typeof display === "number" ? display : 0;
    const diff = value - start;
    if (Math.abs(diff) < 0.001) { setDisplay(value); return; }
    let frame;
    const t0 = performance.now();
    const dur = 600;
    const step = (now) => {
      const p = Math.min((now - t0) / dur, 1);
      const ease = 1 - Math.pow(1 - p, 3);
      setDisplay(start + diff * ease);
      if (p < 1) frame = requestAnimationFrame(step);
    };
    frame = requestAnimationFrame(step);
    return () => cancelAnimationFrame(frame);
  }, [value]);
  const txt = typeof display === "number" && isFinite(display) ? display.toFixed(decimals) : "—";
  return <span style={{ ...mono, color, fontWeight: 700 }}>{prefix}{txt}{suffix}</span>;
}

// ── Metric tile ──
function Tile({ label: lb, value, suffix, color = C.accent, glow }) {
  return (
    <div style={{
      ...card, padding: "16px 20px", textAlign: "center", flex: 1, minWidth: 140,
      background: glow || C.surface,
    }}>
      <div style={label}>{lb}</div>
      <div style={{ marginTop: 8, fontSize: 28 }}>
        <AnimVal value={value} suffix={suffix} color={color} />
      </div>
    </div>
  );
}

// ── Pipeline stage indicator ──
function PipelineStage({ name, status, index }) {
  const colors = { idle: C.textDim, running: C.amber, done: C.green, error: C.red };
  const c = colors[status] || C.textDim;
  return (
    <div style={{
      display: "flex", alignItems: "center", gap: 12, padding: "10px 16px",
      background: status === "running" ? C.amberGlow : status === "done" ? C.greenGlow : "transparent",
      borderRadius: 8, border: `1px solid ${status === "running" ? C.amber : status === "done" ? C.green : C.border}`,
      transition: "all 0.4s",
    }}>
      <div style={{
        width: 28, height: 28, borderRadius: "50%", display: "flex", alignItems: "center",
        justifyContent: "center", fontSize: 12, fontWeight: 700, color: "#fff",
        background: c, ...mono,
      }}>
        {status === "done" ? "✓" : status === "error" ? "✗" : index + 1}
      </div>
      <span style={{ color: c, fontWeight: 600, fontSize: 13 }}>{name}</span>
      {status === "running" && <span style={{ marginLeft: "auto", fontSize: 11, color: C.amber }}>⏳</span>}
    </div>
  );
}

// ── Bar chart (minimal, inline) ──
function CompareBar({ label: lb, naive, wheel, unit = "ms" }) {
  const max = Math.max(naive, wheel, 1);
  return (
    <div style={{ marginBottom: 16 }}>
      <div style={{ fontSize: 12, color: C.textDim, marginBottom: 6, fontWeight: 600 }}>{lb}</div>
      <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
        <div style={{ width: 60, fontSize: 11, color: C.textDim, textAlign: "right", ...mono }}>Naive</div>
        <div style={{ flex: 1, height: 22, background: C.bg, borderRadius: 4, overflow: "hidden", position: "relative" }}>
          <div style={{
            height: "100%", background: `linear-gradient(90deg, ${C.red}aa, ${C.red})`,
            width: `${(naive / max) * 100}%`, borderRadius: 4, transition: "width 0.8s ease-out",
          }} />
          <span style={{ position: "absolute", right: 8, top: 3, fontSize: 11, ...mono, color: C.text }}>
            {typeof naive === "number" ? naive.toFixed(1) : naive}{unit}
          </span>
        </div>
      </div>
      <div style={{ display: "flex", gap: 8, alignItems: "center", marginTop: 4 }}>
        <div style={{ width: 60, fontSize: 11, color: C.textDim, textAlign: "right", ...mono }}>Wheel</div>
        <div style={{ flex: 1, height: 22, background: C.bg, borderRadius: 4, overflow: "hidden", position: "relative" }}>
          <div style={{
            height: "100%", background: `linear-gradient(90deg, ${C.green}aa, ${C.green})`,
            width: `${(wheel / max) * 100}%`, borderRadius: 4, transition: "width 0.8s ease-out",
          }} />
          <span style={{ position: "absolute", right: 8, top: 3, fontSize: 11, ...mono, color: C.text }}>
            {typeof wheel === "number" ? wheel.toFixed(1) : wheel}{unit}
          </span>
        </div>
      </div>
    </div>
  );
}

// ── Hash display ──
function Hash({ value, label: lb }) {
  if (!value) return null;
  return (
    <div style={{ marginTop: 8 }}>
      <div style={{ ...label, marginBottom: 4 }}>{lb}</div>
      <div style={{
        ...mono, fontSize: 11, color: C.cyan, background: C.bg,
        padding: "8px 12px", borderRadius: 6, wordBreak: "break-all",
        border: `1px solid ${C.border}`,
      }}>
        {value}
      </div>
    </div>
  );
}

// ══════════════════════════════════════════════
// MAIN APP
// ══════════════════════════════════════════════
export default function App() {
  const [tab, setTab] = useState("fullstack");
  const [result, setResult] = useState(null);
  const [benchResult, setBenchResult] = useState(null);
  const [fullstackResult, setFullstackResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [pipeline, setPipeline] = useState([]);
  const [error, setError] = useState("");
  const [config, setConfig] = useState({ digits: 10, runs: 10, mr_rounds: 20, basis: "2,3,5,7,11,13" });
  const [backendOk, setBackendOk] = useState(null);
  const [engines, setEngines] = useState(null);

  // Health check + engine detection
  useEffect(() => {
    fetch(`${API}/health`).then(r => r.json())
      .then(() => {
        setBackendOk(true);
        fetch(`${API}/api/engine-status`).then(r => r.json()).then(d => setEngines(d.engines)).catch(() => {});
      })
      .catch(() => setBackendOk(false));
  }, []);

  // ── BN-curve single generation ──
  const runBN = useCallback(async () => {
    setLoading(true); setError(""); setResult(null);
    const stages = [
      "Seed generation", "Wheel torus construction",
      "Naive sequential search", "Wheel-sieve search",
      "Proof hash commitment", "ExecMesh verification",
    ];
    setPipeline(stages.map((s, i) => ({ name: s, status: "idle" })));

    try {
      // Animate pipeline
      for (let i = 0; i < stages.length; i++) {
        setPipeline(prev => prev.map((s, j) => ({
          ...s, status: j < i ? "done" : j === i ? "running" : "idle",
        })));
        await new Promise(r => setTimeout(r, i === 2 || i === 3 ? 100 : 300));
      }

      const res = await fetch(`${API}/api/bn-generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          digits: config.digits,
          basis: config.basis.split(",").map(Number),
          mr_rounds: config.mr_rounds,
        }),
      });
      const data = await res.json();
      if (!data.success) throw new Error("Generation failed");

      setPipeline(prev => prev.map(s => ({ ...s, status: "done" })));
      setResult(data);
    } catch (e) {
      setError(e.message);
      setPipeline(prev => prev.map(s => ({ ...s, status: s.status === "running" ? "error" : s.status })));
    } finally {
      setLoading(false);
    }
  }, [config]);

  // ── Benchmark ──
  const runBenchmark = useCallback(async () => {
    setLoading(true); setError(""); setBenchResult(null);
    try {
      const res = await fetch(`${API}/api/bn-benchmark`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          digits: config.digits,
          runs: config.runs,
          basis: config.basis.split(",").map(Number),
          mr_rounds: config.mr_rounds,
        }),
      });
      const data = await res.json();
      if (!data.success) throw new Error("Benchmark failed");
      setBenchResult(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, [config]);

  // ── Triplet ──
  const [tripletResult, setTripletResult] = useState(null);
  const runTriplet = useCallback(async () => {
    setLoading(true); setError(""); setTripletResult(null);
    try {
      const res = await fetch(`${API}/api/triplet-generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ digits: Math.min(config.digits + 2, 14) }),
      });
      const data = await res.json();
      setTripletResult(data);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }, [config]);

  // ── Full-stack (C++/Rust) generation ──
  const runFullstack = useCallback(async () => {
    setLoading(true); setError(""); setFullstackResult(null);
    const stages = [
      "Detect compiled engines", "Generate random seed",
      "Run opponent engine", "Run wheel sieve engine",
      "Compute proof hash", "Seal verification record",
    ];
    setPipeline(stages.map((s) => ({ name: s, status: "idle" })));

    try {
      for (let i = 0; i < stages.length; i++) {
        setPipeline(prev => prev.map((s, j) => ({
          ...s, status: j < i ? "done" : j === i ? "running" : "idle",
        })));
        await new Promise(r => setTimeout(r, i === 2 || i === 3 ? 100 : 250));
      }

      const res = await fetch(`${API}/api/fullstack-generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          digits: config.digits,
          basis: config.basis.split(",").map(Number),
          mr_rounds: config.mr_rounds,
        }),
      });
      const data = await res.json();
      if (!data.success) throw new Error("Generation failed");

      setPipeline(prev => prev.map(s => ({ ...s, status: "done" })));
      setFullstackResult(data);
      // Refresh engine status
      fetch(`${API}/api/engine-status`).then(r => r.json()).then(d => setEngines(d.engines)).catch(() => {});
    } catch (e) {
      setError(e.message);
      setPipeline(prev => prev.map(s => ({ ...s, status: s.status === "running" ? "error" : s.status })));
    } finally {
      setLoading(false);
    }
  }, [config]);

  return (
    <div style={{
      fontFamily: "'DM Sans', 'Helvetica Neue', sans-serif",
      background: C.bg, color: C.text, minHeight: "100vh", padding: "24px 20px",
    }}>
      <link href="https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet" />

      {/* ── Header ── */}
      <header style={{ maxWidth: 1100, margin: "0 auto 32px", display: "flex", alignItems: "center", justifyContent: "space-between", flexWrap: "wrap", gap: 16 }}>
        <div>
          <h1 style={{ margin: 0, fontSize: 28, fontWeight: 700, letterSpacing: "-0.02em" }}>
            <span style={{ color: C.accent }}>ExecMesh</span>
            <span style={{ color: C.textDim, fontWeight: 400 }}> × </span>
            <span style={{ color: C.green }}>WheelProof</span>
          </h1>
          <p style={{ margin: "4px 0 0", fontSize: 13, color: C.textDim }}>
            Admissible Residue Torus Engine → BN-curve ZKP parameters → Verifiable on-chain proofs
          </p>
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <div style={{
            ...mono, fontSize: 11, padding: "6px 12px", borderRadius: 20,
            background: backendOk ? C.greenGlow : "rgba(239,68,68,0.12)",
            color: backendOk ? C.green : backendOk === false ? C.red : C.textDim,
            border: `1px solid ${backendOk ? C.green : backendOk === false ? C.red : C.border}`,
          }}>
            {backendOk ? "● API connected" : backendOk === false ? "● API offline" : "● checking..."}
          </div>
          <div style={{
            ...mono, fontSize: 10, padding: "6px 12px", borderRadius: 20,
            background: C.surfaceAlt, color: C.textDim, border: `1px solid ${C.border}`,
          }}>
            Patent Pending US 63/923,732
          </div>
        </div>
      </header>

      <div style={{ maxWidth: 1100, margin: "0 auto" }}>

        {/* ── Tab bar ── */}
        <div style={{ display: "flex", gap: 4, marginBottom: 24, flexWrap: "wrap" }}>
          {[
            { id: "fullstack", label: "⚡ Full Stack" },
            { id: "bn", label: "BN Curve (Python)" },
            { id: "bench", label: "Statistical Benchmark" },
            { id: "triplet", label: "Prime Triplets" },
          ].map(t => (
            <button key={t.id} onClick={() => setTab(t.id)} style={{
              padding: "10px 20px", borderRadius: 8, border: "none", cursor: "pointer",
              fontWeight: 600, fontSize: 13, fontFamily: "inherit", transition: "all 0.2s",
              background: tab === t.id ? C.accent : C.surfaceAlt,
              color: tab === t.id ? "#fff" : C.textDim,
            }}>
              {t.label}
            </button>
          ))}
        </div>

        {/* ── Config strip ── */}
        <div style={{
          ...card, padding: "14px 20px", marginBottom: 20,
          display: "flex", gap: 20, alignItems: "center", flexWrap: "wrap",
        }}>
          <div>
            <div style={label}>Digit scale</div>
            <input type="number" min={4} max={20} value={config.digits}
              onChange={e => setConfig(c => ({ ...c, digits: +e.target.value }))}
              style={{ ...mono, width: 64, padding: "6px 8px", borderRadius: 6, border: `1px solid ${C.border}`, background: C.bg, color: C.text, fontSize: 14 }}
            />
          </div>
          <div>
            <div style={label}>Prime basis</div>
            <input value={config.basis}
              onChange={e => setConfig(c => ({ ...c, basis: e.target.value }))}
              style={{ ...mono, width: 160, padding: "6px 8px", borderRadius: 6, border: `1px solid ${C.border}`, background: C.bg, color: C.text, fontSize: 12 }}
            />
          </div>
          {tab === "bench" && (
            <div>
              <div style={label}>Runs</div>
              <input type="number" min={1} max={50} value={config.runs}
                onChange={e => setConfig(c => ({ ...c, runs: +e.target.value }))}
                style={{ ...mono, width: 64, padding: "6px 8px", borderRadius: 6, border: `1px solid ${C.border}`, background: C.bg, color: C.text, fontSize: 14 }}
              />
            </div>
          )}
          {/* Engine status badges */}
          {engines && tab === "fullstack" && (
            <div style={{ display: "flex", gap: 6, alignItems: "center" }}>
              {[
                ["C++ Wheel", engines.cpp_wheel_available],
                ["C++ Naive", engines.cpp_naive_available],
                ["Rust rug", engines.rust_grinder_available],
              ].map(([name, ok]) => (
                <span key={name} style={{
                  ...mono, fontSize: 9, padding: "3px 8px", borderRadius: 10,
                  background: ok ? C.greenGlow : C.surfaceAlt,
                  color: ok ? C.green : C.textDim,
                  border: `1px solid ${ok ? C.green : C.border}`,
                }}>
                  {ok ? "●" : "○"} {name}
                </span>
              ))}
            </div>
          )}
          <button
            onClick={
              tab === "fullstack" ? runFullstack :
              tab === "bn" ? runBN :
              tab === "bench" ? runBenchmark : runTriplet
            }
            disabled={loading || backendOk === false}
            style={{
              marginLeft: "auto", padding: "10px 28px", borderRadius: 8, border: "none",
              background: loading ? C.textDim : `linear-gradient(135deg, ${C.accent}, #6366f1)`,
              color: "#fff", fontWeight: 700, fontSize: 14, cursor: loading ? "wait" : "pointer",
              fontFamily: "inherit", boxShadow: loading ? "none" : `0 4px 20px ${C.accentGlow}`,
            }}
          >
            {loading ? "Running..." : tab === "bench" ? `Run ${config.runs} Trials` : "Generate & Verify"}
          </button>
        </div>

        {error && (
          <div style={{ ...card, background: "rgba(239,68,68,0.08)", border: `1px solid ${C.red}`, marginBottom: 20, color: C.red, fontSize: 13 }}>
            {error}. {backendOk === false && "Start the backend: cd backend && python app.py"}
          </div>
        )}

        {/* ═══════════════ FULL STACK TAB ═══════════════ */}
        {tab === "fullstack" && (
          <div style={{ display: "grid", gridTemplateColumns: "280px 1fr", gap: 20 }}>
            {/* Pipeline */}
            <div style={{ ...card }}>
              <div style={{ ...label, marginBottom: 12 }}>Verification Pipeline</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                {pipeline.length > 0 ? pipeline.map((s, i) => <PipelineStage key={i} {...s} index={i} />)
                  : <div style={{ color: C.textDim, fontSize: 13 }}>Press Generate & Verify to start</div>
                }
              </div>
              {engines && (
                <div style={{ marginTop: 20 }}>
                  <div style={{ ...label, marginBottom: 8 }}>Active Engines</div>
                  <div style={{ ...mono, fontSize: 11, color: C.green, marginBottom: 4 }}>
                    Wheel: {engines.active_wheel}
                  </div>
                  <div style={{ ...mono, fontSize: 11, color: C.amber }}>
                    Opponent: {engines.active_opponent}
                  </div>
                </div>
              )}
            </div>

            {/* Results */}
            <div>
              {fullstackResult ? (
                <>
                  {/* Hero speedup */}
                  <div style={{
                    ...card, marginBottom: 20, textAlign: "center",
                    background: `linear-gradient(135deg, ${C.greenGlow}, ${C.accentGlow})`,
                    border: `1px solid ${C.green}`,
                  }}>
                    <div style={label}>Wall-Clock Speedup</div>
                    <div style={{ fontSize: 56, fontWeight: 800, color: C.green, ...mono, marginTop: 8 }}>
                      {fullstackResult.speedup}×
                    </div>
                    <div style={{ fontSize: 13, color: C.textDim, marginTop: 4 }}>
                      <span style={{ color: C.green }}>{fullstackResult.wheel?.method}</span>
                      {" vs "}
                      <span style={{ color: C.amber }}>{fullstackResult.opponent?.method}</span>
                    </div>
                  </div>

                  {/* Comparison bars */}
                  <div style={{ ...card, marginBottom: 20 }}>
                    <div style={{ ...label, marginBottom: 16 }}>Head-to-head Comparison</div>
                    <CompareBar
                      label="Wall-clock time"
                      naive={fullstackResult.opponent?.wall_ms || 0}
                      wheel={fullstackResult.wheel?.wall_ms || 0}
                      unit="ms"
                    />
                  </div>

                  {/* Found parameters */}
                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 20 }}>
                    <div style={{ ...card }}>
                      <div style={{ ...label, marginBottom: 8, color: C.amber }}>
                        Opponent ({fullstackResult.opponent?.method})
                      </div>
                      <div style={{ ...mono, fontSize: 12, color: C.text, wordBreak: "break-all" }}>
                        x = {fullstackResult.opponent?.x_value || "—"}
                      </div>
                      <div style={{ ...mono, fontSize: 10, color: C.textDim, marginTop: 6 }}>
                        {fullstackResult.opponent?.wall_ms}ms
                      </div>
                    </div>
                    <div style={{ ...card, borderColor: C.green }}>
                      <div style={{ ...label, marginBottom: 8, color: C.green }}>
                        Wheel ({fullstackResult.wheel?.method})
                      </div>
                      <div style={{ ...mono, fontSize: 12, color: C.text, wordBreak: "break-all" }}>
                        x = {fullstackResult.wheel?.x_value || "—"}
                      </div>
                      <div style={{ ...mono, fontSize: 10, color: C.textDim, marginTop: 6 }}>
                        {fullstackResult.wheel?.wall_ms}ms
                      </div>
                    </div>
                  </div>

                  {/* ExecMesh proof */}
                  {fullstackResult.execmesh_verification && (
                    <div style={{ ...card, borderColor: fullstackResult.execmesh_verification.status === "VERIFIED" ? C.green : C.amber }}>
                      <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 12 }}>
                        <div style={{ ...label, margin: 0 }}>ExecMesh Verification Record</div>
                        <span style={{
                          ...mono, fontSize: 10, padding: "3px 10px", borderRadius: 12,
                          background: fullstackResult.execmesh_verification.status === "VERIFIED" ? C.greenGlow : C.amberGlow,
                          color: fullstackResult.execmesh_verification.status === "VERIFIED" ? C.green : C.amber,
                          border: `1px solid ${fullstackResult.execmesh_verification.status === "VERIFIED" ? C.green : C.amber}`,
                        }}>
                          {fullstackResult.execmesh_verification.status}
                        </span>
                        <span style={{
                          ...mono, fontSize: 10, padding: "3px 10px", borderRadius: 12,
                          background: C.surfaceAlt, color: C.textDim, border: `1px solid ${C.border}`,
                        }}>
                          {fullstackResult.mode === "fullstack" ? "COMPILED ENGINES" : "PYTHON FALLBACK"}
                        </span>
                      </div>
                      <Hash value={fullstackResult.execmesh_verification.combined_proof_hash} label="Combined SHA-256 Proof Hash" />
                    </div>
                  )}
                </>
              ) : !loading && (
                <div style={{ ...card, textAlign: "center", padding: 48, color: C.textDim }}>
                  <div style={{ fontSize: 48, marginBottom: 16 }}>⚡</div>
                  <div style={{ fontSize: 17, fontWeight: 700, marginBottom: 8, color: C.text }}>Full Stack Integration Demo</div>
                  <div style={{ fontSize: 13, maxWidth: 520, margin: "0 auto", lineHeight: 1.6 }}>
                    Runs the <strong style={{ color: C.green }}>C++/GMP Admissible Wheel Sieve</strong> against
                    the best available opponent — either
                    the <strong style={{ color: C.amber }}>Rust <code style={mono}>rug</code> crate grinder</strong> (industry standard)
                    or a C++ naive engine.
                    <br/><br/>
                    If compiled binaries aren't detected, falls back to pure Python.
                    Run <code style={{ ...mono, color: C.cyan, fontSize: 11 }}>scripts/full_stack_benchmark.sh</code> to compile everything.
                  </div>
                </div>
              )}
            </div>
          </div>
        )}

        {/* ═══════════════ BN TAB ═══════════════ */}
        {tab === "bn" && (
          <div style={{ display: "grid", gridTemplateColumns: "280px 1fr", gap: 20 }}>
            {/* Pipeline */}
            <div style={{ ...card }}>
              <div style={{ ...label, marginBottom: 12 }}>Verification Pipeline</div>
              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                {pipeline.map((s, i) => <PipelineStage key={i} {...s} index={i} />)}
                {pipeline.length === 0 && <div style={{ color: C.textDim, fontSize: 13 }}>Press Generate & Verify to start</div>}
              </div>
            </div>

            {/* Results */}
            <div>
              {result && (
                <>
                  {/* Speedup tiles */}
                  <div style={{ display: "flex", gap: 12, marginBottom: 20, flexWrap: "wrap" }}>
                    <Tile label="Wall-clock Speedup" value={result.comparison.wall_clock_speedup} suffix="×" color={C.green} glow={C.greenGlow} />
                    <Tile label="Candidate Reduction" value={result.comparison.candidate_reduction} suffix="×" color={C.cyan} />
                    <Tile label="Wheel Compression" value={1 / (result.wheel_config?.kept_fraction || 0.5)} suffix="×" color={C.accent} />
                  </div>

                  {/* Comparison bars */}
                  <div style={{ ...card, marginBottom: 20 }}>
                    <div style={{ ...label, marginBottom: 16 }}>Head-to-head Comparison</div>
                    <CompareBar label="Wall-clock time" naive={result.comparison.naive_time_ms} wheel={result.comparison.wheel_time_ms} unit="ms" />
                    <CompareBar label="Candidates tested" naive={result.comparison.naive_candidates} wheel={result.comparison.wheel_candidates} unit="" />
                    <CompareBar label="Miller-Rabin rounds" naive={result.comparison.naive_mr_rounds} wheel={result.comparison.wheel_mr_rounds} unit="" />
                  </div>

                  {/* Found parameters */}
                  <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12, marginBottom: 20 }}>
                    <div style={{ ...card }}>
                      <div style={{ ...label, marginBottom: 8, color: C.red }}>Naive Result</div>
                      <div style={{ ...mono, fontSize: 12, color: C.text, wordBreak: "break-all" }}>
                        x = {result.naive?.result?.x_value || "—"}
                      </div>
                      <div style={{ ...mono, fontSize: 10, color: C.textDim, marginTop: 8 }}>
                        {result.naive?.performance?.wall_seconds ? `${(result.naive.performance.wall_seconds * 1000).toFixed(1)}ms` : ""}
                        {" · "}
                        {result.naive?.performance?.candidates_tested} candidates
                      </div>
                    </div>
                    <div style={{ ...card, borderColor: C.green }}>
                      <div style={{ ...label, marginBottom: 8, color: C.green }}>Wheel Result</div>
                      <div style={{ ...mono, fontSize: 12, color: C.text, wordBreak: "break-all" }}>
                        x = {result.wheel?.result?.x_value || "—"}
                      </div>
                      <div style={{ ...mono, fontSize: 10, color: C.textDim, marginTop: 8 }}>
                        {result.wheel?.performance?.wall_seconds ? `${(result.wheel.performance.wall_seconds * 1000).toFixed(1)}ms` : ""}
                        {" · "}
                        {result.wheel?.performance?.candidates_tested} candidates
                      </div>
                    </div>
                  </div>

                  {/* Polynomial values */}
                  {result.wheel?.result?.poly_values && Object.keys(result.wheel.result.poly_values).length > 0 && (
                    <div style={{ ...card, marginBottom: 20 }}>
                      <div style={{ ...label, marginBottom: 12 }}>Generated BN Curve Parameters</div>
                      {Object.entries(result.wheel.result.poly_values).map(([k, v]) => (
                        <div key={k} style={{ marginBottom: 10 }}>
                          <div style={{ fontSize: 11, color: C.textDim, marginBottom: 2 }}>{k}</div>
                          <div style={{ ...mono, fontSize: 11, color: C.green, background: C.bg, padding: "6px 10px", borderRadius: 6, wordBreak: "break-all", border: `1px solid ${C.border}` }}>
                            {v}
                          </div>
                        </div>
                      ))}
                      <div style={{ marginTop: 12, fontSize: 11, color: C.textDim }}>
                        Both values are probable primes (20-round Miller-Rabin) — suitable for pairing-friendly BN curve construction.
                      </div>
                    </div>
                  )}

                  {/* ExecMesh verification */}
                  <div style={{ ...card, borderColor: result.execmesh_verification?.status === "VERIFIED" ? C.green : C.amber }}>
                    <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 12 }}>
                      <div style={{ ...label, margin: 0 }}>ExecMesh Verification Record</div>
                      <span style={{
                        ...mono, fontSize: 10, padding: "3px 10px", borderRadius: 12,
                        background: result.execmesh_verification?.status === "VERIFIED" ? C.greenGlow : C.amberGlow,
                        color: result.execmesh_verification?.status === "VERIFIED" ? C.green : C.amber,
                        border: `1px solid ${result.execmesh_verification?.status === "VERIFIED" ? C.green : C.amber}`,
                      }}>
                        {result.execmesh_verification?.status}
                      </span>
                      <span style={{
                        ...mono, fontSize: 10, padding: "3px 10px", borderRadius: 12,
                        background: C.surfaceAlt, color: C.textDim, border: `1px solid ${C.border}`,
                      }}>
                        TIER 1 — {result.execmesh_verification?.tier}
                      </span>
                    </div>
                    <Hash value={result.execmesh_verification?.combined_proof_hash} label="Combined SHA-256 Proof Hash" />
                    <Hash value={result.naive?.proof?.hash} label="Naive Engine Commitment" />
                    <Hash value={result.wheel?.proof?.hash} label="Wheel Engine Commitment" />
                  </div>
                </>
              )}
            </div>
          </div>
        )}

        {/* ═══════════════ BENCHMARK TAB ═══════════════ */}
        {tab === "bench" && benchResult && (
          <div>
            <div style={{ display: "flex", gap: 12, marginBottom: 20, flexWrap: "wrap" }}>
              <Tile label="Median Speedup" value={benchResult.summary.median_speedup} suffix="×" color={C.green} glow={C.greenGlow} />
              <Tile label="Geometric Mean" value={benchResult.summary.geometric_mean} suffix="×" color={C.cyan} />
              <Tile label="Max Speedup" value={benchResult.summary.max_speedup} suffix="×" color={C.accent} />
              <Tile label="Valid / Total" value={benchResult.summary.valid_runs} suffix={` / ${benchResult.summary.total_runs}`} color={C.text} decimals={0} />
            </div>

            <div style={{ ...card, marginBottom: 20 }}>
              <div style={{ ...label, marginBottom: 16 }}>Per-Run Speedup Distribution</div>
              <div style={{ display: "flex", alignItems: "flex-end", gap: 3, height: 160, padding: "0 4px" }}>
                {(benchResult.runs_detail || []).map((r, i) => {
                  const maxS = Math.max(...(benchResult.runs_detail || []).map(x => x.speedup || 1));
                  const h = ((r.speedup || 0) / maxS) * 140;
                  const isAbove1 = (r.speedup || 0) > 1;
                  return (
                    <div key={i} style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center" }}>
                      <div style={{ ...mono, fontSize: 9, color: C.textDim, marginBottom: 4 }}>
                        {(r.speedup || 0).toFixed(1)}×
                      </div>
                      <div style={{
                        width: "100%", height: h, minHeight: 4, borderRadius: "4px 4px 0 0",
                        background: isAbove1
                          ? `linear-gradient(180deg, ${C.green}, ${C.green}88)`
                          : `linear-gradient(180deg, ${C.red}, ${C.red}88)`,
                      }} />
                    </div>
                  );
                })}
              </div>
              <div style={{ ...mono, fontSize: 10, color: C.textDim, textAlign: "center", marginTop: 8 }}>
                Each bar = 1 paired trial (naive vs wheel, same random seed)
              </div>
            </div>

            <div style={{ ...card }}>
              <div style={{ ...label, marginBottom: 12 }}>Statistical Summary</div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 12 }}>
                {[
                  ["Mean speedup", benchResult.summary.mean_speedup, "×"],
                  ["Std deviation", benchResult.summary.stdev_speedup, ""],
                  ["Min speedup", benchResult.summary.min_speedup, "×"],
                  ["Mean log-speedup", benchResult.summary.mean_log_speedup, ""],
                ].map(([k, v, s]) => (
                  <div key={k} style={{ padding: "8px 12px", background: C.bg, borderRadius: 8, display: "flex", justifyContent: "space-between" }}>
                    <span style={{ fontSize: 12, color: C.textDim }}>{k}</span>
                    <span style={{ ...mono, fontSize: 13, color: C.text }}>{v != null ? `${v}${s}` : "—"}</span>
                  </div>
                ))}
              </div>
              <div style={{ marginTop: 16, ...mono, fontSize: 11, color: C.textDim }}>
                Wheel config: basis={JSON.stringify(benchResult.wheel_stats?.basis)},
                modulus={benchResult.wheel_stats?.modulus},
                kept={((benchResult.wheel_stats?.kept_fraction || 0) * 100).toFixed(1)}%
              </div>
            </div>
          </div>
        )}

        {/* ═══════════════ TRIPLET TAB ═══════════════ */}
        {tab === "triplet" && tripletResult && (
          <div>
            <div style={{ display: "flex", gap: 12, marginBottom: 20, flexWrap: "wrap" }}>
              <Tile label="Speedup" value={tripletResult.speedup} suffix="×" color={C.green} glow={C.greenGlow} />
              <Tile label="Naive candidates" value={tripletResult.naive?.candidates} suffix="" color={C.red} decimals={0} />
              <Tile label="Wheel candidates" value={tripletResult.wheel?.candidates} suffix="" color={C.green} decimals={0} />
            </div>
            <div style={{ ...card, marginBottom: 20 }}>
              <div style={{ ...label, marginBottom: 16 }}>Prime Triplet Search (p, p+2, p+6)</div>
              <CompareBar label="Wall-clock time" naive={tripletResult.naive?.time_ms || 0} wheel={tripletResult.wheel?.time_ms || 0} unit="ms" />
              <CompareBar label="Candidates tested" naive={tripletResult.naive?.candidates || 0} wheel={tripletResult.wheel?.candidates || 0} unit="" />
            </div>
            {tripletResult.wheel?.prime && (
              <div style={{ ...card }}>
                <div style={{ ...label, marginBottom: 8 }}>Found Prime Triplet</div>
                <div style={{ ...mono, fontSize: 13, color: C.green, wordBreak: "break-all" }}>
                  p = {tripletResult.wheel.prime}
                </div>
                <div style={{ ...mono, fontSize: 12, color: C.textDim, marginTop: 4 }}>
                  p+2 = {BigInt(tripletResult.wheel.prime) + 2n + ""}
                </div>
                <div style={{ ...mono, fontSize: 12, color: C.textDim, marginTop: 2 }}>
                  p+6 = {BigInt(tripletResult.wheel.prime) + 6n + ""}
                </div>
              </div>
            )}
          </div>
        )}

        {/* ── Empty state hints ── */}
        {tab === "bench" && !benchResult && !loading && (
          <div style={{ ...card, textAlign: "center", padding: 48, color: C.textDim }}>
            <div style={{ fontSize: 40, marginBottom: 12 }}>📊</div>
            <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Statistical Benchmark</div>
            <div style={{ fontSize: 13 }}>Run {config.runs} paired trials to measure the speedup distribution with confidence intervals.</div>
          </div>
        )}
        {tab === "triplet" && !tripletResult && !loading && (
          <div style={{ ...card, textAlign: "center", padding: 48, color: C.textDim }}>
            <div style={{ fontSize: 40, marginBottom: 12 }}>🔢</div>
            <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>Prime Triplet Search</div>
            <div style={{ fontSize: 13 }}>The wheel sieve shows more dramatic speedups on linear constellations (p, p+2, p+6) — typically 5–25× at 10-digit scale.</div>
          </div>
        )}
        {tab === "bn" && !result && !loading && pipeline.length === 0 && (
          <div style={{ display: "grid", gridTemplateColumns: "280px 1fr", gap: 20 }}>
            <div style={{ ...card }}>
              <div style={{ ...label, marginBottom: 12 }}>Verification Pipeline</div>
              <div style={{ color: C.textDim, fontSize: 13 }}>Press Generate & Verify to start</div>
            </div>
            <div style={{ ...card, textAlign: "center", padding: 48, color: C.textDim }}>
              <div style={{ fontSize: 40, marginBottom: 12 }}>⚡</div>
              <div style={{ fontSize: 15, fontWeight: 600, marginBottom: 8 }}>BN Curve Parameter Generation</div>
              <div style={{ fontSize: 13, maxWidth: 500, margin: "0 auto" }}>
                Generates Barreto-Naehrig pairing-friendly curve parameters by finding x such that both
                <span style={{ ...mono, fontSize: 11, color: C.cyan }}> p(x)=36x⁴+36x³+24x²+6x+1 </span>
                and
                <span style={{ ...mono, fontSize: 11, color: C.cyan }}> n(x)=36x⁴+36x³+18x²+6x+1 </span>
                are simultaneously prime. The wheel sieve pre-filters x values that cannot produce primes.
              </div>
            </div>
          </div>
        )}
      </div>

      {/* ── Footer ── */}
      <footer style={{ maxWidth: 1100, margin: "40px auto 0", padding: "16px 0", borderTop: `1px solid ${C.border}`, display: "flex", justifyContent: "space-between", fontSize: 11, color: C.textDim }}>
        <span>ExecMesh × WheelProof Integration Demo — Admissible Residue Torus Engine</span>
        <span>Patent Pending: US 63/923,732 · © 2026 Panagiotis Karmiris</span>
      </footer>
    </div>
  );
}
