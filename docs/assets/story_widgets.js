/* Story page widgets ("Why quantum, why quantum machine learning, and what impact").
   Numbers come from window.STORY_DATA.keys (docs/assets/story_data.js, written by scripts/story_precompute.py)
   and from window.STORY_EVENTS / window.STORY_SCORE (written into the page by scripts/story_page.py).
   Plain SVG + Plotly (assets/plotly.min.js, v3). */
(function () {
  "use strict";
  const NS = "http://www.w3.org/2000/svg";
  const OK = {};
  const C = { navy: "#0F1D26", teal: "#1F7A6E", blue: "#1F5C8B", rust: "#C0632B", grey: "#5D6D75", line: "#DDE3D6", lime: "#C6E84B",
    cream: "#F3F5EF", violet: "#6A4C93", gold: "#B8860B", red: "#B03A2E", green: "#5B8C1A" };
  const FONT = { family: '"Segoe UI",system-ui,-apple-system,Roboto,sans-serif', size: 13, color: C.navy };
  const PCFG = { displayModeBar: false, responsive: true };
  const $ = (s, r) => (r || document).querySelector(s);
  const $$ = (s, r) => [...(r || document).querySelectorAll(s)];
  const fmt = (v, d) => Number(v).toFixed(d === undefined ? 3 : d);
  const sciH = (v, d) => { const [m, ex] = Number(v).toExponential(d === undefined ? 2 : d).split("e"); return `${m} × 10<sup>${ex.replace("+", "").replace("-", "−")}</sup>`; };
  const pct = (v, d) => (100 * v).toFixed(d === undefined ? 1 : d) + " %";
  let K;

  function el(tag, attrs, parent, text) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs || {}) e.setAttribute(k, attrs[k]);
    if (text !== undefined) e.textContent = text;
    if (parent) parent.appendChild(e);
    return e;
  }
  function svg(host, w, h) { host.innerHTML = ""; return el("svg", { viewBox: `0 0 ${w} ${h}`, class: "sw-svg", role: "img" }, host); }
  function arrow(g, x1, y1, x2, y2, col, w) {
    el("line", { x1, y1, x2, y2, stroke: col, "stroke-width": w || 3, "stroke-linecap": "round" }, g);
    const a = Math.atan2(y2 - y1, x2 - x1), L = 10;
    if (Math.hypot(x2 - x1, y2 - y1) < 4) return;
    el("path", { d: `M${x2},${y2} L${x2 - L * Math.cos(a - 0.4)},${y2 - L * Math.sin(a - 0.4)} L${x2 - L * Math.cos(a + 0.4)},${y2 - L * Math.sin(a + 0.4)} Z`, fill: col }, g);
  }
  function layout(extra) {
    return Object.assign({ font: FONT, margin: { l: 66, r: 20, t: 36, b: 52 }, paper_bgcolor: "#fff", plot_bgcolor: "#fff", showlegend: false,
      hoverlabel: { font: { family: FONT.family } } }, extra || {});
  }
  const ax = (title, extra) => Object.assign({ title: { text: title }, gridcolor: "#ECEFE8", zeroline: false, linecolor: C.grey, ticks: "outside" }, extra || {});
  function human(bytes) {
    const u = ["bytes", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB"];
    let i = 0, v = bytes;
    while (v >= 1000 && i < u.length - 1) { v /= 1000; i++; }
    if (v >= 1000) return "about 10<sup>" + Math.round(Math.log10(bytes)) + "</sup> bytes";
    return (v < 10 ? v.toFixed(1) : Math.round(v)) + " " + u[i];
  }

  /* ------------------------------------------------------------ lens tabs */
  function lenses() {
    $$(".chap.lensed").forEach(ch => $$(".lens-tabs button", ch).forEach(b => b.addEventListener("click", () => setLens(ch, b.dataset.lens))));
    $$("[data-all-lens]").forEach(b => b.addEventListener("click", () => {
      $$(".chap.lensed").forEach(ch => setLens(ch, b.dataset.allLens));
      $$("[data-all-lens]").forEach(x => x.classList.toggle("on", x.dataset.allLens === b.dataset.allLens));
      setTimeout(() => window.dispatchEvent(new Event("resize")), 30);
    }));
    OK.lenses = $$(".chap.lensed").length === 8 && $$(".chap.lensed .lens").length === 24;
  }
  function setLens(ch, lens) {
    $$(".lens-tabs button", ch).forEach(x => { const on = x.dataset.lens === lens; x.classList.toggle("on", on); x.setAttribute("aria-selected", on); });
    $$(".lens", ch).forEach(x => { x.hidden = !(lens === "all" || x.dataset.lens === lens); });
    $$(".js-plotly-plot", ch).forEach(p => { try { Plotly.Plots.resize(p); } catch (e) { /* hidden */ } });
  }

  /* ------------------------------------------------------------ ch1: one qubit, RY(theta), real Qiskit shots */
  function qubit() {
    const host = $("#w-qubit"); if (!host) return;
    const R = K.ry, sl = $("#q-th"), out = $("#q-out"), fig = $("#q-svg");
    let shots = 100;
    $$("#w-qubit [data-shots]").forEach(b => b.addEventListener("click", () => {
      shots = +b.dataset.shots; $$("#w-qubit [data-shots]").forEach(x => x.classList.toggle("on", x === b)); draw();
    }));
    function draw() {
      const r = R[+sl.value], th = r.deg * Math.PI / 180, a = Math.cos(th / 2), b = Math.sin(th / 2), k = r["k" + shots], ph = k / shots;
      $("#q-th-lab").textContent = r.deg + "°";
      const s = svg(fig, 620, 260);
      const cx = 140, cy = 130, R0 = 100;
      el("circle", { cx, cy, r: R0, fill: "none", stroke: C.line, "stroke-width": 2 }, s);
      el("line", { x1: cx, y1: cy - R0 - 8, x2: cx, y2: cy + R0 + 8, stroke: C.line, "stroke-dasharray": "4 4" }, s);
      el("line", { x1: cx - R0 - 8, y1: cy, x2: cx + R0 + 8, y2: cy, stroke: C.line, "stroke-dasharray": "4 4" }, s);
      el("text", { x: cx, y: cy - R0 - 12, "text-anchor": "middle", class: "sw-lab" }, s, "|0⟩");
      el("text", { x: cx, y: cy + R0 + 24, "text-anchor": "middle", class: "sw-lab" }, s, "|1⟩");
      arrow(s, cx, cy, cx + R0 * Math.sin(th), cy - R0 * Math.cos(th), C.violet, 3.5);
      el("text", { x: cx + 12, y: cy - 30, class: "sw-ax" }, s, "θ = " + r.deg + "°");
      // bars: exact probability (outline) and measured fraction (filled)
      const bx = 330, bw = 90, base = 220, H = 170;
      [["0", 1 - r.p1, 1 - ph, C.blue], ["1", r.p1, ph, C.rust]].forEach(([lab, p, f, col], i) => {
        const x = bx + i * 140;
        el("rect", { x, y: base - H * f, width: bw, height: H * f, fill: col, opacity: 0.85 }, s);
        el("rect", { x: x - 4, y: base - H * p, width: bw + 8, height: 0.1, stroke: C.navy, "stroke-width": 2.5 }, s);
        el("text", { x: x + bw / 2, y: base + 18, "text-anchor": "middle", class: "sw-lab" }, s, "outcome " + lab);
        el("text", { x: x + bw / 2, y: base - H * Math.max(p, f) - 8, "text-anchor": "middle", class: "sw-num" }, s, fmt(f, 2) + " measured");
      });
      el("line", { x1: bx - 10, y1: base, x2: bx + 250, y2: base, stroke: C.grey }, s);
      el("text", { x: bx + 120, y: 22, "text-anchor": "middle", class: "sw-ax" }, s, "bars: fraction in " + shots + " shots · black line: exact probability");
      const se = Math.sqrt(r.p1 * (1 - r.p1) / shots);
      out.innerHTML = `α = cos(θ/2) = <b>${fmt(a)}</b>, β = sin(θ/2) = <b>${fmt(b)}</b>; exact P(1) = β² = <b>${fmt(r.p1)}</b>.
        Qiskit sampler, ${shots} shots: <b>${k}</b> ones, so p̂ = ${fmt(ph)}; the standard error √(p(1−p)/n) is ${fmt(se)}, so a gap of
        ${fmt(Math.abs(ph - r.p1))} is ${se > 0 ? fmt(Math.abs(ph - r.p1) / se, 1) + " standard errors" : "exactly zero, as it must be at this angle"}.`;
    }
    sl.addEventListener("input", draw);
    draw();
    OK.qubit = R.length === 13;
  }

  /* ------------------------------------------------------------ ch2: the 2^n wall */
  function wall() {
    const host = $("#w-wall"); if (!host) return;
    const sl = $("#wall-n"), out = $("#wall-out"), plot = $("#wall-plot");
    const xs = [...Array(60).keys()].map(i => i + 1), ys = xs.map(n => 16 * Math.pow(2, n));
    const marks = [[4, "Hands-on B"], [6, "Hands-on A"], [12, "N₂ (Hands-on C)"], [25, "QpiAI-Indus"], [53, "Sycamore"]];
    const deck = Object.keys(K.sv_bytes).map(Number);
    const traces = [
      { x: xs, y: ys, mode: "lines", line: { color: C.violet, width: 2.5 }, hovertemplate: "%{x} qubits: %{y:.3s} bytes<extra></extra>" },
      { x: deck, y: deck.map(n => K.sv_bytes[n]), mode: "markers", marker: { color: C.navy, size: 8 }, hovertemplate: "%{x} qubits: %{y:.3s} bytes (lecture table)<extra></extra>" },
      { x: marks.map(m => m[0]), y: marks.map(m => 16 * Math.pow(2, m[0])), mode: "markers+text", text: marks.map(m => m[1]), textposition: ["middle right", "top left", "top left", "top left", "top left"],
        marker: { color: C.rust, size: 9, symbol: "diamond" }, textfont: { size: 11.5, color: C.rust }, hoverinfo: "skip" },
      { x: [30], y: [16 * Math.pow(2, 30)], mode: "markers", marker: { color: C.lime, size: 15, line: { color: C.navy, width: 2 } }, hoverinfo: "skip" },
    ];
    const lay = layout({ height: 380, yaxis: ax("memory for the full state vector (bytes, log scale)", { type: "log", exponentformat: "power" }),
      xaxis: ax("number of qubits n", { range: [0, 61] }),
      shapes: [{ type: "line", x0: 0, x1: 61, y0: 16e9, y1: 16e9, line: { color: C.teal, dash: "dot", width: 1.5 } }],
      annotations: [{ x: 58, y: Math.log10(16e9), yref: "y", text: "16 GB laptop (assumed)", showarrow: false, yshift: 10, xanchor: "right", font: { color: C.teal, size: 11.5 } }] });
    Plotly.newPlot(plot, traces, lay, PCFG);
    function upd() {
      const n = +sl.value, b = 16 * Math.pow(2, n);
      $("#wall-n-lab").textContent = n;
      Plotly.restyle(plot, { x: [[n]], y: [[b]] }, [3]);
      let where = n <= 29 ? "fits in a laptop with 16 GB of memory" : n <= 39 ? "needs a large workstation or server (the lecture: 30 qubits ≈ a workstation)"
        : n <= 49 ? "needs a supercomputer (the lecture: 40 qubits ≈ a supercomputer)" : "is beyond any machine (the lecture: 50 qubits)";
      out.innerHTML = `<b>${n} qubits</b> → 2<sup>${n}</sup> = ${Math.pow(2, n).toLocaleString("en-IN")} amplitudes × 16 bytes = <b>${human(b)}</b>: it ${where}.
        One more qubit doubles it. The FeMoco model of Hands-on C would need ${K.femoco_qubits} qubits: ${human(K.femoco_bytes)}.`;
    }
    sl.addEventListener("input", upd);
    upd();
    OK.wall = deck.length === 5;
  }

  /* ------------------------------------------------------------ ch3: two-path interference, H · P(phi) · H */
  function interf() {
    const host = $("#w-interf"); if (!host) return;
    const D = K.interf, sl = $("#if-phi"), out = $("#if-out"), fig = $("#if-svg"), plot = $("#if-plot");
    const xs = [...Array(361).keys()];
    Plotly.newPlot(plot, [
      { x: xs, y: xs.map(d => Math.cos(d * Math.PI / 360) ** 2), mode: "lines", line: { color: C.blue, width: 2 }, name: "exact", hovertemplate: "φ = %{x}°: exact P(0) = %{y:.3f}<extra></extra>" },
      { x: D.map(d => d.deg), y: D.map(d => d.n0 / 1000), mode: "markers", marker: { color: C.rust, size: 7 }, name: "1000 shots", hovertemplate: "φ = %{x}°: measured %{y:.3f}<extra></extra>" },
      { x: [0], y: [1], mode: "markers", marker: { color: C.lime, size: 15, line: { color: C.navy, width: 2 } }, hoverinfo: "skip", showlegend: false },
    ], layout({ height: 300, margin: { l: 60, r: 16, t: 20, b: 48 }, showlegend: true, legend: { x: 0.36, y: 1.0, orientation: "h" },
      xaxis: ax("phase φ (degrees)", { tickvals: [0, 90, 180, 270, 360] }), yaxis: ax("P(outcome 0)", { range: [-0.04, 1.06] }) }), PCFG);
    function phasors(s, x0, y0, sign, title, col) {
      const sc = 200;                       // 1/2 of amplitude = 100 px
      const phi = +D[+sl.value].deg * Math.PI / 180;
      const ax1 = x0 + sc * 0.5, ay1 = y0;  // route 1: +1/2
      const bx = ax1 + sign * sc * 0.5 * Math.cos(phi), by = ay1 - sign * sc * 0.5 * Math.sin(phi);
      el("text", { x: x0, y: 18, class: "sw-lab" }, s, title);
      el("circle", { cx: x0, cy: y0, r: 3.5, fill: C.navy }, s);
      el("circle", { cx: ax1, cy: ay1, r: sc * 0.5, fill: "none", stroke: C.line, "stroke-dasharray": "4 4" }, s);
      el("text", { x: ax1, y: ay1 + sc * 0.5 + 16, "text-anchor": "middle", class: "sw-ax" }, s, "φ turns the coloured arrow");
      arrow(s, x0, y0 + 5, ax1, ay1 + 5, C.grey, 3);
      arrow(s, ax1, ay1, bx, by, col, 3.5);
      el("circle", { cx: bx, cy: by, r: 4.5, fill: C.navy }, s);
      const len = Math.hypot(bx - x0, by - y0) / sc;
      if (len > 0.02) el("line", { x1: x0, y1: y0, x2: bx, y2: by, stroke: C.navy, "stroke-width": 1.5, "stroke-dasharray": "5 4" }, s);
      el("text", { x: x0, y: y0 + 140, class: "sw-lab" }, s, `sum (dashed): length ${fmt(len, 2)} → probability ${fmt(len * len, 2)}`);
    }
    function draw() {
      const d = D[+sl.value];
      $("#if-phi-lab").textContent = d.deg + "°";
      const s = svg(fig, 820, 275);
      phasors(s, 40, 125, 1, "Outcome 0: grey + coloured route", C.violet);
      phasors(s, 440, 125, -1, "Outcome 1: grey − coloured route", C.rust);
      Plotly.restyle(plot, { x: [[d.deg]], y: [[d.n0 / 1000]] }, [2]);
      out.innerHTML = `φ = ${d.deg}°: exact P(0) = cos²(φ/2) = <b>${fmt(d.p0)}</b>. Qiskit, 1000 shots: <b>${d.n0}</b> zeros and <b>${d.n1}</b> ones.
        ${d.deg === 0 ? "No phase: the two routes to 1 cancel exactly (the lecture's H–H circuit gave 1000 zeros)." : d.deg === 180 ? "Half a turn of phase: now the routes to 0 cancel, and every shot reads 1." : d.deg === 90 || d.deg === 270 ? "A quarter turn: the routes neither add nor cancel, so the coin is fair again." : "The phase steers the probability between the two outcomes; nothing was “tried in parallel”."}`;
    }
    sl.addEventListener("input", draw);
    draw();
    OK.interf = D.length === 25 && D[0].n0 === 1000;
  }

  /* ------------------------------------------------------------ ch4: fidelity^gates */
  function fidelity() {
    const host = $("#w-fid"); if (!host) return;
    const FS = [0.9, 0.95, 0.96, 0.99, 0.997, 0.999, 0.9999];
    const sf = $("#fid-f"), sn = $("#fid-n"), out = $("#fid-out"), plot = $("#fid-plot");
    const xs = [...Array(501).keys()];
    const curve = f => xs.map(n => Math.pow(f, n));
    Plotly.newPlot(plot, [
      { x: xs, y: curve(0.96), mode: "lines", line: { color: C.line, width: 1.5 }, hoverinfo: "skip" },
      { x: xs, y: curve(0.997), mode: "lines", line: { color: C.line, width: 1.5 }, hoverinfo: "skip" },
      { x: xs, y: curve(0.96), mode: "lines", line: { color: C.violet, width: 3 }, hovertemplate: "%{x} gates: %{y:.3f} of the signal left<extra></extra>" },
      { x: [50], y: [Math.pow(0.96, 50)], mode: "markers", marker: { color: C.lime, size: 14, line: { color: C.navy, width: 2 } }, hoverinfo: "skip" },
    ], layout({ height: 320, margin: { l: 62, r: 16, t: 20, b: 50 }, xaxis: ax("number of gates in a row", { range: [0, 500] }),
      yaxis: ax("fraction of the signal that survives", { range: [0, 1.03] }),
      annotations: [{ x: 120, y: Math.pow(0.96, 120), text: "96 %", showarrow: false, xshift: 18, yshift: 8, font: { color: C.grey, size: 11 } },
        { x: 400, y: Math.pow(0.997, 400), text: "99.7 %", showarrow: false, yshift: 10, font: { color: C.grey, size: 11 } }] }), PCFG);
    function upd() {
      const f = FS[+sf.value], n = +sn.value, s = Math.pow(f, n), half = Math.log(0.5) / Math.log(f);
      $("#fid-f-lab").textContent = (100 * f).toFixed(f >= 0.999 ? 2 : 1) + " %";
      $("#fid-n-lab").textContent = n;
      Plotly.restyle(plot, { y: [curve(f)] }, [2]);
      Plotly.restyle(plot, { x: [[n]], y: [[s]] }, [3]);
      out.innerHTML = `${n} gates at ${(100 * f).toFixed(2)} % fidelity each: f<sup>N</sup> = <b>${pct(s)}</b> of the signal survives.
        The signal halves after about <b>${half < 10 ? half.toFixed(1) : Math.round(half).toLocaleString("en-IN")}</b> gates.
        ${f === 0.96 && n === 50 ? "This is the lecture's back-of-envelope for QpiAI-Indus two-qubit gates: about 13 %." : ""}`;
    }
    sf.addEventListener("input", upd); sn.addEventListener("input", upd);
    upd();
    OK.fid = Math.abs(K.fid_50 - Math.pow(0.96, 50)) < 1e-12;
  }

  /* ------------------------------------------------------------ ch5: four meanings of QML */
  function quad() {
    const host = $("#w-quad"); if (!host) return;
    const Q = [
      ["CC", 0, 0, "Classical data, classical algorithm", C.grey, "Ordinary machine learning: random forests, CNNs, LSTMs. Also <b>quantum-inspired</b> classical algorithms (tensor networks; Tang 2019) belong here. The benchmark every quantum model must beat."],
      ["CQ", 1, 0, "Classical data, quantum algorithm", C.violet, "Our weather, soil and image data processed by a quantum circuit: VQC, quantum kernels, QCNN, quantum reservoirs. Almost all agricultural and climate QML papers are here, and so are Hands-on B and Case studies 1, 2B and 3. The hardest place to show an advantage, because the data must first be loaded."],
      ["QC", 0, 1, "Quantum data, classical algorithm", C.grey, "Classical ML used on data from quantum devices: calibrating qubits, decoding error-correction syndromes, controlling experiments. Very practical today."],
      ["QQ", 1, 1, "Quantum data, quantum algorithm", C.teal, "Learning directly from quantum states, for example the signals of entangled sensors, without first turning them into ordinary numbers. Theory gives the clearest advantage here (Huang et al. 2021, 2022). Case study 2 Part A (simulated quantum gravimeters) is here."],
    ];
    const s = svg($("#quad-svg"), 520, 330), panel = $("#quad-out");
    el("text", { x: 190, y: 22, "text-anchor": "middle", class: "sw-ax" }, s, "classical algorithm");
    el("text", { x: 390, y: 22, "text-anchor": "middle", class: "sw-ax" }, s, "quantum algorithm");
    el("text", { x: 40, y: 110, "text-anchor": "middle", class: "sw-ax", transform: "rotate(-90 40 110)" }, s, "classical data");
    el("text", { x: 40, y: 250, "text-anchor": "middle", class: "sw-ax", transform: "rotate(-90 40 250)" }, s, "quantum data");
    const gs = Q.map(([code, cx, cy, name, col, txt]) => {
      const g = el("g", { class: "quad-cell", tabindex: 0 }, s);
      el("rect", { x: 92 + cx * 200, y: 40 + cy * 140, width: 192, height: 132, rx: 6, fill: "#fff", stroke: col, "stroke-width": 2 }, g);
      el("text", { x: 188 + cx * 200, y: 96 + cy * 140, "text-anchor": "middle", class: "quad-code", fill: col }, g, code);
      el("text", { x: 188 + cx * 200, y: 124 + cy * 140, "text-anchor": "middle", class: "sw-ax" }, g, name.split(",")[0] + ",");
      el("text", { x: 188 + cx * 200, y: 142 + cy * 140, "text-anchor": "middle", class: "sw-ax" }, g, name.split(", ")[1]);
      const pick = () => { gs.forEach(x => x.classList.toggle("on", x === g)); panel.innerHTML = `<b>${code} · ${name}.</b> ${txt}`; };
      g.addEventListener("click", pick); g.addEventListener("keydown", e => { if (e.key === "Enter") pick(); });
      return g;
    });
    gs[1].dispatchEvent(new Event("click"));
    OK.quad = gs.length === 4;
  }

  /* ------------------------------------------------------------ ch5: parameter-shift rule on f(theta) = <Z> after RY(theta) = cos(theta) */
  function shift() {
    const host = $("#w-shift"); if (!host) return;
    const sl = $("#ps-th"), out = $("#ps-out"), plot = $("#ps-plot");
    const xs = [...Array(561).keys()].map(i => i - 100);
    Plotly.newPlot(plot, [
      { x: xs, y: xs.map(d => Math.cos(d * Math.PI / 180)), mode: "lines", line: { color: C.blue, width: 2 }, hovertemplate: "θ = %{x}°: ⟨Z⟩ = %{y:.3f}<extra></extra>" },
      { x: [], y: [], mode: "markers", marker: { color: C.rust, size: 11 }, hoverinfo: "skip" },
      { x: [], y: [], mode: "lines", line: { color: C.violet, width: 3 }, hoverinfo: "skip" },
      { x: [], y: [], mode: "markers", marker: { color: C.lime, size: 14, line: { color: C.navy, width: 2 } }, hoverinfo: "skip" },
    ], layout({ height: 300, margin: { l: 60, r: 16, t: 16, b: 48 }, xaxis: ax("angle θ (degrees)", { range: [-100, 460], tickvals: [-90, 0, 90, 180, 270, 360, 450] }),
      yaxis: ax("f(θ) = ⟨Z⟩", { range: [-1.25, 1.25] }) }), PCFG);
    function upd() {
      const d = +sl.value, t = d * Math.PI / 180, fp = Math.cos(t + Math.PI / 2), fm = Math.cos(t - Math.PI / 2), g = (fp - fm) / 2, f = Math.cos(t);
      $("#ps-th-lab").textContent = d + "°";
      const span = 50, r = span * Math.PI / 180;
      Plotly.restyle(plot, { x: [[d - 90, d + 90]], y: [[fm, fp]] }, [1]);
      Plotly.restyle(plot, { x: [[d - span, d + span]], y: [[f - g * r, f + g * r]] }, [2]);
      Plotly.restyle(plot, { x: [[d]], y: [[f]] }, [3]);
      out.innerHTML = `f(θ + 90°) = ${fmt(fp)}, f(θ − 90°) = ${fmt(fm)}. Parameter-shift gradient = (${fmt(fp)} − ${fmt(fm)}) / 2 = <b>${fmt(g)}</b>;
        exact derivative −sin θ = <b>${fmt(-Math.sin(t))}</b>. Equal, from two ordinary circuit runs (red dots); the purple line is the slope.`;
    }
    sl.addEventListener("input", upd);
    upd();
    OK.shift = true;
  }

  /* ------------------------------------------------------------ ch6: barren plateau, measured + extrapolated */
  function barren() {
    const host = $("#w-bp"); if (!host) return;
    const sl = $("#bp-n"), out = $("#bp-out"), plot = $("#bp-plot");
    const ns = Object.keys(K.bp_var).map(Number).sort((a, b) => a - b);
    const fit = n => Math.exp(K.bp_intercept + K.bp_slope * n);
    const xs = [...Array(59).keys()].map(i => i + 2);
    Plotly.newPlot(plot, [
      { x: xs.filter(n => n <= 10), y: xs.filter(n => n <= 10).map(fit), mode: "lines", line: { color: C.violet, width: 2 }, hoverinfo: "skip" },
      { x: xs.filter(n => n >= 10), y: xs.filter(n => n >= 10).map(fit), mode: "lines", line: { color: C.violet, width: 2, dash: "dash" }, hovertemplate: "%{x} qubits: %{y:.2e} (extrapolated)<extra></extra>" },
      { x: ns, y: ns.map(n => K.bp_var[n]), mode: "markers", marker: { color: C.rust, size: 10 }, hovertemplate: "%{x} qubits: measured Var = %{y:.2e}<extra></extra>" },
      { x: [10], y: [fit(10)], mode: "markers", marker: { color: C.lime, size: 15, line: { color: C.navy, width: 2 } }, hoverinfo: "skip" },
    ], layout({ height: 360, xaxis: ax("number of qubits", { range: [0, 61] }), yaxis: ax("variance of the gradient (log scale)", { type: "log", exponentformat: "power" }),
      annotations: [{ x: 6, y: Math.log10(K.bp_var[6]), text: "measured (PennyLane, 100 random circuits per size)", showarrow: true, ax: 120, ay: -40, font: { size: 11.5, color: C.rust } },
        { x: 40, y: Math.log10(fit(40)), text: "extrapolated from the fit", showarrow: true, ax: 60, ay: -40, font: { size: 11.5, color: C.violet } }] }), PCFG);
    function upd() {
      const n = +sl.value, v = fit(n), shots = 1 / v;
      $("#bp-n-lab").textContent = n;
      Plotly.restyle(plot, { x: [[n]], y: [[v]] }, [3]);
      const meas = K.bp_var[n] !== undefined ? ` (measured: ${sciH(K.bp_var[n])})` : n > 10 ? " (extrapolated)" : " (fit)";
      out.innerHTML = `<b>${n} qubits</b>: gradient variance ≈ <b>${sciH(v)}</b>${meas}; a typical gradient is about √Var = ${sciH(Math.sqrt(v), 1)}.
        To see it above shot noise you need roughly 1/Var ≈ <b>${shots < 1e6 ? Math.round(shots).toLocaleString("en-IN") : sciH(shots, 1)}</b> shots per gradient component.`;
    }
    sl.addEventListener("input", upd);
    upd();
    OK.bp = ns.length === 5;
  }

  /* ------------------------------------------------------------ ch7: impact map (rows open a detail panel) */
  function impact() {
    const host = $("#w-impact"); if (!host) return;
    const rows = $$("tr[data-imp]", host), panels = $$(".imp-detail", host);
    function pick(i) {
      rows.forEach((r, j) => r.classList.toggle("on", i === j));
      panels.forEach((p, j) => { p.hidden = i !== j; });
    }
    rows.forEach((r, i) => { r.addEventListener("click", () => pick(i)); r.addEventListener("keydown", e => { if (e.key === "Enter") pick(i); }); });
    pick(0);
    OK.impact = rows.length >= 6 && rows.length === panels.length;
  }

  /* ------------------------------------------------------------ ch8: scoreboard with filters */
  function score() {
    const host = $("#w-score"); if (!host) return;
    const SC = window.STORY_SCORE, rows = $$("tbody tr", host), plot = $("#score-plot");
    const col = { win: C.teal, tie: C.gold, lose: C.red };
    function chart(filter) {
      const pts = SC.chart.filter(p => filter === "all" || p.v === filter);
      const narrow = plot.clientWidth < 620;
      const ys = pts.map(p => narrow ? p.short : p.label);
      const tr = [];
      pts.forEach((p, i) => tr.push({ x: [p.q, p.c], y: [ys[i], ys[i]], mode: "lines", line: { color: C.line, width: 6 }, hoverinfo: "skip" }));
      tr.push({ x: pts.map(p => p.c), y: ys, mode: "markers", marker: { color: C.grey, size: 13, symbol: "square" }, name: "classical comparison",
        text: pts.map(p => p.cname), hovertemplate: "%{text}: %{x:.1f} %<extra></extra>" });
      tr.push({ x: pts.map(p => p.q), y: ys, mode: "markers", marker: { color: pts.map(p => col[p.v]), size: 15, line: { color: C.navy, width: 1.5 } }, name: "quantum model",
        text: pts.map(p => p.qname), hovertemplate: "%{text}: %{x:.1f} %<extra></extra>" });
      Plotly.react(plot, tr, layout({ height: 90 + 46 * Math.max(pts.length, 1), margin: { l: narrow ? 120 : 250, r: 20, t: 14, b: 50 },
        xaxis: ax("accuracy (%)", { range: [45, 101] }), yaxis: { automargin: true, autorange: "reversed", tickfont: { size: 12.5 } } }), PCFG);
    }
    function apply(f) {
      $$("#w-score [data-filter]").forEach(b => b.classList.toggle("on", b.dataset.filter === f));
      let n = 0;
      rows.forEach(r => { const on = f === "all" || r.dataset.v === f; r.hidden = !on; n += on; });
      $("#score-count").textContent = `${n} of ${rows.length} comparisons shown`;
      chart(f);
    }
    $$("#w-score [data-filter]").forEach(b => b.addEventListener("click", () => apply(b.dataset.filter)));
    apply("all");
    OK.score = rows.length === SC.n_rows && SC.chart.length >= 4;
  }

  /* ------------------------------------------------------------ epilogue: the 1900-2026 timeline */
  function timeline() {
    const host = $("#w-time"); if (!host) return;
    const EV = window.STORY_EVENTS, TH = window.STORY_THREADS;
    const W = 1000, H = 64 + 38 * TH.length, x0 = 150, x1 = 985;
    const xOf = y => y <= 1980 ? x0 + (y - 1900) / 80 * (x1 - x0) * 0.22 : x0 + (x1 - x0) * 0.22 + (y - 1980) / 46 * (x1 - x0) * 0.78;
    const s = svg($("#tl-svg"), W, H), panel = $("#tl-panel");
    let active = new Set(TH.map(t => t[0])), cur = 0;
    const ticks = [1900, 1920, 1940, 1960, 1980, 1990, 2000, 2010, 2020, 2026];
    ticks.forEach(y => {
      el("line", { x1: xOf(y), y1: 34, x2: xOf(y), y2: H - 10, stroke: "#EEF1EA" }, s);
      el("text", { x: xOf(y), y: 24, "text-anchor": "middle", class: "sw-ax" }, s, y);
    });
    el("text", { x: xOf(1940), y: H - 2, "text-anchor": "middle", class: "sw-ax" }, s, "1900–1980 compressed");
    TH.forEach(([id, name, colr], i) => {
      const y = 56 + i * 38;
      el("line", { x1: x0, y1: y, x2: x1, y2: y, stroke: C.line, "stroke-width": 1.5 }, s);
      el("text", { x: x0 - 10, y: y + 4, "text-anchor": "end", class: "tl-thread", fill: colr }, s, name);
    });
    // group events of the same thread and year into one dot
    const groups = [];
    EV.forEach((e, i) => {
      let g = groups.find(q => q.t === e.t && q.y === e.y);
      if (!g) { g = { t: e.t, y: e.y, ids: [] }; groups.push(g); }
      g.ids.push(i);
    });
    const dots = groups.map(g => {
      const ti = TH.findIndex(t => t[0] === g.t), colr = TH[ti][2];
      const d = el("circle", { cx: xOf(g.y), cy: 56 + ti * 38, r: g.ids.length > 1 ? 8 : 6.5, fill: "#fff", stroke: colr, "stroke-width": 2.5, class: "tl-dot", tabindex: 0 }, s);
      el("title", {}, d, g.y + ": " + g.ids.map(i => EV[i].title).join("; "));
      d.addEventListener("click", () => show(g.ids[0]));
      d.addEventListener("keydown", e => { if (e.key === "Enter") show(g.ids[0]); });
      return { g, d, colr };
    });
    const visible = () => EV.map((e, i) => i).filter(i => active.has(EV[i].t));
    function show(i) {
      cur = i;
      const e = EV[i], th = TH.find(t => t[0] === e.t);
      dots.forEach(({ g, d, colr }) => {
        const on = g.ids.includes(i);
        d.setAttribute("fill", on ? colr : "#fff"); d.setAttribute("r", on ? 10 : (g.ids.length > 1 ? 8 : 6.5));
        d.style.opacity = active.has(g.t) ? 1 : 0.15;
      });
      const v = visible(), k = v.indexOf(i);
      panel.innerHTML = `<div class="tl-when"><span style="color:${th[2]}">${th[1]}</span> · ${e.y}</div><h4>${e.title}</h4><p>${e.text}</p>` +
        (e.link ? `<p class="small">On this page: <a href="${e.link}">${e.linktext || "read more"}</a></p>` : "");
      $("#tl-count").textContent = `Event ${k + 1} of ${v.length}`;
      const box = $("#tl-svg");
      if (box.scrollWidth > box.clientWidth + 4) box.scrollLeft = xOf(e.y) / W * box.scrollWidth - box.clientWidth / 2;
    }
    function step(dir) {
      const v = visible(); if (!v.length) return;
      let k = v.indexOf(cur); k = k < 0 ? 0 : Math.max(0, Math.min(v.length - 1, k + dir)); show(v[k]);
    }
    $("#tl-prev").addEventListener("click", () => step(-1));
    $("#tl-next").addEventListener("click", () => step(1));
    $$("#w-time [data-thread]").forEach(b => b.addEventListener("click", () => {
      const t = b.dataset.thread;
      if (t === "all") active = new Set(TH.map(x => x[0]));
      else active = new Set([t]);
      $$("#w-time [data-thread]").forEach(x => x.classList.toggle("on", x === b));
      const v = visible(); show(v.includes(cur) ? cur : v[0]);
    }));
    show(0);
    OK.timeline = EV.length >= 30 && dots.length > 20;
  }

  function init() {
    K = (window.STORY_DATA || {}).keys;
    if (!K) { window.PAGE_SELFTEST = () => ["STORY_DATA not loaded"]; return; }
    const fns = { lenses, qubit, wall, interf, fidelity, quad, shift, barren, impact, score, timeline };
    const errs = [];
    for (const k in fns) { try { fns[k](); } catch (e) { errs.push(`${k}: ${e.message}`); console.warn(e); } }
    const keyOf = { fidelity: "fid", barren: "bp" };
    window.PAGE_SELFTEST = () => errs.concat(Object.keys(fns).filter(k => !OK[keyOf[k] || k]).map(k => `widget did not render: ${k}`))
      .concat(window.katex ? [] : ["KaTeX did not load"]);
  }
  document.addEventListener("DOMContentLoaded", init);
})();
