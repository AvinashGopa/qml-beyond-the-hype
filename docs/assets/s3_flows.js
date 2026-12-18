/* Case studies page: interactive flowcharts. Numbers come from window.S3_DATA.k (docs/assets/s3_data.js,
   written by scripts/s3_export.py from the speaker's result files). */
(function () {
  const N = (id, x, y, label, kind, detail, sub, w, h) => ({ id, x, y, label, kind, detail, sub, w, h });
  const E = (from, to, label, extra) => Object.assign({ from, to, label }, extra || {});
  const S = (on, text) => ({ on, text });
  const k = (window.S3_DATA || {}).k || { cs1: {}, cs2: {}, cs3: {}, cs4: {} };
  const c1 = k.cs1, c2 = k.cs2, c3 = k.cs3, c4 = k.cs4 || {};
  const F = {};

  // ------------------------------------------------------------------ the 7-point checklist
  F.s3_check = {
    title: "Reading a 'quantum beats classical' claim: the seven checks, plus one question about the data", w: 960, h: 300,
    nodes: [
      N("claim", 80, 70, "The claim", "data", "A paper or a vendor says: 'our quantum model beats classical machine learning on crop / climate data'.", "quantum wins", 130),
      N("c1", 250, 70, "1 · Tuned baselines", "process", "Compare with <b>tuned</b> classical models on the same features: logistic regression, RBF-SVM, random forest, gradient boosting. Case study 2B: the classical CNN was trained with a slow optimiser; trained like the quantum model it won.", "same features", 150),
      N("c2", 430, 70, "2 · Seeds and splits", "process", "Repeat over several splits or seeds and report mean ± SD or a confidence interval. Case study 3 uses 10 repeats; one lucky split proves nothing.", "mean ± SD", 150),
      N("c3", 610, 70, "3 · A statistical test", "process", "Test the difference: McNemar's test, paired tests over folds, Diebold–Mariano for forecasts, Friedman + Wilcoxon–Holm across tasks (Case study 1).", "McNemar · DM · Wilcoxon", 160, 66),
      N("c4", 800, 70, "4 · Shots, simulation or hardware?", "warn", "Report the shot budget and say whether the numbers come from exact simulation, noisy simulation or real hardware. All three case studies are simulations.", "label it", 170, 70),
      N("c5", 800, 220, "5 · Ablate", "process", "Remove the quantum part: no entanglement, fewer layers, a classical layer of the same shape, a classical model with the same parameter count. In 2B, a softmax twin of the circuit fell to 46.5 %.", "same parameter count", 160),
      N("c6", 610, 220, "6 · Count the cost", "process", "Parameters, shots and wall-clock time, honestly. The quantum reservoir tied an LSTM with " + c1.lstm_ratio + " times fewer trained weights: a real, narrow, cost result.", "weights · shots · time", 150),
      N("c7", 430, 220, "7 · Release code and data", "output", "Anyone must be able to rerun every number. All three case studies here come with Colab notebooks and public data.", "rerun it", 150),
      N("born", 250, 220, "Was the data born quantum?", "decision", "The extra question from Case study 2: on classical data (weather tables, images) no advantage survived fair baselines; on data born in quantum sensors the entangled network won in simulation.", "", 170, 84),
      N("verdict", 80, 220, "Verdict", "output", "Only now decide: 'wins', 'ties', 'loses' or 'not reproduced'. Claim only what the evidence supports.", "with limits stated", 120),
    ],
    edges: [E("claim", "c1"), E("c1", "c2"), E("c2", "c3"), E("c3", "c4"), E("c4", "c5"), E("c5", "c6"), E("c6", "c7"), E("c7", "born"), E("born", "verdict")],
    steps: [S(["claim"], "Start from the claim, not from the conclusion you hope for."),
      S(["claim", "c1"], "Check 1: were the classical models tuned as carefully as the quantum one?"),
      S(["c1", "c2"], "Check 2: several seeds or splits, with the spread reported."),
      S(["c2", "c3"], "Check 3: is the difference statistically significant?"),
      S(["c3", "c4"], "Check 4: shots stated, and simulation vs hardware labelled."),
      S(["c4", "c5"], "Check 5: an ablation that removes the quantum ingredient."),
      S(["c5", "c6"], "Check 6: cost in parameters, shots and time."),
      S(["c6", "c7"], "Check 7: code and data released."),
      S(["c7", "born", "verdict"], "Finally: was the data quantum to begin with? Then give the verdict.")],
  };

  // ------------------------------------------------------------------ CS1 quantum reservoir
  F.s3_cs1 = {
    title: "Case study 1: the quantum reservoir pipeline and the fair contest", w: 980, h: 330,
    nodes: [
      N("data", 80, 70, "Public data", "data", "NASA POWER daily weather (MERRA-2) for six Vidarbha district headquarters, 2001–2025, and the NOAA Niño-3.4 monthly anomaly.", "NASA POWER · NOAA", 130),
      N("et0", 245, 70, "FAO-56 ET₀", "process", "Daily reference evapotranspiration from temperature, humidity, wind and radiation with the FAO-56 Penman–Monteith equation (Allen et al. 1998).", "mm per day", 130),
      N("split", 410, 70, "Train · validate · test", "process", "ET₀: train 2001–2016, choose settings on 2017–2019, test once on 2020–2025. Niño-3.4: train to 1999, validate 2000–2009, test 2010–2025.", "test opened once", 150),
      N("enc", 585, 70, "Reset qubit 0", "ai", "Each day the input s<sub>t</sub> ∈ [0, 1] is written into qubit 0: |ψ⟩ = √(1−s)|0⟩ + √s|1⟩. The other qubits keep a fading memory of past days.", "encode today's value", 140),
      N("evo", 755, 70, "Random Ising evolution", "ai", "Six qubits evolve under a fixed, random transverse-field Ising Hamiltonian for time τ, split into V slices. Nothing here is trained.", "6 qubits · fixed", 150),
      N("meas", 900, 175, "Measure ⟨Z⟩, ⟨ZZ⟩", "ai", "After each slice: ⟨Z<sub>i</sub>⟩ and ⟨Z<sub>i</sub>Z<sub>j</sub>⟩, n(n+1)/2 = 21 numbers for 6 qubits. 12 slices give 252 features (124–760 over the tuned settings). Exact density-matrix simulation in NumPy.", "21 × V features", 140, 62),
      N("ridge", 755, 270, "Ridge read-out", "model", "The only trained part: a straight line fitted in closed form, ŷ = w·x. Median " + c1.w_qrc + " trained weights. No gradient descent, so no barren plateau.", "closed form", 150),
      N("esp", 585, 270, "Memory check", "warn", "A reservoir must forget its starting state (echo-state property). " + c1.esp_qrc_pct + " % of random quantum settings failed this test, against " + c1.esp_esn_pct + " % for the classical ESN.", "fading memory", 140),
      N("rivals", 410, 270, "10 rival models", "process", "VQR, ESN, LSTM, MLP, random forest, gradient boosting, SVR, ridge, persistence, climatology: same inputs, 20 random settings each, chosen on the validation years.", "same tuning budget", 150),
      N("stats", 230, 270, "21 tasks, 5 seeds, tests", "output", "6 sites × 3 leads + Niño-3.4 × 3 leads. Diebold–Mariano per task; Friedman and Wilcoxon–Holm across tasks. Quantum reservoir: best on " + c1.qrc_task_wins + " of 21, 8th of 11.", "verdict", 160),
    ],
    edges: [E("data", "et0"), E("et0", "split"), E("split", "enc"), E("enc", "evo"), E("evo", "meas"), E("meas", "ridge"), E("ridge", "esp", "", { dashed: true }),
      E("esp", "rivals"), E("rivals", "stats")],
    steps: [S(["data", "et0"], "Real public data; ET₀ computed with the FAO-56 equation."),
      S(["et0", "split"], "Split by time: the test years stay closed until every choice is frozen."),
      S(["split", "enc", "evo"], "Each day: write today's value into qubit 0, let the fixed quantum system stir it."),
      S(["evo", "meas"], "Measure many simple averages: these are the features."),
      S(["meas", "ridge"], "Fit only a straight line on top."),
      S(["ridge", "esp"], "Check that the reservoir forgets its start; half of the random quantum designs do not."),
      S(["esp", "rivals", "stats"], "Ten rivals with the same budget, 21 tasks, 5 seeds, proper tests.")],
  };

  // ------------------------------------------------------------------ CS2 part A sensor network
  F.s3_cs2a = {
    title: "Case study 2A: two ways to read the same quantum gravity sensors (simulation)", w: 960, h: 330,
    nodes: [
      N("field", 80, 165, "Field with an aquifer", "data", "A buried water body makes a tiny bump in gravity; the local geology adds an unknown regional tilt. Question: is the aquifer under the west or the east half of a 1-km line?", "simulated surveys", 130),
      N("phase", 250, 165, "Phase on each sensor", "ai", "Each of M = 4, 8 or 16 sensor qubits picks up a small phase φ<sub>m</sub> proportional to local gravity.", "φ₁ … φ_M", 140),
      N("choice", 420, 165, "Entangle first?", "decision", "Same qubits, same sensing time, same number of shots per survey. The only difference is how the qubits are read.", "", 140, 80),
      N("ind", 590, 70, "Read each qubit alone", "process", "Every qubit is a separate Ramsey sensor: M bits per shot, P(1) = ½(1 + η sin φ<sub>m</sub>). Each adds its own shot noise: the standard quantum limit.", "M bits per shot", 150),
      N("cml", 780, 70, "7 tuned classical models", "model", "Logistic regression, LDA, linear SVM, RBF-SVM, random forest, gradient boosting and a neural network, each tuned on a grid; they may even train on noise-free features.", "best of seven", 160),
      N("ghz", 590, 260, "GHZ + trained weights", "ai", "Qubits entangled in a GHZ state; qubit m adds c<sub>m</sub> φ<sub>m</sub>. The weights c<sub>m</sub> and offset b are trained on simulated surveys, like a variational classifier.", "c₁ … c_M", 150),
      N("one", 780, 260, "One bit per shot", "output", "The phases add inside the quantum state: P(1) = ½[1 + η<sup>M</sup> sin(Σ c<sub>m</sub>φ<sub>m</sub> + b)]; majority vote over the shots. Only one noise: the Heisenberg limit.", "majority vote", 150),
      N("deco", 905, 165, "Decoherence", "warn", "A GHZ state loses coherence M times faster (η<sup>M</sup>). At 256 shots, 16 qubits stay ahead only above about " + Math.round(100 * (c2.eta_cross || {})["16"]) + " % coherence per qubit.", "η^M", 100, 70),
    ],
    edges: [E("field", "phase"), E("phase", "choice"), E("choice", "ind", "no"), E("ind", "cml"), E("choice", "ghz", "yes"), E("ghz", "one"),
      E("one", "deco", "", { dashed: true }), E("cml", "deco", "", { dashed: true })],
    steps: [S(["field", "phase"], "Gravity becomes a small phase on each sensor qubit."),
      S(["phase", "choice"], "Same hardware budget on both sides; only the read-out differs."),
      S(["choice", "ind", "cml"], "Classical route: read every qubit, feed the bits to the best of seven tuned models."),
      S(["choice", "ghz", "one"], "Quantum route: entangle, weight, add the phases inside the state, read one qubit."),
      S(["one", "cml", "deco"], "Quantum won all " + c2.n_q_wins + " of " + c2.n_settings + " settings, until decoherence takes the edge away.")],
  };

  // ------------------------------------------------------------------ CS2 part B EuroSAT replica
  F.s3_cs2b = {
    title: "Case study 2B: the hybrid quantum CNN of Sebastianelli et al. (2022) and our controls", w: 960, h: 320,
    nodes: [
      N("img", 75, 80, "EuroSAT image", "data", "27 000 Sentinel-2 tiles, 64 × 64 pixels, RGB, 10 land-use classes (annual crop, permanent crop, pasture, forest, river, residential and others).", "64 × 64 RGB", 120),
      N("cnn", 230, 80, "Small CNN", "process", "Three convolution + pooling layers, then a dense layer that squeezes the image to 8 numbers, mapped to angles by π·tanh.", "8 angles", 130),
      N("qc", 400, 80, "4-qubit circuit", "ai", "H on all qubits → RY(θ₀…θ₃) → six CNOTs → RY(θ₄…θ₇) → probabilities of the 16 outcomes. Simulated exactly.", "16 probabilities", 140),
      N("fc", 565, 80, "Linear layer", "process", "A final layer maps the 16 probabilities to the 10 classes.", "10 classes", 120),
      N("claim", 760, 80, "Paper: 92 % vs 83 %", "warn", "Reported in IEEE JSTARS: hybrid quantum 92 %, classical CNN 83 %.", "the claim", 150),
      N("code", 760, 250, "Read the code", "decision", "Quantum side trained with Adam; classical baseline with plain SGD at learning rate 0.0002; stopping decided on the test images; 25 epochs in code, 50 in the text.", "", 170, 84),
      N("rep", 565, 250, "Replica, 3 repeats", "output", "Authors' classical recipe reproduced (" + c2.b_sgd + " %); hybrid quantum not reproduced (" + c2.b_q50 + " %, 50 epochs).", "", 140),
      N("ctrl", 390, 250, "Controls", "model", "Same CNN trained like the quantum one (Adam): " + c2.b_adam50 + " %. Softmax twin of the circuit: " + c2.b_twin + " %. Ordinary modern CNN with batch norm: " + c2.b_strong + " %.", "fair baselines", 150),
      N("verd", 210, 250, "Verdict", "output", "Not reproduced. The circuit is a well-behaved layer, but not better than a classical CNN trained the same way.", "classical data", 130),
    ],
    edges: [E("img", "cnn"), E("cnn", "qc"), E("qc", "fc"), E("fc", "claim"), E("claim", "code"), E("code", "rep"), E("rep", "ctrl"), E("ctrl", "verd")],
    steps: [S(["img", "cnn"], "A small CNN squeezes each image to 8 numbers."),
      S(["cnn", "qc", "fc"], "A 4-qubit circuit turns them into 16 probabilities; a last layer picks the class."),
      S(["fc", "claim"], "The published claim: 92 % against 83 %."),
      S(["claim", "code"], "Read the public code: the two sides were not trained alike."),
      S(["code", "rep"], "Rebuild it and run it three times."),
      S(["rep", "ctrl", "verd"], "Add the controls the paper did not have, then decide.")],
  };

  // ------------------------------------------------------------------ CS3 QCNN
  F.s3_cs3 = {
    title: "Case study 3: the 8-qubit quantum CNN of Hur, Kim & Park (2022) against its rivals", w: 960, h: 330,
    nodes: [
      N("img", 75, 70, "Crop image", "data", "EuroSAT Sentinel-2 tiles (annual crop, permanent crop, pasture, herbaceous vegetation, forest) and iBean field photos of bean leaves (healthy, angular leaf spot, rust). Six yes/no tasks.", "satellite · field", 120),
      N("pca", 225, 70, "PCA → 8 numbers", "process", "Principal component analysis fitted on the training images only keeps 8 numbers per image: the bottleneck of an 8-qubit circuit.", "same 8 for everyone", 140),
      N("enc", 385, 70, "Angle encoding", "ai", "Each number becomes a rotation RY(x<sub>j</sub>) on qubit j.", "8 qubits", 120),
      N("conv", 540, 70, "Convolution U", "ai", "One shared two-qubit block (SU(4), 15 parameters) applied to every neighbouring pair: the quantum version of sliding a filter.", "shared weights", 130),
      N("pool", 700, 70, "Pooling V", "ai", "Controlled rotations pass information on and drop half of the qubits: 8 → 4 → 2 → 1 over three rounds.", "8 → 4 → 2 → 1", 130),
      N("out", 870, 70, "Measure one qubit", "output", "The probability of the last qubit gives the label. 51 trainable numbers in total (12 to 51 over the ansätze).", "51 weights", 130),
      N("tiny", 700, 250, "Tiny CNNs, 26 / 44 weights", "model", "The authors' deliberately tiny 1-D CNNs on the same 8 numbers, same 200 steps of 25 images. Their Adam optimiser is re-created every step in the authors' code; we ran it as published and fixed.", "equal size", 170),
      N("lr", 520, 250, "Logistic regression, 9", "model", "The simplest sensible baseline on the same 8 numbers.", "9 weights", 150),
      N("big", 350, 250, "Ordinary CNN, full image", "model", "A normal small CNN that sees the whole 64 × 64 colour image (" + (c3.smallcnn_params || 23826).toLocaleString("en") + " weights).", "no bottleneck", 150),
      N("test", 160, 250, "10 repeats, Wilcoxon", "output", "New random splits per repeat, paired Wilcoxon tests. QCNN beats the 26-weight CNN on " + c3.beats26 + " of 6 tasks; logistic regression beats the QCNN on all " + c3.lr_beats + ".", "verdict", 150),
    ],
    edges: [E("img", "pca"), E("pca", "enc"), E("enc", "conv"), E("conv", "pool"), E("pool", "out"), E("out", "tiny", "", { dashed: true }), E("tiny", "lr"), E("lr", "big"), E("big", "test")],
    steps: [S(["img", "pca"], "Every model gets the same 8 numbers per image (except the ordinary CNN)."),
      S(["pca", "enc"], "Each number becomes a qubit rotation."),
      S(["enc", "conv", "pool"], "Convolve, pool, repeat: 8 qubits shrink to 1."),
      S(["pool", "out"], "Measure the last qubit: 51 trained numbers in all."),
      S(["out", "tiny"], "Main contest: equally tiny classical CNNs, same training budget."),
      S(["tiny", "lr", "big"], "Honesty controls: a 9-weight logistic regression and an ordinary CNN."),
      S(["big", "test"], "Ten repeats and paired tests decide.")],
  };

  F.s3_cs4 = {
    title: "Case study 4: from a potato field photo to a fair QCNN-vs-CNN contest", w: 960, h: 330,
    nodes: [
      N("img", 75, 70, "Field photo", "data", "Smartphone photos of potato leaves from Central Java, 7 classes labelled by plant pathologists (Shabrina et al. 2024). Real backgrounds and light.", (c4.cleaning ? c4.cleaning.files.toLocaleString("en") : "3,076") + " photos", 120),
      N("clean", 225, 70, "Clean the data", "warn", "Remove the files that sit in two classes, keep one copy of exact duplicates, and keep near-copies of the same leaf together in every split. " + (c4.cleaning ? c4.cleaning.kept.toLocaleString("en") : "3,015") + " photos remain.", "duplicates out", 130),
      N("eff", 385, 70, "EfficientNet-B0", "process", "A classical network trained on ImageNet, frozen, describes each photo with 1 280 numbers.", "1 280 numbers", 130),
      N("pca", 540, 70, "PCA → 8 numbers", "process", "Principal component analysis fitted on the training photos keeps 8 numbers: one per qubit.", "same 8 for all", 130),
      N("q", 700, 70, "8-qubit QCNN", "ai", "Angle encoding, three rounds of convolution and pooling, one qubit measured: 51 trained numbers (seven of them vote for the 7-class task).", "51 weights", 130),
      N("tiny", 870, 70, "Tiny CNNs, 26 / 44", "model", "Equally small classical CNNs on the same 8 numbers, same training budget.", "same size", 130),
      N("lr", 870, 250, "Logistic regression", "model", "The simplest sensible baseline on the same 8 numbers.", "9 weights", 140),
      N("big", 680, 250, "Fine-tuned EfficientNet", "model", "A classical network that sees the whole photo (224 × 224), fine-tuned on a GPU: the practical reference.", "4 million weights", 160),
      N("test", 470, 250, "10 repeats, Holm tests", "output", "Grouped splits so no photo is in both training and test, balanced accuracy, paired Wilcoxon tests with Holm correction.", "verdict", 160),
    ],
    edges: [E("img", "clean"), E("clean", "eff"), E("eff", "pca"), E("pca", "q"), E("q", "tiny", "", { dashed: true }), E("tiny", "lr"), E("lr", "big"), E("big", "test")],
    steps: [S(["img", "clean"], "First check the published data: duplicates and double labels are removed."),
      S(["clean", "eff"], "A frozen classical network turns each photo into 1 280 numbers."),
      S(["eff", "pca"], "PCA keeps 8 numbers: the bottleneck of an 8-qubit circuit."),
      S(["pca", "q"], "The quantum CNN classifies from those 8 numbers."),
      S(["q", "tiny"], "Main contest: equally tiny classical CNNs. The QCNN never collapses; they sometimes do."),
      S(["tiny", "lr", "big"], "Honesty controls: logistic regression on the same numbers and a fine-tuned network on the whole photo."),
      S(["big", "test"], "Ten repeats and paired tests decide.")],
  };

  window.AVIQ_FLOWS = Object.assign(window.AVIQ_FLOWS || {}, F);
})();
