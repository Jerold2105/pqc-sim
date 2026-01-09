from __future__ import annotations

import time
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse

from pqcsim.bench.pqc_kem import bench_kem, list_kems

app = FastAPI(title="PQC-Sim Web", version="0.1.0")

INDEX_HTML = r"""
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>PQC-Sim Web</title>
  <style>
    :root{
      --bg:#0b0f19;
      --panel:#0f172a;
      --panel2:#111c33;
      --text:#e5e7eb;
      --muted:#9ca3af;
      --border:rgba(255,255,255,.08);
      --brand:#60a5fa;
      --good:#34d399;
      --warn:#fbbf24;
      --bad:#fb7185;
      --shadow: 0 10px 30px rgba(0,0,0,.35);
      --radius: 18px;
    }
    *{ box-sizing:border-box; }
    body{
      margin:0;
      font-family: system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif;
      color:var(--text);
      background: radial-gradient(1200px 700px at 10% -10%, rgba(96,165,250,.25), transparent 60%),
                  radial-gradient(1000px 700px at 90% 0%, rgba(52,211,153,.18), transparent 55%),
                  var(--bg);
    }
    a{ color: var(--brand); text-decoration:none; }
    .wrap{ max-width: 1100px; margin: 0 auto; padding: 26px 18px 40px; }
    header{
      display:flex; justify-content:space-between; align-items:flex-start; gap:14px; flex-wrap:wrap;
      margin-bottom: 18px;
    }
    .title{
      display:flex; flex-direction:column; gap:6px;
    }
    h1{ margin:0; font-size: 28px; letter-spacing: .2px; }
    .subtitle{ color:var(--muted); line-height:1.3; max-width: 760px; }
    .pillrow{ display:flex; gap:10px; flex-wrap:wrap; justify-content:flex-end; }
    .pill{
      border:1px solid var(--border);
      background: rgba(255,255,255,.04);
      padding: 6px 10px;
      border-radius: 999px;
      font-size: 12px;
      color: var(--muted);
    }
    .pill b{ color: var(--text); font-weight: 650; }
    .grid{
      display:grid;
      grid-template-columns: 1.1fr .9fr;
      gap: 16px;
      align-items: start;
    }
    @media (max-width: 980px){
      .grid{ grid-template-columns: 1fr; }
    }
    .card{
      background: linear-gradient(180deg, rgba(255,255,255,.04), rgba(255,255,255,.02));
      border:1px solid var(--border);
      border-radius: var(--radius);
      box-shadow: var(--shadow);
      overflow:hidden;
    }
    .card .hd{
      padding: 16px 16px 12px;
      border-bottom:1px solid var(--border);
      display:flex;
      justify-content:space-between;
      align-items:center;
      gap:12px;
      flex-wrap:wrap;
    }
    .card .hd .left{ display:flex; flex-direction:column; gap:4px; }
    .card .hd .t{ font-weight: 700; }
    .card .hd .d{ color:var(--muted); font-size: 13px; }
    .card .bd{ padding: 16px; }

    .controls{
      display:grid;
      grid-template-columns: 1fr 1fr;
      gap: 12px;
    }
    .controls .row{ display:flex; gap:10px; align-items:center; flex-wrap:wrap; }
    .label{ font-size: 12px; color: var(--muted); margin-bottom: 6px; }
    input, select, button{ font: inherit; }
    input[type="text"], input[type="number"]{
      width:100%;
      padding: 10px 12px;
      border-radius: 12px;
      border:1px solid var(--border);
      background: rgba(0,0,0,.25);
      color: var(--text);
      outline:none;
    }
    input[type="number"]{ width: 120px; }
    select{
      width: 100%;
      min-height: 290px;
      padding: 10px;
      border-radius: 14px;
      border:1px solid var(--border);
      background: rgba(0,0,0,.25);
      color: var(--text);
      outline:none;
    }
    .btn{
      display:inline-flex; align-items:center; justify-content:center; gap:10px;
      padding: 10px 12px;
      border-radius: 14px;
      border:1px solid var(--border);
      background: rgba(255,255,255,.06);
      color: var(--text);
      cursor:pointer;
      transition: transform .05s ease, background .15s ease;
      user-select:none;
    }
    .btn:hover{ background: rgba(255,255,255,.10); }
    .btn:active{ transform: translateY(1px); }
    .btn.primary{
      background: linear-gradient(180deg, rgba(96,165,250,.95), rgba(59,130,246,.85));
      border-color: rgba(96,165,250,.35);
      color: #0b1020;
      font-weight: 750;
    }
    .btn.primary:hover{ filter: brightness(1.03); }
    .btn:disabled{ opacity:.55; cursor:not-allowed; }
    .btn.small{ padding: 8px 10px; border-radius: 12px; font-size: 13px; }

    .filters{ display:flex; gap:8px; flex-wrap:wrap; }
    .chip{
      padding: 7px 10px;
      border-radius: 999px;
      border:1px solid var(--border);
      background: rgba(0,0,0,.18);
      color: var(--muted);
      font-size: 13px;
      cursor:pointer;
    }
    .chip.active{
      color: var(--text);
      border-color: rgba(96,165,250,.45);
      background: rgba(96,165,250,.14);
    }

    .status{
      margin-top: 10px;
      padding: 10px 12px;
      border-radius: 14px;
      border:1px solid var(--border);
      background: rgba(0,0,0,.18);
      display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;
      color: var(--muted);
      font-size: 13px;
    }
    .status .ok{ color: var(--good); }
    .status .err{ color: var(--bad); }
    .mono{ font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }

    .results{ margin-top: 14px; display:flex; flex-direction:column; gap: 14px; }
    .rblock{
      border:1px solid var(--border);
      background: rgba(0,0,0,.16);
      border-radius: 16px;
      overflow:hidden;
    }
    .rblock .top{
      padding: 12px 14px;
      border-bottom:1px solid var(--border);
      display:flex; justify-content:space-between; align-items:center; gap:10px; flex-wrap:wrap;
    }
    .rblock .alg{ font-weight: 800; letter-spacing: .2px; }
    .rblock .sizes{ color: var(--muted); font-size: 13px; }
    table{
      width:100%;
      border-collapse: collapse;
    }
    th, td{
      padding: 10px 12px;
      border-bottom:1px solid rgba(255,255,255,.06);
      text-align:right;
      font-size: 13px;
    }
    th{ color: var(--muted); font-weight: 650; }
    th:first-child, td:first-child{ text-align:left; }
    .muted{ color: var(--muted); }
    .chart{
      margin-top: 10px;
      display:grid;
      gap: 10px;
    }
    .barrow{
      display:grid;
      grid-template-columns: 170px 1fr 64px;
      gap: 10px;
      align-items:center;
    }
    .bar{
      height: 10px;
      border-radius: 999px;
      background: rgba(255,255,255,.08);
      overflow:hidden;
      border:1px solid rgba(255,255,255,.06);
    }
    .bar > i{
      display:block;
      height:100%;
      width: 0%;
      background: linear-gradient(90deg, rgba(96,165,250,.95), rgba(52,211,153,.95));
    }
    .hint{ font-size: 12px; color: var(--muted); margin-top: 6px; }
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div class="title">
        <h1>PQC-Sim Web</h1>
        <div class="subtitle">
          Local-only dashboard for running <b>liboqs</b> KEM benchmarks (Kyber / ML-KEM / NTRU / Frodo / McEliece).
          Results are computed on your machine and exportable as JSON.
        </div>
      </div>
      <div class="pillrow">
        <div class="pill"><b id="kemCount">…</b> KEMs</div>
        <div class="pill">Output: <span class="mono">JSON</span></div>
        <div class="pill">Metrics: mean / median / p95 / stdev</div>
      </div>
    </header>

    <div class="grid">
      <!-- LEFT: Selection -->
      <div class="card">
        <div class="hd">
          <div class="left">
            <div class="t">Select algorithms</div>
            <div class="d">Search + filter, then multi-select (Ctrl/Shift) to compare.</div>
          </div>
          <div class="filters" id="filters">
            <div class="chip active" data-filter="all">All</div>
            <div class="chip" data-filter="kyber">Kyber</div>
            <div class="chip" data-filter="mlkem">ML-KEM</div>
            <div class="chip" data-filter="ntru">NTRU</div>
            <div class="chip" data-filter="mceliece">McEliece</div>
            <div class="chip" data-filter="frodo">Frodo</div>
          </div>
        </div>

        <div class="bd">
          <div class="controls">
            <div>
              <div class="label">Search</div>
              <input id="search" type="text" placeholder="Type to filter (e.g., Kyber, ML-KEM-512, FrodoKEM)…" />
            </div>

            <div>
              <div class="label">Quick actions</div>
              <div class="row">
                <button class="btn small" id="selectRecommended">Select recommended</button>
                <button class="btn small" id="clearSelection">Clear</button>
              </div>
              <div class="hint">Recommended selects Kyber + ML-KEM only.</div>
            </div>
          </div>

          <div style="height:12px"></div>

          <select id="kems" multiple></select>

          <div class="status" style="margin-top:12px">
            <div id="statusText">Loading…</div>
            <div id="statusRight" class="mono">—</div>
          </div>
          <div id="error" class="status" style="display:none; border-color: rgba(251,113,133,.35);">
            <div class="err" id="errorText"></div>
          </div>
        </div>
      </div>

      <!-- RIGHT: Run controls -->
      <div class="card">
        <div class="hd">
          <div class="left">
            <div class="t">Run benchmark</div>
            <div class="d">Tune iterations + warmup for stability, then export results.</div>
          </div>
        </div>
        <div class="bd">
          <div class="row" style="gap:12px">
            <div>
              <div class="label">Iterations</div>
              <input id="iterations" type="number" min="1" value="50" />
            </div>
            <div>
              <div class="label">Warmup</div>
              <input id="warmup" type="number" min="0" value="5" />
            </div>
          </div>

          <div style="height:14px"></div>

          <div class="row">
            <button class="btn primary" id="runBtn">Run</button>
            <button class="btn" id="downloadBtn" disabled>Download JSON</button>
          </div>

          <div class="hint" style="margin-top:10px">
            Tip: Use <span class="mono">n=200</span> for more stable p95; start with <span class="mono">n=50</span> for quick comparisons.
          </div>

          <div class="results" id="results"></div>
        </div>
      </div>
    </div>
  </div>

<script>
const kemsEl = document.getElementById("kems");
const resultsEl = document.getElementById("results");
const runBtn = document.getElementById("runBtn");
const downloadBtn = document.getElementById("downloadBtn");
const kemCountEl = document.getElementById("kemCount");
const statusText = document.getElementById("statusText");
const statusRight = document.getElementById("statusRight");
const errorBox = document.getElementById("error");
const errorText = document.getElementById("errorText");
const searchEl = document.getElementById("search");
const filtersEl = document.getElementById("filters");
const selectRecommendedBtn = document.getElementById("selectRecommended");
const clearSelectionBtn = document.getElementById("clearSelection");

let allKems = [];
let activeFilter = "all";
let lastJson = null;

function showError(msg){
  if(!msg){
    errorBox.style.display = "none";
    errorText.textContent = "";
    return;
  }
  errorBox.style.display = "flex";
  errorText.textContent = msg;
}

function setStatus(left, right){
  statusText.textContent = left || "";
  statusRight.textContent = right || "";
}

function selectedKems(){
  return Array.from(kemsEl.selectedOptions).map(o => o.value);
}

function matchesFilter(k){
  const s = k.toLowerCase();
  if(activeFilter === "all") return true;
  if(activeFilter === "kyber") return s.startsWith("kyber");
  if(activeFilter === "mlkem") return s.startsWith("ml-kem");
  if(activeFilter === "ntru") return s.startsWith("ntru");
  if(activeFilter === "mceliece") return s.startsWith("classic-mceliece");
  if(activeFilter === "frodo") return s.startsWith("frodokem");
  return true;
}

function matchesSearch(k){
  const q = (searchEl.value || "").trim().toLowerCase();
  if(!q) return true;
  return k.toLowerCase().includes(q);
}

function renderKemOptions(){
  const prev = new Set(selectedKems());
  kemsEl.innerHTML = "";
  const visible = allKems.filter(k => matchesFilter(k) && matchesSearch(k));
  for(const k of visible){
    const opt = document.createElement("option");
    opt.value = k;
    opt.textContent = k;
    if(prev.has(k)) opt.selected = true;
    kemsEl.appendChild(opt);
  }
  setStatus("Ready.", `${visible.length}/${allKems.length} shown`);
}

function selectRecommended(){
  const want = new Set(allKems.filter(k => k.startsWith("Kyber") || k.startsWith("ML-KEM")));
  for(const opt of kemsEl.options){
    opt.selected = want.has(opt.value);
  }
}

function clearSelection(){
  for(const opt of kemsEl.options) opt.selected = false;
}

function ms(x){ return Number(x).toFixed(3); }

function makeMiniChart(r){
  const meds = [
    ["keygen", r.keygen.median_ms],
    ["encap", r.encap.median_ms],
    ["decap", r.decap.median_ms],
  ];
  const maxv = Math.max(...meds.map(x => x[1]), 0.0001);
  const bars = meds.map(([name, v]) => {
    const pct = Math.min(100, (v / maxv) * 100);
    return `
      <div class="barrow">
        <div class="mono muted">${name}</div>
        <div class="bar"><i style="width:${pct}%"></i></div>
        <div class="mono">${ms(v)}</div>
      </div>`;
  }).join("");

  return `
    <div class="chart">
      <div class="muted" style="font-size:12px">Median latency (relative scale)</div>
      ${bars}
    </div>
  `;
}

function makeTable(r){
  const rows = ["keygen","encap","decap"].map(m => {
    const x = r[m];
    return `
      <tr>
        <td class="mono">${m}</td>
        <td>${ms(x.mean_ms)}</td>
        <td>${ms(x.median_ms)}</td>
        <td>${ms(x.p95_ms)}</td>
        <td>${ms(x.stdev_ms)}</td>
      </tr>`;
  }).join("");

  const s = r.sizes;
  return `
  <div class="rblock">
    <div class="top">
      <div>
        <div class="alg">${r.algorithm}</div>
        <div class="sizes">Sizes: pk=${s.public_key_bytes}B, ct=${s.ciphertext_bytes}B, ss=${s.shared_secret_bytes}B</div>
      </div>
      <div class="pill mono">p95 decap: ${ms(r.decap.p95_ms)} ms</div>
    </div>
    <div style="padding: 10px 12px;">
      <table>
        <thead>
          <tr>
            <th>Metric</th><th>Mean</th><th>Median</th><th>P95</th><th>StdDev</th>
          </tr>
        </thead>
        <tbody>${rows}</tbody>
      </table>
      ${makeMiniChart(r)}
    </div>
  </div>`;
}

async function loadKems(){
  setStatus("Loading KEMs…", "");
  showError("");
  const res = await fetch("/api/kems");
  if(!res.ok) throw new Error("Failed to load KEM list.");
  const data = await res.json();
  allKems = data.kems || [];
  kemCountEl.textContent = String(allKems.length);
  renderKemOptions();
  selectRecommended();
}

async function runBench(){
  const algs = selectedKems();
  const iterations = parseInt(document.getElementById("iterations").value || "50", 10);
  const warmup = parseInt(document.getElementById("warmup").value || "5", 10);

  if(!algs.length){ showError("Select at least one algorithm."); return; }
  if(iterations < 1){ showError("Iterations must be >= 1."); return; }
  if(warmup < 0){ showError("Warmup must be >= 0."); return; }

  showError("");
  resultsEl.innerHTML = "";
  downloadBtn.disabled = true;
  lastJson = null;

  runBtn.disabled = true;
  const started = performance.now();
  setStatus("Running…", `${algs.length} alg(s)`);

  const res = await fetch("/api/run-kem", {
    method:"POST",
    headers:{ "Content-Type":"application/json" },
    body: JSON.stringify({ algs, iterations, warmup })
  });

  runBtn.disabled = false;

  if(!res.ok){
    const txt = await res.text();
    showError("Benchmark failed: " + txt);
    setStatus("Failed.", "");
    return;
  }

  const data = await res.json();
  lastJson = data;

  const took = ((performance.now() - started)/1000).toFixed(2);
  setStatus("Done.", `${took}s`);

  const blocks = (data.kems || []).map(makeTable).join("");
  resultsEl.innerHTML = blocks;
  downloadBtn.disabled = false;
}

downloadBtn.addEventListener("click", () => {
  if(!lastJson) return;
  const blob = new Blob([JSON.stringify(lastJson, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "results_web.json";
  a.click();
  URL.revokeObjectURL(url);
});

runBtn.addEventListener("click", runBench);
searchEl.addEventListener("input", renderKemOptions);

filtersEl.addEventListener("click", (e) => {
  const chip = e.target.closest(".chip");
  if(!chip) return;
  activeFilter = chip.dataset.filter || "all";
  for(const c of filtersEl.querySelectorAll(".chip")){
    c.classList.toggle("active", c.dataset.filter === activeFilter);
  }
  renderKemOptions();
});

selectRecommendedBtn.addEventListener("click", () => selectRecommended());
clearSelectionBtn.addEventListener("click", () => clearSelection());

loadKems().catch(err => {
  showError(err.message || String(err));
  setStatus("Failed to load.", "");
});
</script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return INDEX_HTML

@app.get("/api/kems")
def api_kems() -> Dict[str, Any]:
    kems = sorted(list_kems())
    return {"kems": kems}

@app.post("/api/run-kem")
def api_run_kem(payload: Dict[str, Any]) -> JSONResponse:
    algs: List[str] = payload.get("algs") or []
    iterations: int = int(payload.get("iterations") or 50)
    warmup: int = int(payload.get("warmup") or 5)

    if not algs:
        raise HTTPException(status_code=400, detail="No algorithms provided.")
    if iterations < 1 or iterations > 5000:
        raise HTTPException(status_code=400, detail="iterations must be between 1 and 5000.")
    if warmup < 0 or warmup > 1000:
        raise HTTPException(status_code=400, detail="warmup must be between 0 and 1000.")

    enabled = set(list_kems())
    for a in algs:
        if a not in enabled:
            raise HTTPException(status_code=400, detail=f"Algorithm not enabled: {a}")

    started = time.time()
    results = [bench_kem(a, iterations=iterations, warmup=warmup) for a in algs]
    return JSONResponse(
        {
            "kems": results,
            "meta": {
                "iterations": iterations,
                "warmup": warmup,
                "requested_algs": algs,
                "elapsed_seconds": round(time.time() - started, 4),
            },
        }
    )
