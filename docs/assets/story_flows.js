/* Story page ("Why quantum, why quantum machine learning, and what impact"): interactive flowcharts.
   Numbers come from window.STORY_DATA.keys (docs/assets/story_data.js, written by scripts/story_precompute.py). */
(function () {
  const N = (id, x, y, label, kind, detail, sub, w, h) => ({ id, x, y, label, kind, detail, sub, w, h });
  const E = (from, to, label, extra) => Object.assign({ from, to, label }, extra || {});
  const S = (on, text) => ({ on, text });
  const K = (window.STORY_DATA || {}).keys || {};
  const pc = (v, d) => (100 * v).toFixed(d === undefined ? 1 : d) + " %";
  const hb = K.hb || {};
  const F = window.AVIQ_FLOWS = window.AVIQ_FLOWS || {};

  // ------------------------------------------------------------------ chapter 5: the hybrid quantum-classical loop
  F.story_hybrid = {
    title: "The hybrid loop: a quantum circuit evaluates, a classical computer trains", w: 960, h: 360,
    nodes: [
      N("data", 80, 90, "Data x", "data", "One row of ordinary (classical) data: for Hands-on B, temperature, humidity, pH and rainfall of a field, scaled to angles.", "weather, soil", 130),
      N("enc", 250, 90, "Encode", "process", "Feature encoding (विशेषता कूटन): each value becomes a rotation, e.g. R<sub>Y</sub>(x<sub>k</sub>) on qubit k. This step decides what the model can ever see, and for big data it can cost more than the whole computation.", "R_Y(x_k) on qubit k", 140),
      N("circ", 440, 90, "Trainable circuit U(θ)", "ai", "A variational circuit (परिवर्तनशील परिपथ): layers of rotations with adjustable angles θ, plus entangling gates. In Hands-on B: 4 qubits, 2 layers, " + (K.hb_params || "25") + " trainable numbers.", "rotations + entanglers", 170),
      N("meas", 640, 90, "Measure (shots)", "process", "Run the circuit many times and average the ±1 readings to estimate ⟨Z⟩. Measurement (मापन) is sampling (प्रतिचयन): the estimate has a standard error of about 1/√shots.", "shots → ⟨Z⟩", 150),
      N("pred", 840, 90, "Prediction ŷ", "output", "⟨Z⟩ lies between −1 and +1; for the rice/jute classifier, positive means rice and negative means jute.", "sign of ⟨Z⟩", 140),
      N("loss", 840, 250, "Loss(y, ŷ)", "decision", "Compare the prediction with the true label (squared error or cross-entropy), averaged over a batch of training rows.", "", 150, 70),
      N("grad", 600, 250, "Gradients by parameter shift", "process", "For each angle, run the circuit twice more at θ ± π/2: the difference divided by 2 is the exact gradient. This works on real hardware, but costs 2 extra circuits per parameter.", "2 extra runs per θ", 190),
      N("opt", 360, 250, "Classical optimiser", "model", "An ordinary computer (Adam, COBYLA, …) updates θ to lower the loss, exactly as in neural-network training.", "Adam · COBYLA", 170),
      N("bp", 120, 250, "Watch out: flat landscape", "warn", "In large random circuits the gradients become exponentially small (barren plateau, बंजर पठार); the optimiser then sees only shot noise (Chapter 6).", "barren plateau", 170),
    ],
    edges: [E("data", "enc"), E("enc", "circ"), E("circ", "meas"), E("meas", "pred"), E("pred", "loss"), E("loss", "grad"), E("grad", "opt"),
      E("opt", "circ", "new θ", { via: [[440, 190]] }), E("opt", "bp", "", { dashed: true })],
    steps: [
      S(["data"], "Start with ordinary farm data: one row of four numbers per field."),
      S(["data", "enc"], "Encode the numbers as rotation angles. This is the only door through which the data enters the quantum computer."),
      S(["enc", "circ"], "Apply a circuit with adjustable angles θ: the quantum part of the model."),
      S(["circ", "meas"], "Measure many times. The answer is a statistic, with shot noise."),
      S(["meas", "pred", "loss"], "Turn ⟨Z⟩ into a prediction and score it against the true label."),
      S(["loss", "grad"], "Get gradients with the parameter-shift rule: two extra circuit runs per angle."),
      S(["grad", "opt", "circ"], "A classical optimiser updates θ and the loop repeats, often hundreds of times."),
      S(["opt", "bp"], "If the circuit is large and random, gradients vanish (barren plateau). Small, structured circuits avoid this, but may then be easy to simulate classically."),
      S(["data", "enc", "circ", "meas", "pred", "loss", "grad", "opt"], "Result in Hands-on B: the VQC reached " + (hb["VQC (4 qubits, 2 layers)"] || 0).toFixed(3) + " accuracy; a random forest on the same four features reached " + (hb["Random forest"] || 0).toFixed(3) + "."),
    ],
  };

  // ------------------------------------------------------------------ chapter 6: how to read a "quantum beats classical" claim
  F.story_claim = {
    title: "Reading a “quantum beats classical” claim: five questions before you believe it", w: 1040, h: 390,
    nodes: [
      N("claim", 80, 70, "The claim", "data", "“Our quantum model beats the CNN by 8 points on crop images.” A typical headline in agricultural QML papers.", "quantum > classical", 140),
      N("tuned", 270, 70, "Were the baselines tuned?", "decision", "Was the classical model given the same tuning budget, the same features and a fair training recipe? In Case study 2, simply training the paper's own CNN like the quantum one lifted it from " + pc(K.cs2b_cnn_paper || 0) + " to " + pc(K.cs2b_cnn_adam || 0) + ".", "", 182, 84),
      N("splits", 480, 70, "Several splits or seeds?", "decision", "One lucky split proves nothing. Ask for mean ± SD over repeats, and a paired test (McNemar, Wilcoxon). 120 test samples at 90 % accuracy have a standard error of about 2.7 points.", "", 182, 84),
      N("load", 690, 70, "Is data loading counted?", "decision", "Many speed-up proofs assume the data already sits in a quantum memory (QRAM). Getting real data in, and results out, can cost as much as the classical computation (Aaronson 2015).", "", 182, 84),
      N("label", 900, 70, "Simulator or hardware?", "decision", "Exact simulation, noisy simulation and real hardware give different numbers. Shots and noise must be reported.", "", 182, 84),
      N("simple", 900, 240, "Is a simple model better?", "decision", "Always add logistic regression and an ordinary modern model. In Case study 3, logistic regression with 9 weights beat the QCNN on " + (K.cs3_lr_beats || "all") + " of " + (K.cs3_n_tasks || 6) + " crop-image tasks.", "", 182, 84),
      N("qdata", 650, 240, "Is the data quantum?", "decision", "Theory gives the clearest advantage when the data itself comes from a quantum system, such as entangled sensors (Huang et al. 2021, 2022). Case study 2 Part A is a simulated example.", "", 182, 84),
      N("weak", 370, 240, "Not yet convincing", "warn", "If any answer is no, treat the claim as unproven. Many published agri-QML wins disappear under these checks.", "replicate first", 170),
      N("strong", 370, 340, "A credible result", "output", "Tuned baselines, repeats, honest costs, labelled hardware and a reason rooted in physics: worth building on.", "", 170, 60),
    ],
    edges: [E("claim", "tuned"), E("tuned", "splits", "yes"), E("splits", "load", "yes"), E("load", "label", "yes"), E("label", "simple", "yes"),
      E("simple", "qdata", "no"), E("qdata", "strong", "yes", { via: [[650, 340]] }), E("tuned", "weak", "no", { dashed: true, via: [[270, 240]] }),
      E("simple", "weak", "yes", { dashed: true, via: [[900, 308], [510, 308], [510, 240]] })],
    steps: [
      S(["claim"], "Start from the headline."),
      S(["claim", "tuned"], "First question: were the classical baselines tuned as carefully as the quantum model?"),
      S(["tuned", "splits"], "Second: were the results repeated over several splits or seeds, with a statistical test?"),
      S(["splits", "load"], "Third: does the speed-up survive the cost of loading the data?"),
      S(["load", "label"], "Fourth: is it a simulator, a noisy simulator or real hardware, and how many shots?"),
      S(["label", "simple"], "Fifth: does a simple classical model already do as well? Logistic regression is the cheapest sanity check."),
      S(["simple", "qdata", "strong"], "If the data are quantum and everything else holds, the claim is credible."),
      S(["tuned", "simple", "weak"], "A single “no” is enough to treat the claim as unproven until it is replicated."),
    ],
  };
})();
