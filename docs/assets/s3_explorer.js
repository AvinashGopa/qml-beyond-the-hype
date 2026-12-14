/* Case studies page, Part C: three explorers built on window.S3_DATA (scripts/s3_export.py, real numbers only). */
(function () {
  "use strict";
  const QV = "#4B2A8C", QL = "#9C7BD1", CO = "#E8711A", GR = "#8a979e", INK = "#0F1D26", TEAL = "#1F7A6E";
  const FONT = { family: "Inter, Segoe UI, Arial, sans-serif", size: 13, color: INK };
  const CFG = { displaylogo: false, responsive: true, modeBarButtonsToRemove: ["lasso2d", "select2d", "autoScale2d"] };
  const base = (extra) => Object.assign({ font: FONT, paper_bgcolor: "#fff", plot_bgcolor: "#fff", margin: { l: 60, r: 20, t: 46, b: 56 } }, extra);
  const QUANTUM = new Set(["QRC", "VQR"]);
  const nice = t => t.replace("_h", ", lead ").replace("Nino3.4", "Niño-3.4") + (t.startsWith("Nino") ? " months" : " days");
  const $ = id => document.getElementById(id);
  const fmt = (x, d) => Number(x).toFixed(d);

  function cs1() {
    const D = window.S3_DATA.cs1, K = window.S3_DATA.k.cs1;
    if (!$("c1a")) return;
    // (a) mean rank with the Nemenyi critical difference measured from the best model
    const order = D.models.slice().reverse(), ranks = D.mean_rank.slice().reverse();
    const best = Math.min(...D.mean_rank), lim = best + D.cd;
    const col = order.map(m => QUANTUM.has(m) ? QV : (["Persistence", "Climatology"].includes(m) ? "#c9ced2" : CO));
    Plotly.newPlot("c1a", [{
      type: "bar", orientation: "h", y: order, x: ranks, marker: { color: col }, text: ranks.map(r => fmt(r, 2)), textposition: "outside",
      hovertemplate: "%{y}: mean rank %{x:.2f}<extra></extra>", cliponaxis: false,
    }], base({
      title: { text: "Mean rank over 21 tasks (1 = best); violet = quantum" }, margin: { l: 100, r: 40, t: 46, b: 56 },
      xaxis: { title: { text: "mean rank" }, range: [0, 12], zeroline: false, gridcolor: "#eef1f3" }, yaxis: { automargin: true },
      shapes: [{ type: "rect", xref: "x", yref: "paper", x0: best, x1: lim, y0: 0, y1: 1, fillcolor: "rgba(31,122,110,0.10)", line: { width: 0 }, layer: "below" },
        { type: "line", xref: "x", yref: "paper", x0: lim, x1: lim, y0: 0, y1: 1, line: { color: TEAL, dash: "dash", width: 1.5 } }],
      annotations: [{ x: lim, y: 1.0, xref: "x", yref: "paper", text: "best + CD = " + fmt(lim, 2), showarrow: false, xanchor: "left", yanchor: "bottom", font: { size: 12, color: TEAL } }],
      showlegend: false,
    }), CFG);
    // (b) one task
    const sel = $("c1-task"), met = $("c1-metric");
    D.tasks.forEach(t => { const o = document.createElement("option"); o.value = t; o.textContent = nice(t); sel.appendChild(o); });
    sel.value = "Akola_h3";
    function draw() {
      const t = sel.value, useSkill = met.value === "skill";
      const v = useSkill ? D.skill[t] : D.rmse[t];
      const idx = D.models.map((m, i) => i).sort((a, b) => useSkill ? v[b] - v[a] : v[a] - v[b]);
      const ms = idx.map(i => D.models[i]), vs = idx.map(i => v[i]);
      const unit = t.startsWith("Nino") ? "°C" : "mm/day";
      Plotly.react("c1b", [{
        type: "bar", x: ms, y: vs, marker: { color: ms.map(m => QUANTUM.has(m) ? QV : (["Persistence", "Climatology"].includes(m) ? "#c9ced2" : CO)),
          line: { color: ms.map(m => m === D.winner[t] ? INK : "rgba(0,0,0,0)"), width: 2.5 } },
        text: vs.map(x => fmt(x, useSkill ? 2 : 3)), textposition: "outside", cliponaxis: false,
        hovertemplate: "%{x}: %{y:.3f}<extra></extra>",
      }], base({
        title: { text: nice(t) + (useSkill ? ": MSE skill vs persistence" : ": test RMSE (" + unit + ")") },
        yaxis: { title: { text: useSkill ? "skill = 1 − MSE / MSE(persistence)" : "RMSE, mean of 5 seeds" }, gridcolor: "#eef1f3",
          range: useSkill ? [Math.min(0, ...vs.filter(x => x > -1)) - 0.05, Math.max(...vs) * 1.25] : [0, Math.max(...vs.filter(x => x < 5)) * 1.2] },
        xaxis: { tickangle: -30 }, showlegend: false, margin: { l: 64, r: 20, t: 46, b: 86 },
      }), CFG);
      const vq = K.vqr_wins.find(x => x.task === t);
      let s = `Best model: <b>${D.winner[t]}</b> (black outline). Quantum reservoir (QRC): <b>${fmt(-D.qrc_gain[t], 1)} % worse</b> in RMSE than the best tuned classical model for this task.`;
      if (vq) s += ` The variational quantum regressor (VQR) is nominally best here, ${fmt(vq.gain, 2)} % ahead of ${vq.runner_up}, but the Diebold–Mariano test gives p = ${fmt(vq.dm_p, 2)}: <b>not significant</b>.`;
      if (useSkill && Math.min(...vs) < -1) s += " Bars below −1 (climatology on short leads) run off the scale.";
      $("c1-info").innerHTML = s;
    }
    sel.addEventListener("change", draw); met.addEventListener("change", draw); draw();
  }

  function cs2() {
    const D = window.S3_DATA.cs2;
    if (!$("c2a")) return;
    const mSel = $("c2-m");
    function drawA() {
      const a = D.acc[mSel.value];
      const tr = Object.keys(a.cl).map((c, i) => ({ x: a.nu, y: a.cl[c], name: c, mode: "lines", line: { color: "#d6dade", width: 1 },
        hovertemplate: c + ": %{y:.1f} %<extra></extra>", showlegend: i === 0, legendgroup: "cl" }));
      tr[0].name = "each classical model";
      tr.push({ x: a.nu, y: a.best, name: "best of 7 classical", mode: "lines+markers", line: { color: CO, width: 3 }, marker: { size: 7 },
        customdata: a.best_name, hovertemplate: "best classical (%{customdata}): %{y:.1f} %<extra></extra>" });
      tr.push({ x: a.nu, y: a.hand, name: "quantum, hand-set weights", mode: "lines+markers", line: { color: QV, dash: "dash", width: 1.6 }, marker: { symbol: "square", size: 6 },
        hovertemplate: "quantum hand-set: %{y:.1f} %<extra></extra>" });
      tr.push({ x: a.nu, y: a.q, name: "quantum ML, trained", mode: "lines+markers", line: { color: QV, width: 3.2 }, marker: { symbol: "diamond", size: 8 },
        error_y: { type: "data", array: a.qs, visible: true, color: QV, thickness: 1 }, hovertemplate: "quantum trained: %{y:.1f} %<extra></extra>" });
      Plotly.react("c2a", tr, base({
        title: { text: mSel.value + " sensor qubits: test accuracy vs shots per survey (simulation)" },
        xaxis: { title: { text: "shots per survey (log scale)" }, type: "log", tickvals: a.nu, ticktext: a.nu.map(String), gridcolor: "#eef1f3" },
        yaxis: { title: { text: "test accuracy (%)" }, range: [48, 100], gridcolor: "#eef1f3" },
        legend: { x: 0.01, y: 0.99, bgcolor: "rgba(255,255,255,0.85)" },
      }), CFG);
      const s = D.shots[mSel.value];
      $("c2a-info").innerHTML = `To reach 80 % accuracy the trained quantum network needs about <b>${s.q}</b> shots, the best classical model about <b>${s.c}</b>: <b>${fmt(s.ratio, 1)} times fewer</b>. (Interpolated from the curves; the classical side reads M bits per shot, the quantum side one bit.)`;
    }
    mSel.addEventListener("change", drawA); drawA();

    const sl = $("c2-eta"), etas = D.noise["16"].eta;
    sl.max = etas.length - 1; sl.value = etas.length - 1;
    function drawB() {
      const i = +sl.value, e = etas[i];
      $("c2-eta-val").textContent = (100 * e).toFixed(1) + " % coherence (visibility η) per qubit";
      const Ms = ["4", "8", "16"];
      Plotly.react("c2b", [
        { type: "bar", name: "quantum ML (trained)", x: Ms.map(m => m + " qubits"), y: Ms.map(m => D.noise[m].q[i]), marker: { color: QV },
          text: Ms.map(m => fmt(D.noise[m].q[i], 1)), textposition: "outside", cliponaxis: false },
        { type: "bar", name: "best classical ML", x: Ms.map(m => m + " qubits"), y: Ms.map(m => D.noise[m].best[i]), marker: { color: CO },
          text: Ms.map(m => fmt(D.noise[m].best[i], 1)), textposition: "outside", cliponaxis: false }],
        base({ title: { text: "256 shots per survey, η = " + e }, barmode: "group", yaxis: { title: { text: "test accuracy (%)" }, range: [50, 100], gridcolor: "#eef1f3" },
          legend: { orientation: "h", y: -0.18 } }), CFG);
      const tr = Ms.map((m, j) => ({ x: D.noise[m].eta, y: D.noise[m].gain, name: m + " qubits", mode: "lines+markers",
        line: { color: [QL, "#7a5bb5", QV][j], width: 2 + j * 0.6 }, hovertemplate: m + " qubits, η=%{x}: %{y:+.1f} points<extra></extra>" }));
      Plotly.react("c2c", tr, base({
        title: { text: "Quantum minus best classical (points)" },
        margin: { l: 70, r: 20, t: 46, b: 56 },
        xaxis: { title: { text: "coherence per qubit η" }, gridcolor: "#eef1f3" }, yaxis: { title: { text: "advantage (points)" }, zeroline: true, zerolinecolor: INK, gridcolor: "#eef1f3" },
        shapes: [{ type: "line", x0: e, x1: e, yref: "paper", y0: 0, y1: 1, line: { color: CO, dash: "dot", width: 2 } }],
        legend: { orientation: "h", y: -0.22 },
      }), CFG);
      const g = Ms.map(m => D.noise[m].gain[i]);
      const lost = Ms.filter((m, j) => g[j] < 0);
      $("c2b-info").innerHTML = "Advantage at this coherence: " + Ms.map((m, j) => `${m} qubits <b>${g[j] > 0 ? "+" : ""}${fmt(g[j], 1)}</b> points`).join(", ") + ". "
        + (lost.length ? `<span style="color:#B03A2E">With ${lost.join(" and ")} qubits classical ML now wins: the entangled state decoheres ${lost.join("/")} times faster.</span>`
          : "Quantum ahead at every network size.");
    }
    sl.addEventListener("input", drawB); drawB();
  }

  function cs3() {
    const D = window.S3_DATA.cs3;
    if (!$("c3a")) return;
    const sel = $("c3-task");
    D.tasks.forEach(t => { const o = document.createElement("option"); o.value = t; o.textContent = t; sel.appendChild(o); });
    sel.value = "iBean: angular leaf spot vs bean rust";
    const colour = m => ({ "QCNN-SU4": QV, "CNN-26": CO, "CNN-44": "#B5541A", LogReg: "#6b7378", SmallCNN: "#2E7D32" }[m]);
    function draw() {
      const P = D.per[sel.value], rows = P.rows;
      const labs = rows.map(r => r.label.replace(", ", "<br>"));
      const tr = [{ type: "bar", x: labs, y: rows.map(r => r.mean), marker: { color: rows.map(r => colour(r.model)), opacity: 0.35 },
        error_y: { type: "data", array: rows.map(r => r.sd), color: INK, thickness: 1.2 }, name: "mean ± SD",
        hovertemplate: "%{x}<br>mean %{y:.1f} %<extra></extra>" }];
      rows.forEach((r, j) => tr.push({ type: "scatter", mode: "markers", x: r.seeds.map(() => labs[j]), y: r.seeds, marker: { color: colour(r.model), size: 7, line: { color: "#fff", width: 0.8 } },
        showlegend: j === 0, name: "one repeat", hovertemplate: "repeat: %{y:.1f} %<extra></extra>" }));
      const ann = rows.map((r, j) => ({ x: labs[j], y: Math.max(r.mean + r.sd, ...r.seeds) + 1.5, yanchor: "bottom", showarrow: false,
        text: "<b>" + fmt(r.mean, 1) + " %</b>" + (r.stuck ? "<br>stuck " + r.stuck + "/" + r.seeds.length : ""), font: { size: 12.5, color: INK } }));
      ann.push({ xref: "paper", x: 1, y: P.majority, text: "always guess the larger class: " + fmt(P.majority, 1) + " %", showarrow: false, xanchor: "right", yanchor: "top", font: { size: 11.5, color: "#B03A2E" } });
      Plotly.react("c3a", tr, base({
        title: { text: sel.value + ": test accuracy, 10 repeats (ordinary CNN: 5)" },
        yaxis: { title: { text: "test accuracy (%)" }, range: [Math.max(0, Math.min(...rows.flatMap(r => r.seeds)) - 8), 112], gridcolor: "#eef1f3" },
        xaxis: { tickfont: { size: 11.5 } }, margin: { l: 60, r: 20, t: 46, b: 110 },
        shapes: [{ type: "line", xref: "paper", x0: 0, x1: 1, y0: P.majority, y1: P.majority, line: { color: "#B03A2E", dash: "dash", width: 1.4 } }],
        annotations: ann, legend: { orientation: "h", y: -0.22, x: 0 },
      }), CFG);
      const pr = D.pairs[sel.value], f = (b, n) => `${n}: ${pr[b].diff > 0 ? "+" : ""}${fmt(pr[b].diff, 1)} points (QCNN better in ${pr[b].wins} of 10, p = ${fmt(pr[b].p, 3)})`;
      $("c3-info").innerHTML = "Quantum CNN minus " + [f("CNN-26 (paper)", "26-weight CNN"), f("CNN-44 (paper)", "44-weight CNN"), f("LogReg (sklearn)", "logistic regression")].join("; ")
        + ". Paired Wilcoxon test over the 10 repeats; 'stuck' = runs that ended always guessing one class.";
    }
    sel.addEventListener("change", draw); draw();
    // overview of the six tasks
    const short = t => t.replace("EuroSAT: ", "").replace("iBean: ", "bean ").replace("HerbaceousVegetation", "herb. veg.").replace("angular leaf spot", "spot").replace("AnnualCrop", "annual crop").replace("PermanentCrop", "perm. crop");
    const pick = [[0, "Quantum CNN, 51"], [1, "Tiny CNN, 26"], [2, "Tiny CNN, 44"], [4, "Logistic regression, 9"], [5, "Ordinary CNN, full image"]];
    Plotly.newPlot("c3b", pick.map(([j, lab]) => ({ type: "bar", name: lab, x: D.tasks.map(short), y: D.tasks.map(t => D.per[t].rows[j].mean),
      marker: { color: colour(D.per[D.tasks[0]].rows[j].model) }, hovertemplate: lab + ": %{y:.1f} %<extra></extra>" })),
      base({ title: { text: "All six crop tasks: mean test accuracy" }, barmode: "group", yaxis: { title: { text: "test accuracy (%)" }, range: [40, 100], gridcolor: "#eef1f3" },
        legend: { orientation: "h", y: -0.2 }, margin: { l: 60, r: 20, t: 46, b: 90 } }), CFG);
  }

  function selftest() {
    const f = [];
    ["c1a", "c1b", "c2a", "c2b", "c2c", "c3a", "c3b"].forEach(id => { const e = $(id); if (!e || !e.querySelector(".main-svg")) f.push("chart " + id + " missing"); });
    if (window.renderMathInElement && !document.querySelector(".s3 .katex")) f.push("KaTeX did not render");
    return f;
  }
  document.addEventListener("DOMContentLoaded", () => {
    if (!window.S3_DATA || !window.Plotly) return;
    cs1(); cs2(); cs3();
    window.PAGE_SELFTEST = selftest;
  });
})();
