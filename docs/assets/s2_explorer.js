/* Session 2 · Part C explorers (QAOA depth and landscape, VQC benchmark, VQE bond breaking).
   Data: window.S2_DATA (docs/assets/s2_data.js). Plotly v3 (titles are {text: ...}). No Python needed. */
(function () {
  "use strict";
  const COL = { navy: "#0F1D26", teal: "#1F7A6E", blue: "#1F5C8B", rust: "#C0632B", red: "#B03A2E", gold: "#D4A017", grey: "#5D6D75", light: "#C9D0D4", violet: "#6A4C93" };
  const CFG = { responsive: true, displaylogo: false, modeBarButtonsToRemove: ["lasso2d", "select2d"] };
  const font = { family: "Segoe UI, system-ui, -apple-system, Roboto, Arial, sans-serif", size: 13, color: "#1d2a31" };
  const base = (extra) => Object.assign({ font, paper_bgcolor: "#fff", plot_bgcolor: "#fff", margin: { l: 64, r: 20, t: 44, b: 56 },
    legend: { orientation: "h", y: -0.22 } }, extra);
  const ax = (title, extra) => Object.assign({ title: { text: title }, gridcolor: "#ECEFEA", zeroline: false, linecolor: "#9aa5ab", showline: true }, extra || {});
  const $ = id => document.getElementById(id);
  const fx = (x, n) => Number(x).toFixed(n);

  // ------------------------------------------------------------------ C1 QAOA
  function qaoa() {
    const A = window.S2_DATA.qaoa;
    const order = A.plans.map((p, i) => i).sort((a, b) => A.plans[a].energy - A.plans[b].energy || A.plans[a].x.localeCompare(A.plans[b].x));
    const best = A.optimum.x;
    const colour = p => p.x === best ? COL.rust : (p.feasible ? COL.teal : COL.light);
    const xs = order.map(i => A.plans[i].x);
    const hover = order.map(i => { const p = A.plans[i]; return `<b>${p.x}</b> · ${p.plan}<br>${p.feasible ? "obeys both rules" : "breaks a rule"} · profit Rs ${p.profit}k<br>QUBO energy ${p.energy}`; });
    function draw() {
      const p = +$("c1-p").value;
      const d = A.depth.find(q => q.p === p);
      const prob = order.map(i => d.probs[i]);
      Plotly.react("c1a", [{ type: "bar", x: xs, y: prob, marker: { color: order.map(i => colour(A.plans[i])) }, customdata: hover,
        hovertemplate: "%{customdata}<br>probability %{y:.4f}<extra></extra>" }],
      base({ title: { text: `p = ${p}: probability of each of the 64 plans (exact simulation), sorted by QUBO energy` }, showlegend: false,
        xaxis: ax("plan bit string x = S1 C1 T1 S2 C2 T2 (lowest energy on the left)", { tickangle: -90, tickfont: { family: "Menlo, monospace", size: 9 }, type: "category", range: [-0.5, 63.5] }),
        yaxis: ax("probability", { range: [0, 0.16] }), margin: { l: 64, r: 20, t: 44, b: 96 },
        shapes: [{ type: "line", xref: "paper", x0: 0, x1: 1, y0: 1 / 64, y1: 1 / 64, line: { color: COL.grey, dash: "dash", width: 1.5 } }],
        annotations: [{ x: 0, y: prob[0], text: "best: Cotton | Tur", showarrow: true, ax: 70, ay: -30, font: { size: 12, color: COL.rust } },
          { xref: "paper", x: 1, y: 1 / 64, yanchor: "bottom", xanchor: "right", text: "random guess 1/64", showarrow: false, font: { size: 11, color: COL.grey } }] }), CFG);
      const pf = d.P_feasible, pb = d.P_opt;
      $("c1-stats").innerHTML = `<b>p = ${p}</b> (circuit depth ${d.depth}): ⟨H<sub>C</sub>⟩ = <b>${fx(d.energy, 3)}</b> · P(best plan) = <b>${fx(pb, 3)}</b>
        (random ${fx(A.random_P_opt, 3)}) · P(plan obeys both rules) = <b>${fx(pf, 3)}</b> (random ${fx(A.random_P_feasible, 3)}) ·
        in ${d.shots} shots the best plan appeared <b>${d.opt_count}</b> times and the best sampled plan was <b>${d.best}</b>.
        Optimised angles: β = [${d.beta.map(v => fx(v, 3)).join(", ")}], γ = [${d.gamma.map(v => fx(v, 3)).join(", ")}] (${d.nfev} evaluations in the best COBYLA run).`;
      Plotly.react("c1d", [
        { type: "scatter", mode: "lines+markers", x: A.depth.map(q => q.p), y: A.depth.map(q => q.P_feasible), name: "P(plan obeys both rules)", line: { color: COL.teal, width: 2.5 }, marker: { size: 9 } },
        { type: "scatter", mode: "lines+markers", x: A.depth.map(q => q.p), y: A.depth.map(q => q.P_opt), name: "P(best plan)", line: { color: COL.rust, width: 2.5 }, marker: { size: 9, symbol: "square" } },
        { type: "scatter", mode: "markers", x: [p, p], y: [pf, pb], marker: { size: 18, color: "rgba(0,0,0,0)", line: { color: COL.navy, width: 2 } }, showlegend: false, hoverinfo: "skip" },
        { type: "scatter", mode: "lines", x: [1, 4], y: [A.random_P_feasible, A.random_P_feasible], line: { color: COL.teal, dash: "dot", width: 1.2 }, name: "random: 6/64" },
        { type: "scatter", mode: "lines", x: [1, 4], y: [A.random_P_opt, A.random_P_opt], line: { color: COL.rust, dash: "dot", width: 1.2 }, name: "random: 1/64" }],
      base({ title: { text: "Deeper circuits: gains flatten after p = 3" }, xaxis: ax("QAOA depth p (layers)", { dtick: 1 }), yaxis: ax("probability", { range: [0, 1] }) }), CFG);
    }
    $("c1-p").addEventListener("input", () => { $("c1-p-val").textContent = $("c1-p").value; draw(); });
    $("c1-p-val").textContent = $("c1-p").value;
    draw();
    // energy landscape of all 64 plans (fixed)
    Plotly.newPlot("c1b", [{ type: "bar", x: xs, y: order.map(i => A.plans[i].energy), marker: { color: order.map(i => colour(A.plans[i])) }, customdata: hover,
      hovertemplate: "%{customdata}<extra></extra>" }],
    base({ title: { text: "All 64 plans and their QUBO energy (A = B = 100): only 6 obey both rules" }, showlegend: false,
      xaxis: ax("plan bit string, sorted by energy", { tickangle: -90, tickfont: { family: "Menlo, monospace", size: 9 }, type: "category" }),
      yaxis: ax("QUBO energy (lower = better)"), margin: { l: 64, r: 20, t: 44, b: 96 } }), CFG);
    // p = 1 landscape, labelled by the parameter actually bound
    const L = A.landscape;
    Plotly.newPlot("c1c", [{ type: "heatmap", x: L.beta, y: L.gamma, z: L.z, colorscale: [[0, "#2d004b"], [0.25, "#8073ac"], [0.5, "#f7f7f7"], [0.75, "#e08214"], [1, "#7f3b08"]],
      colorbar: { title: { text: "⟨H<sub>C</sub>⟩" } }, hovertemplate: "β = %{x:.3f}<br>γ = %{y:.3f}<br>⟨H_C⟩ = %{z:.3f}<extra></extra>" },
    { type: "scatter", mode: "markers", x: [L.min.beta], y: [L.min.gamma], marker: { symbol: "star", size: 18, color: "#fff", line: { color: COL.navy, width: 1.5 } },
      hovertemplate: `grid minimum<br>β = ${fx(L.min.beta, 3)}, γ = ${fx(L.min.gamma, 3)}<br>⟨H_C⟩ = ${fx(L.min.value, 3)}<extra></extra>`, showlegend: false }],
    base({ title: { text: "p = 1 landscape ⟨H<sub>C</sub>⟩(β, γ) on the notebook's 61 × 41 grid" }, xaxis: ax("β (mixer angle)"), yaxis: ax("γ (cost angle)"),
      margin: { l: 64, r: 20, t: 44, b: 56 } }), CFG);
  }

  // ------------------------------------------------------------------ C2 VQC
  function vqc() {
    const B = window.S2_DATA.vqc;
    const models = B.models.slice().sort((a, b) => B.summary[a].mean - B.summary[b].mean);
    const quantum = m => /VQC|Quantum/.test(m);
    const sel = $("c2-seed");
    sel.innerHTML = '<option value="-1">all 5 splits</option>' + B.splits.map((s, i) => `<option value="${i}">split seed ${s.seed}</option>`).join("");
    function draw() {
      const k = +sel.value;
      const traces = [{ type: "scatter", mode: "markers", y: models, x: models.map(m => B.summary[m].mean),
        error_x: { type: "data", array: models.map(m => B.summary[m].sd), color: COL.navy, thickness: 1.6, width: 6 },
        marker: { size: 13, color: models.map(m => quantum(m) ? COL.violet : COL.grey), symbol: "diamond" }, name: "mean ± SD over 5 splits",
        hovertemplate: "%{y}<br>mean %{x:.3f}<extra></extra>" }];
      B.splits.forEach((s, i) => traces.push({ type: "scatter", mode: "markers", y: models, x: models.map(m => s[m]), name: `seed ${s.seed}`, showlegend: false,
        marker: { size: k === i ? 12 : 7, color: k === i ? COL.rust : "rgba(93,109,117,0.35)", line: { width: k === i ? 1 : 0, color: "#fff" } },
        hovertemplate: `split seed ${s.seed}<br>%{y}: %{x:.3f}<extra></extra>` }));
      Plotly.react("c2a", traces, base({ title: { text: "Test accuracy on 120 fields: mean ± SD over 5 random splits (dots = single splits)" }, showlegend: false,
        xaxis: ax("test accuracy", { range: [0.8, 1.0] }), yaxis: ax("", { automargin: true }), margin: { l: 190, r: 20, t: 44, b: 50 } }), CFG);
      let txt;
      if (k < 0) {
        txt = models.slice().reverse().map(m => `${m}: <b>${fx(B.summary[m].mean, 3)} ± ${fx(B.summary[m].sd, 3)}</b>`).join(" · ");
      } else {
        const s = B.splits[k];
        const rank = models.slice().sort((a, b) => s[b] - s[a]);
        txt = `Split seed ${s.seed}, ranked: ` + rank.map(m => `${m} <b>${fx(s[m], 3)}</b>`).join(" · ") +
          `. One split moves the VQC between ${fx(Math.min(...B.splits.map(z => z["VQC (4 qubits, 2 layers)"])), 3)} and ${fx(Math.max(...B.splits.map(z => z["VQC (4 qubits, 2 layers)"])), 3)}: report the spread, not the luckiest split.`;
      }
      $("c2-stats").innerHTML = txt;
    }
    sel.addEventListener("change", draw);
    draw();
    const H = B.history;
    Plotly.newPlot("c2b", [
      { type: "scatter", mode: "lines+markers", x: H.map(h => h.epoch), y: H.map(h => h.test), name: "test accuracy", line: { color: COL.violet, width: 2.5 }, marker: { size: 5 } },
      { type: "scatter", mode: "lines", x: H.map(h => h.epoch), y: H.map(h => h.train), name: "train accuracy", line: { color: COL.teal, width: 1.8, dash: "dot" } },
      { type: "scatter", mode: "lines", x: H.map(h => h.epoch), y: H.map(h => h.loss), name: "loss (MSE, right axis)", yaxis: "y2", line: { color: COL.rust, width: 2 } }],
    base({ title: { text: "VQC training, split seed 0: 30 epochs of Adam" }, xaxis: ax("epoch"), yaxis: ax("accuracy", { range: [0.5, 1] }),
      yaxis2: { title: { text: "loss" }, overlaying: "y", side: "right", showgrid: false, range: [0.5, 0.9] }, margin: { l: 64, r: 64, t: 44, b: 56 } }), CFG);
    const sh = B.shots.filter(s => s.shots !== "exact"), ex = B.shots.find(s => s.shots === "exact");
    Plotly.newPlot("c2c", [
      { type: "scatter", mode: "lines+markers", x: sh.map(s => +s.shots), y: sh.map(s => s.mean), error_y: { type: "data", array: sh.map(s => s.sd), color: COL.navy },
        name: "mean ± SD of 5 repeats", line: { color: COL.violet, width: 2.5 }, marker: { size: 10 } },
      { type: "scatter", mode: "lines", x: [8, 1300], y: [ex.mean, ex.mean], name: "exact expectation (simulator)", line: { color: COL.grey, dash: "dash" } }],
    base({ title: { text: "Same trained VQC, predictions from a finite number of shots" }, xaxis: ax("shots per prediction (log scale)", { type: "log" }),
      yaxis: ax("test accuracy", { range: [0.7, 0.95] }) }), CFG);
  }

  // ------------------------------------------------------------------ C3 VQE
  function vqe() {
    const C = window.S2_DATA.vqe, cv = C.curve;
    const R = cv.map(d => d.R);
    const slider = $("c3-r");
    slider.max = cv.length - 1;
    function draw() {
      const i = +slider.value, d = cv[i];
      $("c3-r-val").textContent = `${fx(d.R, 1)} Å`;
      Plotly.react("c3a", [
        { type: "scatter", mode: "lines", x: R, y: cv.map(d => d.hf), name: "Hartree–Fock (mean field)", line: { color: COL.grey, dash: "dash", width: 2 } },
        { type: "scatter", mode: "lines", x: R, y: cv.map(d => d.exact), name: "exact (diagonalisation)", line: { color: COL.rust, width: 3 } },
        { type: "scatter", mode: "markers", x: R, y: cv.map(d => d.vqe), name: "VQE (1 parameter)", marker: { color: COL.violet, size: 7 } },
        { type: "scatter", mode: "lines", x: [d.R, d.R], y: [d.exact, d.hf], line: { color: COL.navy, width: 3 }, name: "correlation energy here", hoverinfo: "skip" }],
      base({ title: { text: "H₂: stretching the bond" }, xaxis: ax("H–H distance (Å)"), yaxis: ax("energy (Hartree)") }), CFG);
      Plotly.react("c3b", [{ type: "bar", x: R, y: cv.map(d => d.corr_mHa), marker: { color: cv.map((d, j) => j === i ? COL.rust : COL.violet) },
        hovertemplate: "R = %{x:.1f} Å<br>correlation %{y:.1f} mHa<extra></extra>", name: "correlation" },
      { type: "scatter", mode: "lines", x: [R[0], R[R.length - 1]], y: [-1.6, -1.6], line: { color: COL.gold, dash: "dot" }, name: "chemical accuracy 1.6 mHa" }],
      base({ title: { text: "Correlation energy = E<sub>exact</sub> − E<sub>HF</sub>" }, xaxis: ax("H–H distance (Å)"), yaxis: ax("milli-Hartree") }), CFG);
      $("c3-stats").innerHTML = `At <b>${fx(d.R, 1)} Å</b>: Hartree–Fock ${fx(d.hf, 5)} Ha · exact <b>${fx(d.exact, 5)} Ha</b> · VQE ${fx(d.vqe, 5)} Ha ·
        correlation energy <b>${fx(d.corr_mHa, 1)} mHa</b> (${fx(Math.abs(d.corr_mHa) / 1.6, 0)} × chemical accuracy) · VQE error ${d.err_mHa.toExponential(1)} mHa.`;
    }
    slider.addEventListener("input", draw);
    draw();
    const n2 = C.n2;
    Plotly.newPlot("c3c", [
      { type: "scatter", mode: "lines+markers", x: n2.history.map((v, i) => i), y: n2.history, name: "VQE energy", line: { color: COL.violet, width: 2.5 }, marker: { size: 5 } },
      { type: "scatter", mode: "lines", x: [0, n2.history.length - 1], y: [n2.hf, n2.hf], name: "Hartree–Fock", line: { color: COL.grey, dash: "dash" } },
      { type: "scatter", mode: "lines", x: [0, n2.history.length - 1], y: [n2.exact, n2.exact], name: "exact", line: { color: COL.rust, width: 2 } }],
    base({ title: { text: `N₂ at ${n2.R} Å on ${n2.qubits} qubits: ${n2.params} parameters, ${n2.steps} steps` }, xaxis: ax("optimisation step"), yaxis: ax("energy (Hartree)", { tickformat: ".2f" }), margin: { l: 84, r: 20, t: 44, b: 56 } }), CFG);
    const sc = C.scaling;
    const lab = ["H₂", "N₂ (6e, 6 orb.)", "NH₃", "N₂ (full)", "FeMoco model"];
    const off = [[45, 0], [30, -80], [60, 25], [75, -30], [-70, 0]];
    const ann = sc.map((s, i) => ({ x: s.qubits, y: Math.log10(s.memory_bytes), text: lab[i], showarrow: true, arrowhead: 0, arrowcolor: COL.light,
      ax: off[i][0], ay: off[i][1], font: { size: 12 } }));
    Plotly.newPlot("c3d", [{ type: "scatter", mode: "markers", x: sc.map(s => s.qubits), y: sc.map(s => s.memory_bytes), customdata: sc.map(s => s.system),
      marker: { size: 12, color: sc.map(s => s.qubits > 100 ? COL.red : COL.blue) }, hovertemplate: "%{customdata}<br>%{x} qubits<br>%{y:.3g} bytes<extra></extra>" },
    { type: "scatter", mode: "lines", x: [2, 110], y: [16 * 4, 16 * Math.pow(2, 110)], line: { color: COL.light, dash: "dot" }, hoverinfo: "skip" }],
    base({ title: { text: "Memory to store the exact state: 16 × 2ⁿ bytes" }, showlegend: false, annotations: ann, xaxis: ax("qubits n", { range: [0, 118] }),
      yaxis: ax("bytes (log scale)", { type: "log", exponentformat: "power" }) }), CFG);
  }

  function selftest() {
    const out = [];
    const d = window.S2_DATA;
    if (!d || !d.qaoa || d.qaoa.plans.length !== 64) out.push("QAOA data missing");
    if (!d || !d.vqc || d.vqc.splits.length !== 5) out.push("VQC data missing");
    if (!d || !d.vqe || d.vqe.curve.length < 10) out.push("VQE data missing");
    return out;
  }
  window.PAGE_SELFTEST = selftest;

  document.addEventListener("DOMContentLoaded", () => {
    if (!window.S2_DATA || !window.Plotly) return;
    qaoa(); vqc(); vqe();
  });
})();
