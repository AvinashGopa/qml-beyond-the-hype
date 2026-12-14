/* Session 1 · Building blocks: page helpers, Part A charts and Part C explorers (no Python needed).
   window.S1_DATA (docs/assets/s1_data.js) is written by scripts/s1_make_data.py from the executed notebooks and the
   speaker's results. C1 and C2 compute quantum states exactly here; window.PAGE_SELFTEST checks them against NumPy. */
(function () {
  "use strict";
  const CFG = { responsive: true, displaylogo: false, modeBarButtonsToRemove: ["lasso2d", "select2d"] };
  const BASE = { margin: { l: 64, r: 20, t: 40, b: 52 }, font: { family: "Segoe UI, system-ui, sans-serif", size: 12 },
    paper_bgcolor: "#fff", plot_bgcolor: "#fff", hovermode: "closest" };
  const C = { navy: "#0F1D26", blue: "#1F5C8B", rust: "#C0632B", teal: "#1F7A6E", grey: "#8a979e", red: "#B03A2E", purple: "#6A4C93", gold: "#D4A017", lime: "#8DB32A" };
  const $ = id => document.getElementById(id);
  const D = () => window.S1_DATA || {};
  const lay = (extra) => Object.assign({}, BASE, extra);
  const T = text => ({ text });
  const plot = (id, data, layout) => { if ($(id) && window.Plotly) Plotly.newPlot(id, data, layout, CFG); };

  // ---------------------------------------------------------------- page helpers: Hindi subtitle, navigation, maths
  function pageHelpers() {
    const sub = $("s1-hisub"), h1 = document.querySelector("header.hero h1");
    if (sub && h1 && !document.querySelector(".hero .hi-sub")) {
      const d = document.createElement("div"); d.className = "hi-sub"; d.innerHTML = sub.innerHTML; h1.insertAdjacentElement("afterend", d);
    }
    const side = document.querySelector("nav#side");
    if (side && !side.querySelector('a[href="story.html"]')) {
      const home = [...side.querySelectorAll("a")].find(a => a.getAttribute("href") === "index.html" && !a.classList.contains("brand"));
      const links = [["story.html", "The story"], ["basics.html", "Session 1 · Building blocks"], ["handson.html", "Session 2 · QML in practice"], ["cases.html", "Case studies"]];
      let after = home;
      if (after) links.forEach(([href, txt]) => { const a = document.createElement("a"); a.href = href; a.textContent = txt; after.insertAdjacentElement("afterend", a); after = a; });
    }
    if (window.renderMathInElement) {
      window.renderMathInElement(document.body, {
        delimiters: [{ left: "$$", right: "$$", display: true }, { left: "\\[", right: "\\]", display: true },
          { left: "\\(", right: "\\)", display: false }, { left: "$", right: "$", display: false }],
        ignoredClasses: ["cell", "CodeMirror", "flow-widget", "fw-panel"], throwOnError: false });
    }
  }

  // ---------------------------------------------------------------- Part A charts
  function theoryCharts() {
    const sh = D().shots || [];
    if (sh.length) {
      const n = sh.map(r => r.shots);
      plot("th-shots", [
        { x: n, y: sh.map(r => r.se_formula), mode: "lines", name: "formula √(p(1−p)/n)", line: { color: C.grey, width: 2 } },
        { x: n, y: sh.map(r => r.sd_speaker_qiskit), mode: "markers", name: "speaker's Qiskit run", marker: { symbol: "square-open", size: 10, color: C.rust } },
        { x: n, y: sh.map(r => r.sd_ours), mode: "markers", name: "our NumPy simulator", marker: { size: 8, color: C.blue } }],
        lay({ title: T("Spread of 40 estimates of p = 0.3"), xaxis: { type: "log", title: T("shots n") },
          yaxis: { type: "log", title: T("SD of the estimate") }, legend: { x: 0.45, y: 0.98 } }));
    }
    const hb = D().hb || {}, ours = D().summary || [];
    const rows = [["Logistic regression", "Logistic regression", "Logistic regression"], ["SVM (RBF kernel)", "SVM (RBF kernel)", "RBF-SVM"],
      ["Random forest", "Random forest", "Random forest"], ["VQC (4 qubits, 2 layers)", "VQC (NumPy, 4 qubits)", "VQC"],
      ["VQC without entanglement", "VQC without CNOTs", "VQC, no entanglement"], ["Quantum-kernel SVM", null, "Quantum-kernel SVM"]];
    if (Object.keys(hb).length) {
      const o = Object.fromEntries(ours.map(r => [r.index, r]));
      const lab = rows.map(r => r[2]).reverse();
      const hbm = rows.map(r => hb[r[0]] ? hb[r[0]].mean : null).reverse(), hbs = rows.map(r => hb[r[0]] ? hb[r[0]].sd : null).reverse();
      const om = rows.map(r => r[1] && o[r[1]] ? o[r[1]].mean : null).reverse(), os = rows.map(r => r[1] && o[r[1]] ? o[r[1]].sd : null).reverse();
      plot("th-compare", [
        { type: "bar", orientation: "h", y: lab, x: hbm, name: "Hands-on B (PennyLane)", marker: { color: C.teal }, error_x: { type: "data", array: hbs, color: C.navy, thickness: 1 } },
        { type: "bar", orientation: "h", y: lab, x: om, name: "this page (NumPy, Notebook 2)", marker: { color: C.rust }, error_x: { type: "data", array: os, color: C.navy, thickness: 1 } }],
        lay({ title: T("Rice vs jute: test accuracy, mean ± SD over 5 splits"), barmode: "group", margin: { l: 150, r: 20, t: 40, b: 50 },
          xaxis: { range: [0.6, 1.0], title: T("test accuracy") }, legend: { orientation: "h", y: -0.2 } }));
    }
  }

  // ---------------------------------------------------------------- C1 Bloch sphere and shots
  const deg = Math.PI / 180;
  const VIEW = { a: 30 * deg, e: 20 * deg };
  function proj(x, y, z) {
    const u = -x * Math.sin(VIEW.a) + y * Math.cos(VIEW.a);
    const v = z * Math.cos(VIEW.e) - (x * Math.cos(VIEW.a) + y * Math.sin(VIEW.a)) * Math.sin(VIEW.e);
    return [170 + 125 * u, 170 - 125 * v, x * Math.cos(VIEW.a) + y * Math.sin(VIEW.a)];
  }
  function blochSVG(th, ph) {
    const svg = $("bl-svg"); if (!svg) return;
    const pts = (f, n) => Array.from({ length: n + 1 }, (_, i) => f(2 * Math.PI * i / n));
    const path = (arr, front) => {
      let d = "", on = false;
      arr.forEach(p => { const keep = front === null || (p[2] >= 0) === front; if (keep) { d += (on ? "L" : "M") + p[0].toFixed(1) + "," + p[1].toFixed(1); on = true; } else on = false; });
      return d;
    };
    const eq = pts(t => proj(Math.cos(t), Math.sin(t), 0), 120), mer = pts(t => proj(Math.sin(t), 0, Math.cos(t)), 120);
    const s = [Math.sin(th) * Math.cos(ph), Math.sin(th) * Math.sin(ph), Math.cos(th)], P = proj(...s), O = proj(0, 0, 0);
    const foot = proj(s[0], s[1], 0);
    const ax = (x, y, z, lab, dx, dy) => { const a = proj(x, y, z), b = proj(-x, -y, -z);
      return `<line x1="${b[0]}" y1="${b[1]}" x2="${a[0]}" y2="${a[1]}" stroke="#c3ccd0" stroke-width="1"/><text x="${a[0] + dx}" y="${a[1] + dy}" font-size="13" fill="#5D6D75">${lab}</text>`; };
    svg.innerHTML = `<circle cx="170" cy="170" r="125" fill="#fafbf7" stroke="#8a979e" stroke-width="1.2"/>
      <path d="${path(eq, false)}" fill="none" stroke="#b7c0c4" stroke-dasharray="4 4"/><path d="${path(eq, true)}" fill="none" stroke="#8a979e"/>
      <path d="${path(mer, false)}" fill="none" stroke="#d5dbde" stroke-dasharray="3 4"/><path d="${path(mer, true)}" fill="none" stroke="#c3ccd0"/>
      ${ax(1.15, 0, 0, "x", -14, 14)}${ax(0, 1.15, 0, "y", 6, 4)}${ax(0, 0, 1.12, "", 0, 0)}
      <text x="178" y="30" font-size="15" fill="#0F1D26">|0⟩</text><text x="178" y="322" font-size="15" fill="#0F1D26">|1⟩</text>
      <line x1="${P[0]}" y1="${P[1]}" x2="${foot[0]}" y2="${foot[1]}" stroke="#D4A017" stroke-dasharray="3 3"/>
      <line x1="${O[0]}" y1="${O[1]}" x2="${P[0]}" y2="${P[1]}" stroke="#C0632B" stroke-width="3.5"/>
      <circle cx="${P[0]}" cy="${P[1]}" r="6.5" fill="#C0632B"/><circle cx="170" cy="170" r="2.5" fill="#0F1D26"/>`;
  }
  const blochState = () => ({ th: +$("bl-theta").value * deg, ph: +$("bl-phi").value * deg });
  const p1Of = th => Math.sin(th / 2) ** 2;
  const fmtC = (re, im) => `${re >= 0 ? "+" : "−"}${Math.abs(re).toFixed(4)} ${im >= 0 ? "+" : "−"} ${Math.abs(im).toFixed(4)}i`;
  let shotsLog = [];
  function blochUpdate() {
    const { th, ph } = blochState();
    $("bl-theta-v").textContent = (+$("bl-theta").value).toFixed(1); $("bl-phi-v").textContent = $("bl-phi").value;
    blochSVG(th, ph);
    const a = Math.cos(th / 2), b = Math.sin(th / 2), p = p1Of(th);
    $("bl-read").innerHTML = `α = ${fmtC(a, 0)} &nbsp; β = ${fmtC(b * Math.cos(ph), b * Math.sin(ph))}<br>` +
      `P(0) = cos²(θ/2) = <b>${(1 - p).toFixed(4)}</b> &nbsp; P(1) = sin²(θ/2) = <b>${p.toFixed(4)}</b> &nbsp; ⟨Z⟩ = cos θ = ${Math.cos(th).toFixed(4)}`;
    shotsLog = []; shotsPlots();
  }
  function drawShots() {
    const p = p1Of(blochState().th), n = +$("bl-n").value;
    let k = 0; for (let i = 0; i < n; i++) if (Math.random() < p) k++;
    shotsLog.push({ n, k });
    const se = Math.sqrt(p * (1 - p) / n);
    $("bl-stats").innerHTML = `Last press: ${n} shots, ${k} ones → p̂ = <b>${(k / n).toFixed(4)}</b> (true ${p.toFixed(4)}, SE = ${se.toFixed(4)}). ` +
      `Estimates drawn so far: ${shotsLog.length}.`;
    shotsPlots();
  }
  function shotsPlots() {
    const p = p1Of(blochState().th), last = shotsLog[shotsLog.length - 1];
    plot("c1a", [{ type: "bar", x: ["0", "1"], y: last ? [last.n - last.k, last.k] : [0, 0], marker: { color: [C.blue, C.rust] },
      text: last ? [String(last.n - last.k), String(last.k)] : [], textposition: "outside" }],
      lay({ title: T(last ? `Counts of the last ${last.n} shots` : "Press “Draw shots”"), yaxis: { title: T("counts"), rangemode: "tozero", range: last ? null : [0, 100] }, xaxis: { title: T("outcome"), type: "category" } }));
    const ns = Array.from({ length: 61 }, (_, i) => Math.pow(10, 1 + 3 * i / 60));
    const band = s => ns.map(n => p + s * 1.96 * Math.sqrt(p * (1 - p) / n));
    plot("c1b", [
      { x: ns, y: band(1), mode: "lines", line: { color: C.gold, width: 1 }, name: "p ± 1.96 SE", hoverinfo: "skip" },
      { x: ns, y: band(-1), mode: "lines", line: { color: C.gold, width: 1 }, fill: "tonexty", fillcolor: "rgba(212,160,23,0.15)", showlegend: false, hoverinfo: "skip" },
      { x: [10, 10000], y: [p, p], mode: "lines", line: { color: C.navy, width: 1.5 }, name: "true P(1)" },
      { x: shotsLog.map(r => r.n * (0.93 + 0.14 * Math.random())), y: shotsLog.map(r => r.k / r.n), mode: "markers", marker: { color: C.blue, size: 7 }, name: "your estimates" }],
      lay({ title: T("Every estimate drawn so far"), xaxis: { type: "log", title: T("shots per estimate (log scale)") },
        yaxis: { title: T("estimate of P(1)"), range: [Math.max(-0.05, p - 0.5), Math.min(1.05, p + 0.5)] }, legend: { orientation: "h", y: -0.25 } }));
  }

  // ---------------------------------------------------------------- C2 two-qubit circuit builder (exact)
  const GATES = { "": "(none)", "H0": "H on q0", "H1": "H on q1", "X0": "X on q0", "X1": "X on q1", "RY0": "RY(θ) on q0", "RY1": "RY(θ) on q1",
    "RZ0": "RZ(φ) on q0", "RZ1": "RZ(φ) on q1", "CX01": "CNOT q0→q1", "CX10": "CNOT q1→q0", "CZ": "CZ" };
  function apply1(st, q, m) {             // m = [[re,im] x4] for [[m00, m01], [m10, m11]]; qubit 0 = left bit
    const bit = 1 << (1 - q), re = st.re.slice(), im = st.im.slice();
    for (let i = 0; i < 4; i++) {
      if (i & bit) continue;
      const j = i | bit, a = [st.re[i], st.im[i]], b = [st.re[j], st.im[j]];
      const mul = (x, y) => [x[0] * y[0] - x[1] * y[1], x[0] * y[1] + x[1] * y[0]];
      const r0 = [mul(m[0], a)[0] + mul(m[1], b)[0], mul(m[0], a)[1] + mul(m[1], b)[1]];
      const r1 = [mul(m[2], a)[0] + mul(m[3], b)[0], mul(m[2], a)[1] + mul(m[3], b)[1]];
      re[i] = r0[0]; im[i] = r0[1]; re[j] = r1[0]; im[j] = r1[1];
    }
    return { re, im };
  }
  function applyGate(st, g, ang) {
    const s2 = Math.SQRT1_2;
    if (g === "H0" || g === "H1") return apply1(st, +g[1], [[s2, 0], [s2, 0], [s2, 0], [-s2, 0]]);
    if (g === "X0" || g === "X1") return apply1(st, +g[1], [[0, 0], [1, 0], [1, 0], [0, 0]]);
    if (g === "RY0" || g === "RY1") { const c = Math.cos(ang / 2), s = Math.sin(ang / 2); return apply1(st, +g[2], [[c, 0], [-s, 0], [s, 0], [c, 0]]); }
    if (g === "RZ0" || g === "RZ1") { const c = Math.cos(ang / 2), s = Math.sin(ang / 2); return apply1(st, +g[2], [[c, -s], [0, 0], [0, 0], [c, s]]); }
    if (g === "CX01" || g === "CX10") {
      const c = +g[2], t = +g[3], re = st.re.slice(), im = st.im.slice();
      for (let i = 0; i < 4; i++) if ((i >> (1 - c)) & 1) { const j = i ^ (1 << (1 - t)); re[i] = st.re[j]; im[i] = st.im[j]; }
      return { re, im };
    }
    if (g === "CZ") { const re = st.re.slice(), im = st.im.slice(); re[3] = -re[3]; im[3] = -im[3]; return { re, im }; }
    return st;
  }
  function simulate(ops) {
    let st = { re: [1, 0, 0, 0], im: [0, 0, 0, 0] };
    ops.forEach(([g, a]) => { st = applyGate(st, g, a); });
    return st;
  }
  const NSLOT = 6;
  function cbOps() {
    return Array.from({ length: NSLOT }, (_, i) => [$("cb-g" + i).value, +$("cb-a" + i).value * deg]).filter(o => o[0]);
  }
  function cbBuild() {
    const host = $("cb-slots"); if (!host) return;
    host.innerHTML = Array.from({ length: NSLOT }, (_, i) => `<div class="cb-slot">step ${i + 1}<select id="cb-g${i}" aria-label="gate ${i + 1}">` +
      Object.entries(GATES).map(([v, t]) => `<option value="${v}">${t}</option>`).join("") +
      `</select><span id="cb-al${i}">angle <span id="cb-av${i}">90</span>°</span><input id="cb-a${i}" type="range" min="0" max="360" step="1" value="90" aria-label="angle ${i + 1}"></div>`).join("");
    for (let i = 0; i < NSLOT; i++) { $("cb-g" + i).addEventListener("change", cbUpdate); $("cb-a" + i).addEventListener("input", cbUpdate); }
  }
  const PRESETS = { super: [["H0", 90]], interf: [["H0", 90], ["H0", 90]], phase: [["H0", 90], ["RZ0", 180], ["H0", 90]],
    bell: [["H0", 90], ["CX01", 90]], bell2: [["H0", 90], ["X1", 90], ["CX01", 90]], clear: [] };
  function cbPreset(name) {
    const p = PRESETS[name] || [];
    for (let i = 0; i < NSLOT; i++) { $("cb-g" + i).value = p[i] ? p[i][0] : ""; $("cb-a" + i).value = p[i] ? p[i][1] : 90; }
    $("cb-counts").textContent = ""; cbUpdate();
  }
  function cbDiagram(ops) {
    const svg = $("cb-svg"); if (!svg) return;
    const y = [50, 110], x0 = 90, dx = 125;
    let s = `<text x="16" y="${y[0] + 5}" font-size="15">q0 |0⟩</text><text x="16" y="${y[1] + 5}" font-size="15">q1 |0⟩</text>` +
      y.map(v => `<line x1="80" y1="${v}" x2="860" y2="${v}" stroke="#8a979e" stroke-width="1.5"/>`).join("");
    ops.forEach(([g, a], i) => {
      const x = x0 + dx * i + 30;
      if (g.startsWith("CX")) {
        const c = +g[2], t = +g[3];
        s += `<line x1="${x}" y1="${y[c]}" x2="${x}" y2="${y[t]}" stroke="#0F1D26" stroke-width="1.5"/><circle cx="${x}" cy="${y[c]}" r="6" fill="#0F1D26"/>` +
          `<circle cx="${x}" cy="${y[t]}" r="13" fill="#fff" stroke="#0F1D26" stroke-width="1.5"/><line x1="${x - 13}" y1="${y[t]}" x2="${x + 13}" y2="${y[t]}" stroke="#0F1D26" stroke-width="1.5"/><line x1="${x}" y1="${y[t] - 13}" x2="${x}" y2="${y[t] + 13}" stroke="#0F1D26" stroke-width="1.5"/>`;
      } else if (g === "CZ") {
        s += `<line x1="${x}" y1="${y[0]}" x2="${x}" y2="${y[1]}" stroke="#0F1D26" stroke-width="1.5"/><circle cx="${x}" cy="${y[0]}" r="6" fill="#0F1D26"/><circle cx="${x}" cy="${y[1]}" r="6" fill="#0F1D26"/>`;
      } else {
        const q = +g[g.length - 1], name = g.slice(0, -1), lab = name === "RY" || name === "RZ" ? `${name}(${Math.round(a / deg)}°)` : name;
        const w = lab.length > 2 ? 86 : 34;
        s += `<rect x="${x - w / 2}" y="${y[q] - 17}" width="${w}" height="34" rx="4" fill="#E8F1F8" stroke="#1F5C8B" stroke-width="1.5"/><text x="${x}" y="${y[q] + 5}" font-size="14" text-anchor="middle">${lab}</text>`;
      }
    });
    s += y.map(v => `<rect x="860" y="${v - 15}" width="30" height="30" rx="3" fill="#fff" stroke="#0F1D26"/><path d="M866,${v + 7} Q875,${v - 8} 884,${v + 7}" fill="none" stroke="#0F1D26"/>`).join("");
    svg.innerHTML = s;
  }
  let cbState = null;
  function cbUpdate() {
    for (let i = 0; i < NSLOT; i++) {
      const g = $("cb-g" + i).value, rot = g.startsWith("RY") || g.startsWith("RZ");
      $("cb-al" + i).style.visibility = $("cb-a" + i).style.visibility = rot ? "visible" : "hidden";
      $("cb-av" + i).textContent = $("cb-a" + i).value;
    }
    const ops = cbOps(), st = simulate(ops); cbState = st;
    cbDiagram(ops);
    const lab = ["00", "01", "10", "11"], pr = st.re.map((r, i) => r * r + st.im[i] ** 2);
    $("cb-amps").innerHTML = "<thead><tr><th>basis</th><th>amplitude</th><th>probability</th></tr></thead><tbody>" +
      lab.map((l, i) => `<tr><td>|${l}⟩</td><td>${fmtC(st.re[i], st.im[i])}</td><td>${pr[i].toFixed(4)}</td></tr>`).join("") + "</tbody>";
    const m = [[st.re[0], st.im[0], st.re[1], st.im[1]], [st.re[2], st.im[2], st.re[3], st.im[3]]];
    // entanglement test: |det| of the 2x2 amplitude table is 0 for a product state; concurrence = 2|det|
    const det = [m[0][0] * m[1][2] - m[0][1] * m[1][3] - (m[0][2] * m[1][0] - m[0][3] * m[1][1]), m[0][0] * m[1][3] + m[0][1] * m[1][2] - (m[0][2] * m[1][1] + m[0][3] * m[1][0])];
    const conc = 2 * Math.hypot(det[0], det[1]);
    $("cb-stats").innerHTML = `P(q0 = 1) = ${(pr[2] + pr[3]).toFixed(4)}, P(q1 = 1) = ${(pr[1] + pr[3]).toFixed(4)}. ` +
      `Entanglement (concurrence, 0 = product state, 1 = Bell state): <b>${conc.toFixed(4)}</b>.`;
    plot("c2", [{ type: "bar", x: lab.map(l => "|" + l + "⟩"), y: pr, marker: { color: [C.blue, C.teal, C.purple, C.rust] }, text: pr.map(v => v.toFixed(3)), textposition: "outside" }],
      lay({ title: T("Exact probabilities"), yaxis: { range: [0, 1.12], title: T("probability") } }));
  }
  function cbShots() {
    if (!cbState) return;
    const pr = cbState.re.map((r, i) => r * r + cbState.im[i] ** 2), c = [0, 0, 0, 0];
    for (let s = 0; s < 1000; s++) { let u = Math.random(), i = 0; while (i < 3 && u >= pr[i]) { u -= pr[i]; i++; } c[i]++; }
    $("cb-counts").innerHTML = "1000 shots: " + ["00", "01", "10", "11"].map((l, i) => `${l}: <b>${c[i]}</b>`).join(" &nbsp; ");
  }

  // ---------------------------------------------------------------- C3 decision map
  const DIV = [[0, "#C0632B"], [0.5, "#ffffff"], [1, "#1F5C8B"]];
  function mapPlot() {
    const M = D().map; if (!M || !M.rain) return;
    const which = $("map-model").value, Z = M[which];
    const tr = [{ type: "contour", x: M.rain, y: M.hum, z: Z, zmin: -1, zmax: 1, colorscale: DIV, contours: { coloring: "heatmap", showlines: false },
      colorbar: { title: T("output"), len: 0.8 }, hovertemplate: "rainfall %{x:.0f} mm<br>humidity %{y:.1f} %<br>output %{z:.2f}<extra></extra>" },
    { type: "contour", x: M.rain, y: M.hum, z: Z, showscale: false, contours: { coloring: "lines", start: 0, end: 0, size: 1 }, line: { color: "#0F1D26", width: 2 }, hoverinfo: "skip" }];
    if ($("map-pts").checked) {
      [[1, "rice", C.blue], [-1, "jute", C.rust]].forEach(([lab, name, col]) => {
        const p = M.test.filter(r => r[2] === lab);
        tr.push({ type: "scatter", mode: "markers", x: p.map(r => r[0]), y: p.map(r => r[1]), name: "test: " + name,
          marker: { color: col, size: 7, line: { color: "#fff", width: 1 } }, hovertemplate: name + ": %{x:.0f} mm, %{y:.1f} %<extra></extra>" });
      });
    }
    plot("c3a", tr, lay({ title: T(which === "vqc" ? "VQC output (split 0)" : "Random forest, 2·P(rice) − 1 (split 0)"),
      xaxis: { title: T("rainfall (mm)") }, yaxis: { title: T("humidity (%)") }, legend: { orientation: "h", y: -0.2 } }));
  }
  function splitPlot() {
    const P = D().per_split; if (!P || !P.columns) return;
    const cols = [C.grey, C.teal, C.blue, C.rust, C.gold];
    plot("c3b", P.columns.map((name, j) => ({ type: "bar", name, x: P.index.map(i => "split " + i), y: P.data.map(r => r[j]), marker: { color: cols[j % cols.length] } })),
      lay({ title: T("Test accuracy per split (Notebook 2)"), barmode: "group", yaxis: { range: [0.6, 1.0], title: T("test accuracy") }, legend: { orientation: "h", y: -0.2 } }));
  }

  // ---------------------------------------------------------------- C4 barren plateau
  function fit(xs, ys) {
    const ly = ys.map(Math.log), n = xs.length, mx = xs.reduce((a, b) => a + b) / n, my = ly.reduce((a, b) => a + b) / n;
    const b = xs.reduce((s, x, i) => s + (x - mx) * (ly[i] - my), 0) / xs.reduce((s, x) => s + (x - mx) ** 2, 0);
    return { slope: b, icpt: my - b * mx };
  }
  function bpPlot() {
    const bp = D().bp || []; if (!bp.length) return;
    const n = bp.map(r => r.qubits), spk = bp.map(r => r["variance (speaker, PennyLane)"]), ours = bp.map(r => r["variance (ours, NumPy)"]);
    const fs = fit(n, spk), fo = fit(n, ours), N = +$("bp-n").value;
    $("bp-n-v").textContent = N;
    const xs = Array.from({ length: N - 1 }, (_, i) => i + 2);
    const vs = Math.exp(fs.icpt + fs.slope * N), vo = Math.exp(fo.icpt + fo.slope * N);
    const sci = v => v.toExponential(1).replace("e", " × 10^").replace("^+", "^").replace(/\^(-?\d+)/, (m, e) => "<sup>" + e + "</sup>");
    $("bp-stats").innerHTML = `Fitted shrink factor per extra qubit: speaker ${Math.exp(-fs.slope).toFixed(2)}×, ours ${Math.exp(-fo.slope).toFixed(2)}×. ` +
      `Extended to <b>${N} qubits</b>: variance ≈ ${sci(vs)} (speaker's fit) or ${sci(vo)} (ours), so roughly ${sci(1 / vs)} to ${sci(1 / vo)} shots per gradient. ` +
      `This is an extrapolation of a trend, not a measurement.`;
    plot("c4", [
      { x: xs, y: xs.map(x => Math.exp(fs.icpt + fs.slope * x)), mode: "lines", line: { color: C.rust, dash: "dot", width: 1.5 }, name: "fit to speaker's values" },
      { x: xs, y: xs.map(x => Math.exp(fo.icpt + fo.slope * x)), mode: "lines", line: { color: C.blue, dash: "dot", width: 1.5 }, name: "fit to ours" },
      { x: n, y: spk, mode: "markers", marker: { symbol: "square-open", size: 10, color: C.rust }, name: "speaker (PennyLane)" },
      { x: n, y: ours, mode: "markers", marker: { size: 8, color: C.blue }, name: "ours (NumPy)" }],
      lay({ title: T("Variance of the gradient in random circuits"), xaxis: { title: T("qubits") }, yaxis: { type: "log", title: T("variance (log scale)"), exponentformat: "power" }, legend: { x: 0.6, y: 0.98 } }));
  }

  // ---------------------------------------------------------------- self-test (used by common/test_page.py)
  window.PAGE_SELFTEST = function () {
    const fails = [], close = (a, b, t) => Math.abs(a - b) < (t || 1e-9);
    const ref = D().ref_circuit;
    if (ref) {
      const st = simulate(ref.ops.map(([g, q, a]) => [g === "CX" ? (q === 0 ? "CX01" : "CX10") : g + q, a]));
      for (let i = 0; i < 4; i++) if (!close(st.re[i], ref.re[i]) || !close(st.im[i], ref.im[i])) fails.push("C2 simulator differs from NumPy at amplitude " + i);
    } else fails.push("no reference circuit in S1_DATA");
    const pr = ops => { const s = simulate(ops); return s.re.map((r, i) => r * r + s.im[i] ** 2); };
    const deg90 = Math.PI / 2;
    const bell = pr([["H0", deg90], ["CX01", 0]]), hh = pr([["H0", 0], ["H0", 0]]), ph = pr([["H0", 0], ["RZ0", Math.PI], ["H0", 0]]);
    if (!(close(bell[0], 0.5) && close(bell[3], 0.5) && close(bell[1], 0) && close(bell[2], 0))) fails.push("Bell preset wrong");
    if (!close(hh[0], 1)) fails.push("H·H is not the identity");
    if (!close(ph[2], 1)) fails.push("H RZ(pi) H does not give |10>");
    if (!close(p1Of(2 * Math.asin(Math.sqrt(0.3))), 0.3, 1e-12)) fails.push("Bloch P(1) formula");
    if (document.querySelectorAll("#theory .katex").length < 40) fails.push("KaTeX maths not rendered in Part A");
    if (!document.querySelector(".hero .hi-sub")) fails.push("Hindi subtitle missing");
    return fails;
  };

  document.addEventListener("DOMContentLoaded", () => {
    pageHelpers();
    theoryCharts();
    if ($("bl-svg")) {
      ["bl-theta", "bl-phi"].forEach(id => $(id).addEventListener("input", blochUpdate));
      $("bl-sample").addEventListener("click", drawShots);
      $("bl-clear").addEventListener("click", () => { shotsLog = []; $("bl-stats").textContent = ""; shotsPlots(); });
      blochUpdate();
    }
    if ($("cb-slots")) {
      cbBuild();
      document.querySelectorAll("[data-preset]").forEach(b => b.addEventListener("click", () => cbPreset(b.dataset.preset)));
      $("cb-shots").addEventListener("click", cbShots);
      cbPreset("bell");
    }
    if ($("c3a")) { $("map-model").addEventListener("change", mapPlot); $("map-pts").addEventListener("change", mapPlot); mapPlot(); splitPlot(); }
    if ($("c4")) { $("bp-n").addEventListener("input", bpPlot); bpPlot(); }
  });
})();
