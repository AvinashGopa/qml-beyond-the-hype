/* Session 2 · QML in practice: interactive flowcharts (the common hybrid loop, QAOA, VQC, VQE).
   Numbers come from window.S2_DATA (docs/assets/s2_data.js, written by scripts/s2_export.py from the speaker's results JSONs). */
(function () {
  const N = (id, x, y, label, kind, detail, sub, w, h) => ({ id, x, y, label, kind, detail, sub, w, h });
  const E = (from, to, label, extra) => Object.assign({ from, to, label }, extra || {});
  const S = (on, text) => ({ on, text });
  const D = window.S2_DATA || { qaoa: { depth: [] }, vqc: { summary: {} }, vqe: { h2: {}, n2: {} } };
  const f = (x, n) => (x === undefined || x === null) ? "…" : Number(x).toFixed(n);
  const A = D.qaoa, B = D.vqc, C = D.vqe;
  const dep = p => (A.depth || []).find(d => d.p === p) || {};
  const sm = m => (B.summary || {})[m] || {};
  const F = {};

  // ------------------------------------------------------------------ A1 the common hybrid loop
  F.s2_hybrid = {
    title: "One workflow, three problems: from the farm to the circuit and back", w: 960, h: 330,
    nodes: [
      N("farm", 85, 90, "Farm problem", "data", "A real question in plain words: which crop on which plot (A), is this field for rice or jute (B), how much energy does it take to break the N≡N bond on the way to fertiliser (C).", "plain words", 140),
      N("maths", 260, 90, "Mathematical form", "process", "Write the question as something to minimise: a QUBO energy E(x) (A), a loss on labelled data (B), the energy of a molecule (C).", "E(x) · loss · energy", 150),
      N("ham", 440, 90, "Qubits + operator", "process", "Each yes/no decision, feature or spin orbital gets a qubit. The thing to minimise becomes an operator written as a sum of Pauli strings: Z, ZZ, X X Y Y … (Hamiltonian, हैमिल्टनी).", "Pauli strings", 150),
      N("circ", 620, 90, "Parametrised circuit", "model", "A circuit with adjustable angles θ: QAOA layers (A), angle encoding + StronglyEntanglingLayers (B), Hartree–Fock state + excitation gates (C).", "angles θ", 150),
      N("meas", 805, 90, "Measure", "output", "Run the circuit many times (shots, शॉट). Each shot gives one bit string; averages estimate ⟨H⟩ or ⟨Z⟩. On a simulator the exact value is available; on hardware it is a sample (मापन).", "shots · ⟨H⟩", 140),
      N("opt", 620, 245, "Classical optimiser", "process", "COBYLA (A), Adam (B) or gradient descent (C) proposes new angles that should lower the cost. This is the hybrid quantum–classical loop (संकर क्वांटम-शास्त्रीय).", "COBYLA · Adam · GD", 160),
      N("stop", 805, 245, "Converged?", "decision", "Stop when the cost no longer improves or the budget of steps is used up.", "", 130, 74),
      N("ans", 440, 245, "Answer + baseline", "warn", "Read the answer (a plan, a label, an energy) and compare it with a classical baseline: brute force (A), random forest / SVM (B), exact diagonalisation (C).", "always compare", 160),
    ],
    edges: [E("farm", "maths"), E("maths", "ham"), E("ham", "circ"), E("circ", "meas"), E("meas", "stop", "cost"),
      E("stop", "opt", "no"), E("opt", "circ", "new θ"), E("stop", "ans", "yes", { via: [[805, 300], [440, 300]] })],
    steps: [S(["farm"], "Start from a question a farmer, an extension scientist or a fertiliser chemist would ask."),
      S(["farm", "maths"], "Translate it into one quantity to minimise. Rules become penalties, data become a loss, chemistry becomes an energy."),
      S(["maths", "ham"], "Give each decision, feature or spin orbital a qubit, and write the quantity as a sum of Pauli strings."),
      S(["ham", "circ"], "Choose a circuit with adjustable angles that can reach good states."),
      S(["circ", "meas"], "Run it and measure. Every reading is a random sample; averages estimate the cost."),
      S(["meas", "stop", "opt", "circ"], "A classical optimiser changes the angles and the loop repeats: the quantum chip only evaluates, the laptop decides."),
      S(["stop", "ans"], "Read the answer, and compare it with a classical baseline before believing it.")],
  };

  // ------------------------------------------------------------------ A2 QAOA
  F.s2_qaoa = {
    title: "QAOA for the crop plan: rules → QUBO → Ising Hamiltonian → layers → best sampled plan", w: 960, h: 340,
    nodes: [
      N("rules", 75, 80, "Farm rules", "data", "2 plots × 3 kharif crops (soybean, cotton, tur); one crop per plot; water ≤ 10 units. Profits are illustrative teaching values.", "6 yes/no decisions", 130),
      N("qubo", 235, 80, "QUBO", "process", "E(x) = −profit + A·(one-crop rule)² + B·(thirsty pairs). With A = B = 100 the lowest energy is the best legal plan, Cotton | Tur at −96.", "penalty A = B = 100", 140),
      N("ising", 405, 80, "Ising Hamiltonian", "process", "Substitute x = (1 − z)/2 and divide by 100: H_C = Σ h_i Z_i + Σ J_ij Z_i Z_j, " + (A.n_terms || "…") + " Pauli terms (6 Z + 9 ZZ). Checked on all 64 plans.", "x = (1−z)/2", 150),
      N("plus", 580, 80, "Superposition", "process", "H on all 6 qubits: all 64 plans with equal amplitude (अध्यारोपण).", "|+⟩⊗6", 130),
      N("cost", 820, 80, "Cost layer", "model", "RZ for each h_i Z_i and RZZ for each J_ij Z_i Z_j: every plan gets a phase that depends on its energy.", "RZ + RZZ · exp(−iγH_C)", 170),
      N("mix", 820, 240, "Mixer layer", "model", "RX on every qubit lets amplitude flow between plans, so phase differences turn into probability differences (व्यतिकरण).", "RX(2β) · repeat p times", 170),
      N("cobyla", 590, 240, "COBYLA tunes γ, β", "process", "Estimate ⟨H_C⟩ for the current angles; COBYLA proposes new ones; 8 random starts, best kept.", "8 starts", 150),
      N("sample", 360, 240, "Sample 4096 shots", "output", "Each shot is one plan. Check every sampled plan classically and keep the best.", "keep best sampled", 150),
      N("check", 150, 240, "Compare with brute force", "warn", "Brute force says Cotton | Tur (Rs 96k). QAOA found it at every depth, but for 64 plans a laptop is instant.", "64 plans", 160),
    ],
    edges: [E("rules", "qubo"), E("qubo", "ising"), E("ising", "plus"), E("plus", "cost"), E("cost", "mix", "× p layers"), E("mix", "cobyla", "⟨H_C⟩"),
      E("cobyla", "cost", "new γ, β", { dashed: true }), E("cobyla", "sample", "best θ"), E("sample", "check")],
    steps: [S(["rules"], "Six yes/no decisions: S1 C1 T1 S2 C2 T2. Only 6 of the 64 plans obey both rules."),
      S(["rules", "qubo"], "Turn the rules into penalties. A penalty must cost more than breaking the rule earns; with A = B = 10 the 'best' plan plants three crops on one plot."),
      S(["qubo", "ising"], "Swap 0/1 variables for ±1 spins: the QUBO becomes a Hamiltonian whose lowest-energy state (निम्नतम ऊर्जा अवस्था) is the best plan."),
      S(["ising", "plus", "cost"], "Start in an equal superposition, then apply the cost layer: RZ and RZZ gates written straight from h and J."),
      S(["cost", "mix"], "The mixer turns phases into probabilities. One cost + one mixer = one layer; repeat p times."),
      S(["cost", "mix", "cobyla"], "COBYLA tunes the angles. At p = 1: ⟨H_C⟩ = " + f(dep(1).energy, 3) + " after " + (dep(1).nfev || "…") + " evaluations."),
      S(["cobyla", "sample", "check"], "Sample and keep the best plan. P(rule-abiding plan) rises " + f(dep(1).P_feasible, 2) + " → " + f(dep(2).P_feasible, 2) + " → " + f(dep(3).P_feasible, 2) + " for p = 1, 2, 3 (random guessing " + f(A.random_P_feasible, 3) + ").")],
  };

  // ------------------------------------------------------------------ A3 VQC
  const vqc = sm("VQC (4 qubits, 2 layers)"), rf = sm("Random forest"), noent = sm("VQC without entanglement"), qk = sm("Quantum-kernel SVM");
  F.s2_vqc = {
    title: "Variational quantum classifier: field conditions → angles → circuit → ⟨Z⟩ → rice or jute", w: 960, h: 340,
    nodes: [
      N("data", 80, 80, "4 field conditions", "data", "Temperature, humidity, soil pH, rainfall for 100 rice + 100 jute rows of the public Crop Recommendation dataset. 80 train, 120 test.", "rice vs jute", 140),
      N("scale", 245, 80, "Scale to [0, π]", "process", "MinMaxScaler fitted on the training rows only, so no test information leaks in (डेटा रिसाव).", "fit on train only", 140),
      N("enc", 410, 80, "Angle encoding", "process", "Feature x_k becomes RY(x_k) on qubit k, so ⟨Z_k⟩ = cos x_k (विशेषता कूटन). 4 features, 4 qubits.", "RY(x_k)", 140),
      N("sel", 580, 80, "Strongly entangling layers", "model", "2 layers × 4 qubits × 3 trainable angles + CNOT ring = 24 weights, plus 1 bias = " + (B.n_params || "…") + " parameters (परिवर्तनशील परिपथ).", "24 weights + bias", 160),
      N("read", 770, 80, "Read out ⟨Z⟩", "output", "Average ⟨Z⟩ over the 4 qubits, a number in [−1, +1]. > 0 means rice, < 0 means jute.", "mean of Z0..Z3", 140),
      N("loss", 770, 230, "Loss and gradient", "process", "Mean squared error against labels ±1. Gradients by automatic differentiation on the simulator; on hardware by the parameter-shift rule.", "parameter shift", 150),
      N("adam", 580, 230, "Adam update", "process", "Adam, learning rate 0.1, mini-batches of 10, 30 epochs (about " + f(B.train_seconds, 0) + " s).", "30 epochs", 140),
      N("base", 330, 230, "Honest comparison", "warn", "5 random splits: VQC " + f(vqc.mean, 3) + " ± " + f(vqc.sd, 3) + ", random forest " + f(rf.mean, 3) + " ± " + f(rf.sd, 3) + ", VQC without entanglement " + f(noent.mean, 3) + ", quantum-kernel SVM " + f(qk.mean, 3) + ".", "classical models win", 170),
      N("kern", 120, 230, "Quantum kernel (variant)", "ai", "Skip training: measure similarity k(x,x′) = |⟨φ(x′)|φ(x)⟩|² with IQPEmbedding and hand the matrix to an ordinary SVM.", "k = P(0000)", 150),
    ],
    edges: [E("data", "scale"), E("scale", "enc"), E("enc", "sel"), E("sel", "read"), E("read", "loss"), E("loss", "adam"),
      E("adam", "sel", "new θ", { dashed: true }), E("adam", "base", "after training"), E("enc", "kern", "", { via: [[410, 160], [120, 160]], dashed: true }), E("kern", "base")],
    steps: [S(["data"], "Two humid kharif crops whose field conditions overlap, so the task is a fair test."),
      S(["data", "scale"], "Split first, then fit the scaler on the training rows only."),
      S(["scale", "enc"], "Each scaled feature becomes a rotation angle: data enter the circuit."),
      S(["enc", "sel", "read"], "Trainable rotations and a CNOT ring act on the encoded state; the average ⟨Z⟩ is the prediction."),
      S(["read", "loss", "adam", "sel"], "The hybrid loop: loss, gradient (parameter shift on hardware), Adam step, repeat for 30 epochs."),
      S(["enc", "kern"], "A second quantum model: use the circuit only to measure similarity between two fields, then train a classical SVM."),
      S(["adam", "base", "kern"], "Compare on 5 random splits. Classical models win on this tabular data, and removing entanglement barely changes the VQC.")],
  };

  // ------------------------------------------------------------------ A4 VQE
  const h2 = C.h2 || {}, n2 = C.n2 || {};
  F.s2_vqe = {
    title: "VQE for fertiliser chemistry: molecule → qubit Hamiltonian → trial state → energy → FeMoco scale", w: 960, h: 340,
    nodes: [
      N("mol", 80, 80, "Molecule", "data", "Atom positions only: H₂ at 0.7414 Å, N₂ at 1.098 Å. Minimal STO-3G basis.", "H₂ · N₂", 130),
      N("ham", 245, 80, "Molecular Hamiltonian", "process", "Electron kinetic energy, attractions and repulsions in the chosen orbitals; the lowest eigenvalue (आइगेन-मान) is the energy.", "Ĥ|ψ₀⟩ = E₀|ψ₀⟩", 150),
      N("jw", 420, 80, "Jordan–Wigner → Pauli strings", "process", "One qubit per spin orbital: 1 = occupied. H₂ gives " + (h2.qubits || "…") + " qubits and " + (h2.terms || "…") + " terms; N₂ (6 e in 6 orbitals) gives " + (n2.qubits || "…") + " qubits and " + (n2.terms || "…") + " terms.", "qubits = spin orbitals", 170),
      N("hf", 605, 80, "Hartree–Fock state", "process", "Fill the lowest spin orbitals, |1100⟩ for H₂. Mean field (माध्य-क्षेत्र): E_HF = " + f(h2.hf, 5) + " Ha.", "|1100⟩", 140),
      N("ans", 805, 80, "Excitation gates", "model", "DoubleExcitation(θ) for H₂ (1 parameter); " + (n2.doubles || "…") + " doubles + " + (n2.singles || "…") + " singles = " + (n2.params || "…") + " parameters for N₂.", "trial state |ψ(θ)⟩", 150),
      N("energy", 805, 240, "Measure E(θ)", "output", "E(θ) = ⟨ψ(θ)|Ĥ|ψ(θ)⟩ ≥ E₀ by the variational principle (परिवर्तनशील सिद्धांत): any trial energy is an upper bound.", "E(θ) ≥ E₀", 150),
      N("gd", 615, 240, "Gradient descent", "process", "Lower θ step by step. H₂: " + (h2.steps || "…") + " steps to " + f(h2.vqe, 5) + " Ha (exact " + f(h2.exact, 5) + ").", "θ ← θ − η∇E", 150),
      N("corr", 385, 240, "Correlation energy", "warn", "E_exact − E_HF: " + f(h2.corr_mHa, 1) + " mHa for H₂ at 0.7414 Å, " + f(n2.corr_mHa, 0) + " mHa for N₂; VQE recovers " + f(100 * n2.recovered, 1) + " % of it for N₂.", "what mean field misses", 160),
      N("fe", 150, 240, "FeMoco scale", "ai", "Nitrogenase's FeMoco: 54 electrons in 54 orbitals = 108 qubits, 5 × 10³³ bytes to store exactly. Reiher et al. (2017): about 111 logical qubits, about a million physical qubits with error correction.", "needs fault tolerance", 160),
    ],
    edges: [E("mol", "ham"), E("ham", "jw"), E("jw", "hf"), E("hf", "ans"), E("ans", "energy"), E("energy", "gd"), E("gd", "ans", "new θ", { dashed: true }),
      E("gd", "corr", "converged"), E("corr", "fe", "scale up")],
    steps: [S(["mol"], "Start from atom positions; no data file is needed."),
      S(["mol", "ham", "jw"], "Build the molecular Hamiltonian and map it to qubits: every spin orbital is a qubit, every term a Pauli string."),
      S(["jw", "hf"], "Hartree–Fock gives the starting state and a mean-field energy."),
      S(["hf", "ans", "energy"], "Excitation gates mix in other configurations; the circuit measures E(θ), which can never fall below the true ground-state energy."),
      S(["energy", "gd", "ans"], "The hybrid loop lowers θ until the energy stops falling."),
      S(["gd", "corr"], "The gain over Hartree–Fock is the correlation energy (सहसंबंध ऊर्जा). It grows as bonds stretch: " + f((C.curve || []).slice(-1)[0] && C.curve.slice(-1)[0].corr_mHa, 1) + " mHa for H₂ at 2.5 Å."),
      S(["corr", "fe"], "The same method on the enzyme that fixes nitrogen needs fault-tolerant machines that do not exist yet.")],
  };

  window.AVIQ_FLOWS = Object.assign(window.AVIQ_FLOWS || {}, F);
})();
