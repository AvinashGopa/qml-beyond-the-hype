/* Session 1 · Building blocks: interactive flowcharts (theory and notebook steps).
   Numbers come from the executed notebooks and the speaker's results via window.S1_DATA (docs/assets/s1_data.js,
   written by scripts/s1_make_data.py). */
(function () {
  const N = (id, x, y, label, kind, detail, sub, w, h) => ({ id, x, y, label, kind, detail, sub, w, h });
  const E = (from, to, label, extra) => Object.assign({ from, to, label }, extra || {});
  const S = (on, text) => ({ on, text });
  const D = window.S1_DATA || {};
  const K = name => { const r = D.k || {}; return name in r ? r[name] : "…"; };
  const LEC = D.lecture || {};
  const sd = n => { const v = (LEC.shots_sd_observed || {})[String(n)]; return v === undefined ? "…" : v.toFixed(4); };
  const hb = (name, f) => { const v = (D.hb || {})[name]; return v ? v[f || "mean"].toFixed(3) : "…"; };
  const km = name => { const v = (D.hb_km || {})[name]; return v === undefined ? "…" : v.toFixed(2); };
  const F = {};

  // ------------------------------------------------------------------ A2 the life of one shot
  F.shot = {
    title: "The life of one shot, and how many shots make an estimate", w: 960, h: 285,
    nodes: [
      N("prep", 80, 75, "Prepare |0⟩", "data", "Every qubit starts in |0⟩ (the north pole of the Bloch sphere). On hardware this is a reset; in a simulator it is the vector [1, 0].", "reset", 120),
      N("gates", 245, 75, "Apply the gates", "process", "The circuit's gates change the amplitudes: here RY(θ) with θ = 66.4°, so that P(1) = sin²(θ/2) = 0.3. On hardware every gate adds a little noise.", "RY(θ), H, CNOT …", 140),
      N("meas", 415, 75, "Measure", "model", "The qubit gives ONE random outcome, 0 or 1, with probabilities |α|² and |β|². The superposition is destroyed: the state is now just 0 or 1.", "one random bit", 130),
      N("again", 415, 215, "Repeat n times", "decision", "To sample again you must prepare and run the whole circuit again. Each repetition is a shot; n shots = a sample of size n.", "", 150, 74),
      N("count", 600, 75, "Count", "process", "k ones out of n shots. In Qiskit this is the counts dictionary, e.g. {'0': 690, '1': 310}.", "k of n", 120),
      N("est", 770, 75, "Estimate p̂ = k/n", "output", "The estimate of P(1). For expectation values: ⟨Z⟩ = 1 − 2p̂.", "and ⟨Z⟩ = 1 − 2p̂", 150),
      N("se", 770, 215, "Error bar", "warn", "SE = √(p(1−p)/n), like a survey. Four times the shots halve the error. Report the shots with every result.", "√(p(1−p)/n)", 150),
    ],
    edges: [E("prep", "gates"), E("gates", "meas"), E("meas", "count"), E("meas", "again", "next shot", { dashed: true }),
      E("again", "prep", "", { dashed: true, via: [[80, 215]] }), E("count", "est"), E("est", "se")],
    steps: [S(["prep"], "Start every shot from |0⟩."),
      S(["prep", "gates"], "Apply the circuit. RY(66.4°) sets the amplitudes to √0.7 and √0.3."),
      S(["gates", "meas"], "Measure: one random 0 or 1. The amplitudes themselves are never seen."),
      S(["meas", "again", "prep"], "To get another sample, prepare and run the circuit again: that is the next shot."),
      S(["meas", "count"], "After n shots, count the ones."),
      S(["count", "est"], "The fraction of ones estimates P(1). The speaker's 2000-shot run gave " + (LEC.anim_shots_final_estimate || "…") + " for a true 0.3."),
      S(["est", "se"], "Its error is √(p(1−p)/n): observed SD " + sd(100) + " at 100 shots and " + sd(10000) + " at 10 000 (speaker's Qiskit run, 40 repeats). Our NumPy run: " + K("sd100_ours") + " and " + K("sd10k_ours") + ".")],
  };

  // ------------------------------------------------------------------ A8 the hybrid loop
  F.hybrid = {
    title: "The hybrid loop: a quantum circuit evaluates, a classical computer learns", w: 980, h: 350,
    nodes: [
      N("data", 80, 110, "Field data x", "data", "Four numbers per field: temperature, humidity, soil pH, rainfall. Scaled to angles in [0, π] with a scaler fitted on the training fields only.", "4 features → [0, π]", 130),
      N("enc", 245, 110, "Encode", "process", "Angle encoding: RY(x_k) on qubit k. After this step alone, ⟨Z_k⟩ = cos x_k.", "RY(x_k) on qubit k", 130),
      N("circ", 420, 110, "Trainable circuit U(θ)", "ai", "Layers of RZ(φ) and RY(θ) on every qubit and a ring of CNOTs. Notebook 2: 2 layers, 16 angles + 1 bias = " + K("n_params") + " parameters.", "rotations + CNOT ring", 160),
      N("meas", 600, 110, "Measure ⟨Z⟩", "model", "Average ⟨Z⟩ of the 4 qubits plus a bias: a score between −1 (jute) and +1 (rice). On hardware it is estimated from shots.", "score ŷ", 130),
      N("loss", 790, 110, "Loss", "process", "Mean squared error between the score and the label (±1). Computed on an ordinary computer.", "mean (ŷ − y)²", 130),
      N("grad", 790, 265, "Gradient by parameter shift", "process", "For each angle run the circuit twice, shifted by ±π/2: exact slopes from circuit runs. " + K("n_runs") + " runs per field for one gradient.", "± π/2 shifts", 170),
      N("opt", 500, 265, "Optimiser updates θ", "decision", "Adam (or COBYLA, which needs no gradient) takes a small step that lowers the loss. Then the loop runs again.", "", 170, 76),
      N("eval", 200, 265, "Evaluate honestly", "warn", "After training: test fields never seen, 5 splits, tuned classical baselines, ablation. Notebook 2: VQC " + K("vqc_mean") + " ± " + K("vqc_sd") + ", random forest " + K("rf_mean") + " ± " + K("rf_sd") + ".", "", 160),
    ],
    edges: [E("data", "enc"), E("enc", "circ"), E("circ", "meas"), E("meas", "loss"), E("loss", "grad"), E("grad", "opt"),
      E("opt", "circ", "new θ", { via: [[420, 265]] }), E("opt", "eval", "done", { dashed: true })],
    steps: [S(["data", "enc"], "Turn each field's four numbers into four rotation angles."),
      S(["enc", "circ"], "Apply the trainable rotations and the CNOT ring: the only part that needs a quantum computer (with the encoding and measurement)."),
      S(["circ", "meas"], "Measure ⟨Z⟩: the circuit's score for this field."),
      S(["meas", "loss"], "Compare the scores with the labels: the loss."),
      S(["loss", "grad"], "Get the slope of the loss for every angle with the parameter-shift rule (exact: it matched finite differences to " + K("ps_fd_diff") + ")."),
      S(["grad", "opt", "circ"], "The optimiser nudges the angles and the loop repeats: 30 epochs × 8 mini-batches in Notebook 2."),
      S(["opt", "eval"], "Finally test on unseen fields against classical baselines. Hands-on B: VQC " + hb("VQC (4 qubits, 2 layers)") + ", random forest " + hb("Random forest") + ".")],
  };

  // ------------------------------------------------------------------ A9 the quantum-kernel SVM
  F.qkernel = {
    title: "Quantum-kernel SVM: the circuit only measures similarity", w: 980, h: 330,
    nodes: [
      N("pairs", 80, 120, "Pairs of fields", "data", "For every pair of training fields (x, x′). 80 fields: 80 × 79 / 2 = 3160 distinct pairs; the diagonal is always 1.", "x and x′", 120),
      N("enc", 240, 120, "Encode x", "process", "Feature map U(x), e.g. the IQP map: angles plus phases from products x_j·x_k.", "U(x)", 120),
      N("unenc", 400, 120, "Un-encode x′", "process", "Apply the inverse map U†(x′). If x′ = x the circuit returns exactly to |0000⟩.", "U†(x′)", 120),
      N("p0", 570, 120, "P(0000)", "model", "Measure and count how often all qubits read 0: k(x, x′) = |⟨φ(x′)|φ(x)⟩|². On hardware it is an estimate from shots.", "= k(x, x′)", 130),
      N("mat", 740, 120, "Kernel matrix", "output", "All similarities in one symmetric matrix. Hands-on B's mean similarities: rice–rice " + km("rice_rice") + ", jute–jute " + km("jute_jute") + ", rice–jute " + km("rice_jute") + ".", "n × n, 1 on the diagonal", 140),
      N("svm", 740, 260, "Ordinary SVM", "process", "A classical support vector machine trained on the precomputed kernel. New fields need their similarity to every training field.", "kernel='precomputed'", 150),
      N("cmp", 470, 260, "Compare with RBF-SVM", "warn", "Same splits, same features. Hands-on B: quantum-kernel SVM " + hb("Quantum-kernel SVM") + " ± " + hb("Quantum-kernel SVM", "sd") + " vs RBF-SVM " + hb("SVM (RBF kernel)") + " ± " + hb("SVM (RBF kernel)", "sd") + ".", "", 160),
    ],
    edges: [E("pairs", "enc"), E("enc", "unenc"), E("unenc", "p0"), E("p0", "mat"), E("mat", "svm"), E("svm", "cmp")],
    steps: [S(["pairs"], "Take two fields."),
      S(["pairs", "enc"], "Encode the first with the feature map."),
      S(["enc", "unenc"], "Run the second field's encoding backwards."),
      S(["unenc", "p0"], "The probability of reading all zeros is their similarity: 1 for identical fields, near 0 for very different ones."),
      S(["p0", "mat"], "Repeat for every pair: the kernel matrix. Same-crop pairs are more alike on average."),
      S(["mat", "svm"], "Hand the matrix to a normal SVM."),
      S(["svm", "cmp"], "Judge it against a classical kernel on the same splits: here the classical RBF kernel is better.")],
  };

  // ------------------------------------------------------------------ Notebook 1 the simulator
  F.sim_nb = {
    title: "Notebook 1: a state-vector simulator in four ideas", w: 960, h: 300,
    nodes: [
      N("ket", 85, 110, "State = vector", "data", "One qubit: 2 complex amplitudes. n qubits: 2ⁿ. |0⟩ = [1, 0].", "np.array([1, 0])", 130),
      N("gate", 255, 110, "Gate = matrix", "process", "X, H, RY(θ), RZ(φ) are 2 × 2 unitary matrices; CNOT is 4 × 4. Applying a gate is U @ psi.", "U @ psi", 130),
      N("kron", 425, 110, "Many qubits = kron", "process", "Two qubits: np.kron(a, b). A gate on qubit 0 of 2: np.kron(U, I). Qubit 0 is the left bit.", "np.kron", 140),
      N("prob", 600, 110, "Probabilities", "model", "P(outcome) = |amplitude|². They add to 1 because every gate is unitary.", "|amp|²", 130),
      N("shots", 775, 110, "Shots", "output", "rng.choice draws outcomes with these probabilities: counts, estimates, error bars.", "rng.choice", 130),
      N("mem", 600, 240, "Memory 16 · 2ⁿ", "warn", "The vector doubles with every qubit: " + K("mem30") + " for 30 qubits, " + K("mem50") + " for 50.", "", 150),
      N("check", 775, 240, "Check with Qiskit", "ai", "The same Bell circuit in Qiskit gives the same state vector (" + K("qiskit_agrees") + ").", "", 140),
    ],
    edges: [E("ket", "gate"), E("gate", "kron"), E("kron", "prob"), E("prob", "shots"), E("kron", "mem", "", { dashed: true }), E("shots", "check", "", { dashed: true })],
    steps: [S(["ket"], "A state is a vector of amplitudes."), S(["ket", "gate"], "A gate is a matrix; apply it with @."),
      S(["gate", "kron"], "Join qubits with the Kronecker product."), S(["kron", "prob"], "Square the amplitudes to get probabilities."),
      S(["prob", "shots"], "Sample shots: H, H gave " + K("hh0") + " zeros of 1000; the Bell state " + K("bell00") + " × 00 and " + K("bell11") + " × 11."),
      S(["kron", "mem"], "The price: memory doubles with every qubit."), S(["shots", "check"], "Cross-check with Qiskit.")],
  };

  // ------------------------------------------------------------------ Notebook 2 the classifier
  F.vqc_nb = {
    title: "Notebook 2: from four field numbers to an honest comparison", w: 980, h: 310,
    nodes: [
      N("data", 80, 110, "200 fields", "data", "100 rice + 100 jute rows of the Crop Recommendation data; temperature, humidity, pH, rainfall.", "as Hands-on B", 120),
      N("split", 230, 110, "Split and scale", "process", "80 train / 120 test, stratified, seeds 0-4. MinMax to [0, π] fitted on the training rows only.", "no leakage", 130),
      N("sim", 390, 110, "Batched simulator", "process", "Reshape the 16 amplitudes per field; mix along one qubit's axis; CNOT = permutation.", "4 qubits, many fields", 140),
      N("vqc", 555, 110, "VQC", "ai", "Angle encoding → 2 × (RZ, RY, CNOT ring) → average ⟨Z⟩ + bias. " + K("n_params") + " parameters.", "", 120),
      N("train", 715, 110, "Train", "process", "Parameter-shift gradients, Adam, 30 epochs, batches of 10. Split 0: test accuracy " + K("vqc0_test") + ".", "parameter shift + Adam", 140),
      N("bench", 880, 110, "Benchmark", "output", "5 splits, mean ± SD vs logistic regression, RBF-SVM and random forest; ablation without CNOTs.", "mean ± SD", 120),
      N("map", 715, 245, "Decision map", "output", "Output over rainfall × humidity: the boundary sits near " + K("rain_cut") + " mm of rainfall.", "", 140),
      N("bp", 880, 245, "Barren plateau", "warn", "Gradient variance shrinks " + K("bp_factor") + "× per extra qubit in random circuits.", "", 120),
    ],
    edges: [E("data", "split"), E("split", "sim"), E("sim", "vqc"), E("vqc", "train"), E("train", "bench"), E("train", "map", "", { dashed: true }), E("bench", "bp", "", { dashed: true })],
    steps: [S(["data", "split"], "Same rows and splits as Hands-on B, scaler fitted on training rows only."),
      S(["split", "sim"], "A simulator that handles a whole batch of fields at once."),
      S(["sim", "vqc"], "Build the variational classifier."), S(["vqc", "train"], "Train it with exact parameter-shift gradients."),
      S(["train", "bench"], "Compare honestly: VQC " + K("vqc_mean") + " ± " + K("vqc_sd") + ", random forest " + K("rf_mean") + " ± " + K("rf_sd") + ", without CNOTs " + K("noent_mean") + "."),
      S(["train", "map"], "Look at what it learned."), S(["bench", "bp"], "And why bigger random circuits would not help.")],
  };

  window.AVIQ_FLOWS = Object.assign(window.AVIQ_FLOWS || {}, F);
})();
