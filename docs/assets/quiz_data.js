window.QUIZ = {
 "sets": {
  "story": {
   "title": "The story: why quantum, why QML, what impact",
   "page": "story.html",
   "questions": [
    {
     "q": "In the lecture, two Hadamard gates in a row on |0⟩ were measured 1000 times. What came out, and why?",
     "options": [
      "About 500 zeros and 500 ones, because each H makes a fair coin",
      "1000 zeros, because the two routes to 1 cancel (interference)",
      "1000 ones, because two H gates flip the qubit",
      "Random results, because the second H measures the qubit"
     ],
     "answer": 1,
     "explain": "HH|0⟩ = |0⟩: the two routes to |1⟩ carry +½ and −½ and cancel. This is interference, the engine of quantum algorithms.",
     "level": "concept"
    },
    {
     "q": "Why did Feynman (1981–82) argue that a quantum computer is needed to simulate nature?",
     "options": [
      "Classical computers are too slow at arithmetic",
      "Quantum computers have more memory chips",
      "Classical computers cannot use complex numbers",
      "The exact state of n interacting quantum particles needs about 2<sup>n</sup> numbers, which classical memory cannot hold for large n"
     ],
     "answer": 3,
     "explain": "Every added qubit (or particle) doubles the number of amplitudes: the 2<sup>n</sup> wall.",
     "level": "concept"
    },
    {
     "q": "Storing the full state of n qubits takes 16 × 2<sup>n</sup> bytes. Roughly how much do 30 qubits need?",
     "options": [
      "16 KB",
      "17 MB",
      "17 GB",
      "18 PB"
     ],
     "answer": 2,
     "explain": "16 × 2<sup>30</sup> = 17,179,869,184 bytes ≈ 17 GB, a workstation; 50 qubits would need about 18 PB.",
     "level": "practical"
    },
    {
     "q": "A 50-qubit computer holds 2<sup>50</sup> amplitudes. What does one measurement give you?",
     "options": [
      "One random 50-bit string",
      "All 2<sup>50</sup> answers",
      "The best of the 2<sup>50</sup> answers",
      "The average of all answers"
     ],
     "answer": 0,
     "explain": "Measurement is sampling: one shot returns one bit string, with probability |amplitude|². Algorithms must make the right answer likely first.",
     "level": "concept"
    },
    {
     "q": "Why did Shor's 1994 algorithm lead NIST to publish post-quantum cryptography standards in 2024?",
     "options": [
      "A large error-corrected quantum computer could factor big numbers quickly and break RSA and elliptic-curve cryptography",
      "It speeds up all encryption",
      "It proved that encryption is impossible",
      "It made passwords shorter"
     ],
     "answer": 0,
     "explain": "RSA and elliptic-curve cryptography rely on factoring (and discrete logarithms) being slow; FIPS 203, 204 and 205 replace them with algorithms not known to be broken by quantum computers.",
     "level": "concept"
    },
    {
     "q": "Grover's algorithm searches N = 1 000 000 unsorted items. About how many quantum steps does it need?",
     "options": [
      "1",
      "20",
      "785",
      "500 000"
     ],
     "answer": 2,
     "explain": "About (π/4)√N ≈ 785 steps: a quadratic speed-up, against about 500 000 checks on average classically.",
     "level": "practical"
    },
    {
     "q": "A two-qubit gate has 96 % fidelity. Roughly how much of the signal survives 50 such gates in a row?",
     "options": [
      "96 %",
      "about 50 %",
      "about 1 %",
      "about 13 %"
     ],
     "answer": 3,
     "explain": "0.96<sup>50</sup> ≈ 0.13: noise limits circuit depth on NISQ machines such as the 25-qubit QpiAI-Indus.",
     "level": "practical"
    },
    {
     "q": "What did Google's Willow chip (Nature 2025) show for the first time?",
     "options": [
      "Factoring of a 2048-bit RSA key",
      "Error correction below threshold: larger surface codes gave fewer logical errors",
      "A 1000-qubit universal computer",
      "Quantum machine learning beating deep learning"
     ],
     "answer": 1,
     "explain": "Each step up in code distance (3 → 5 → 7) cut the logical error by about 2.1×; useful chemistry and cryptography still need many more logical qubits.",
     "level": "concept"
    },
    {
     "q": "In a hybrid (variational) quantum model, which part is done by an ordinary computer?",
     "options": [
      "Encoding the data into rotations",
      "Running the entangling gates",
      "Updating the circuit angles θ to reduce the loss",
      "Measuring the qubits"
     ],
     "answer": 2,
     "explain": "The quantum chip evaluates the circuit; a classical optimiser (Adam, COBYLA) updates θ, often using parameter-shift gradients.",
     "level": "concept"
    },
    {
     "q": "The lecture measured barren plateaus: the gradient variance fell from 0.105 at 2 qubits to 0.00025 at 10. What does this mean for training?",
     "options": [
      "Training gets faster with more qubits",
      "A better optimiser removes the problem",
      "It only happens on real hardware, not in simulation",
      "Gradients shrink about 2× per extra qubit, so large random circuits need enormous numbers of shots to train"
     ],
     "answer": 3,
     "explain": "The variance falls by a factor of about 2 per qubit; to see the gradient above shot noise you need roughly 1/Var shots, which explodes with size.",
     "level": "concept"
    },
    {
     "q": "In Hands-on B (rice or jute, 5 random splits), how did the 4-qubit VQC compare with a random forest?",
     "options": [
      "VQC 0.883 vs random forest 0.938: competitive, not better",
      "VQC 0.99 vs random forest 0.80: a clear quantum win",
      "Both exactly equal",
      "The VQC could not be trained"
     ],
     "answer": 0,
     "explain": "On ordinary (classical) farm data the quantum models matched but did not beat tuned classical models, as Bowles et al. (2024) also found.",
     "level": "practical"
    },
    {
     "q": "In the workshop's case studies, where did quantum machine learning most clearly win?",
     "options": [
      "Forecasting Vidarbha reference evapotranspiration",
      "Classifying EuroSAT satellite images",
      "Learning from a simulated network of entangled quantum sensors (87.4 % vs 67.5 % at 16 qubits, 64 shots)",
      "Beating logistic regression on bean-leaf images"
     ],
     "answer": 2,
     "explain": "Theory (Huang et al. 2021, 2022) predicts the clearest advantage for quantum data; the simulated sensor network won in all 33 settings, but no such network exists yet.",
     "level": "practical"
    }
   ]
  },
  "s1": {
   "title": "Session 1 · Building blocks",
   "page": "basics.html",
   "questions": [
    {
     "q": "A qubit is in the state √0.7 |0⟩ + √0.3 |1⟩. What is the probability of reading 1?",
     "options": [
      "0.3",
      "√0.3 ≈ 0.548",
      "0.7",
      "0.5, because a qubit is both 0 and 1"
     ],
     "answer": 0,
     "explain": "Probabilities are the <b>squares</b> of the amplitudes: |√0.3|² = 0.3. The amplitudes themselves are not probabilities.",
     "level": "concept"
    },
    {
     "q": "The gate R<sub>Y</sub>(θ) is applied to |0⟩. For which angle is P(1) = 0.5?",
     "options": [
      "θ = 45°",
      "θ = 180°",
      "θ = 90°",
      "θ = 30°"
     ],
     "answer": 2,
     "explain": "P(1) = sin²(θ/2). For θ = 90°, sin²(45°) = 0.5; θ = 180° gives P(1) = 1 (the south pole, |1⟩).",
     "level": "concept"
    },
    {
     "q": "The speaker estimated P(1) = 0.3 with 100 shots, 40 times. The observed SD was 0.046. What SD do you expect with 400 shots?",
     "options": [
      "about 0.0115 (a quarter)",
      "about 0.023 (half)",
      "about 0.046 (unchanged)",
      "0, because 400 shots are exact"
     ],
     "answer": 1,
     "explain": "SE = √(p(1−p)/n) falls as 1/√n: four times the shots halve the error.",
     "level": "practical"
    },
    {
     "q": "You apply H twice to |0⟩ and measure 1000 times. What do you get?",
     "options": [
      "about 500 zeros and 500 ones",
      "about 250 of each of four outcomes",
      "only ones",
      "only zeros (Notebook 1: 1000 of 1000)"
     ],
     "answer": 3,
     "explain": "H·H = I: the two routes to |1⟩ carry +½ and −½ and cancel (interference), so every shot reads 0.",
     "level": "concept"
    },
    {
     "q": "Which statement about quantum computers is correct?",
     "options": [
      "They try all answers in parallel and output the best one",
      "A qubit stores infinitely many bits that can all be read out",
      "They are faster than classical computers at every task",
      "A measurement returns one random outcome; an algorithm helps only if interference makes wrong answers cancel"
     ],
     "answer": 3,
     "explain": "Measuring a superposition gives one random answer. Speed-ups need interference designed for the problem, which is why only some problems gain.",
     "level": "concept"
    },
    {
     "q": "H on the first qubit of |00⟩, then CNOT (control first, target second). Which outcomes appear in 1000 shots?",
     "options": [
      "00, 01, 10 and 11 equally often",
      "only 00 and 11 (Notebook 1: 502 and 498)",
      "only 01 and 10",
      "only 00"
     ],
     "answer": 1,
     "explain": "The circuit makes the Bell state (|00⟩ + |11⟩)/√2: each qubit alone is a fair coin, but the two always agree. That is entanglement.",
     "level": "concept"
    },
    {
     "q": "How much memory does an exact state vector of 40 qubits need (16 bytes per amplitude)?",
     "options": [
      "about 640 bytes",
      "about 17 GB",
      "about 18 TB",
      "about 18 PB"
     ],
     "answer": 2,
     "explain": "16 × 2⁴⁰ ≈ 1.76 × 10¹³ bytes ≈ 18 TB. Every extra qubit doubles it; 50 qubits need about 18 PB.",
     "level": "practical"
    },
    {
     "q": "A two-qubit gate has 96 % fidelity. Roughly how much signal is left after 50 such gates, if errors are independent?",
     "options": [
      "96 %",
      "about 50 %",
      "about 13 %",
      "about 0.04 %"
     ],
     "answer": 2,
     "explain": "0.96⁵⁰ ≈ 0.13. Deep circuits drown in noise on today's NISQ hardware; each extra '9' of fidelity matters.",
     "level": "practical"
    },
    {
     "q": "You have 1024 features. How many qubits does <b>amplitude</b> encoding need, and what is the catch?",
     "options": [
      "10 qubits, but preparing the state generally needs about 1024 gates",
      "1024 qubits; no catch",
      "2 qubits, because qubits store infinite information",
      "512 qubits; one per pair of features"
     ],
     "answer": 0,
     "explain": "2¹⁰ = 1024 amplitudes fit in 10 qubits, but loading them is expensive: the data-loading bottleneck can cancel any speed-up.",
     "level": "concept"
    },
    {
     "q": "The parameter-shift rule computes ∂f/∂θ for a rotation gate as …",
     "options": [
      "[f(θ + 10⁻⁶) − f(θ − 10⁻⁶)] / (2·10⁻⁶), an approximation",
      "by back-propagation inside the quantum chip",
      "[f(θ + π/2) − f(θ − π/2)] / 2, exact and needing only two circuit runs",
      "f(θ) · cos θ"
     ],
     "answer": 2,
     "explain": "Shifting by ±π/2 gives the exact derivative (Notebook 2: it matched finite differences to 5e-11), so it works on hardware.",
     "level": "concept"
    },
    {
     "q": "In Notebook 2 (rice vs jute, 5 splits) the random forest scored 0.938 ± 0.018. What did the NumPy VQC score?",
     "options": [
      "0.855 ± 0.063, below the forest",
      "0.99, far above the forest",
      "exactly 0.938, a tie on every split",
      "it could not be trained at all"
     ],
     "answer": 0,
     "explain": "The classical models lead, as in Hands-on B (RF 0.938, VQC 0.883). Removing the CNOTs gave 0.882 ± 0.041: entanglement did not help here.",
     "level": "practical"
    },
    {
     "q": "What is a barren plateau?",
     "options": [
      "A region of farmland with poor soil used as a test set",
      "The point where a quantum computer runs out of memory",
      "A hardware fault in superconducting qubits",
      "A loss landscape so flat that gradients vanish; in random circuits the gradient variance shrinks exponentially with qubits"
     ],
     "answer": 3,
     "explain": "Our NumPy run: the gradient variance shrank about 2.14× per extra qubit (speaker: 2.1×), so large random circuits cannot be trained with affordable shots.",
     "level": "concept"
    }
   ]
  },
  "s2": {
   "title": "Session 2 · QML in practice",
   "page": "handson.html",
   "questions": [
    {
     "q": "In Hands-on A, why does the crop plan for 2 plots and 3 crops need exactly 6 qubits?",
     "options": [
      "One qubit per yes/no decision \"crop c on plot p\": 2 × 3 = 6",
      "One qubit per crop and per plot: 3 + 2 + 1 for the water rule",
      "Qiskit needs at least 6 qubits to run QAOA",
      "2<sup>6</sup> = 64 is the number of profit values in the table"
     ],
     "answer": 0,
     "explain": "Each variable x<sub>i</sub> = 1 means \"crop c on plot p\". Six binary decisions give 2<sup>6</sup> = 64 possible plans and need six qubits.",
     "level": "concept"
    },
    {
     "q": "With penalties A = B = 10 instead of 100, the lowest QUBO energy belongs to \"Soybean+Cotton+Tur | Cotton+Tur\". What went wrong?",
     "options": [
      "The optimiser got stuck in a local minimum",
      "The penalty was smaller than the extra profit from breaking the rule, so breaking it became \"cheaper\"",
      "Qiskit reversed the bit string",
      "The water budget was set too high"
     ],
     "answer": 1,
     "explain": "A penalty must cost more than the largest gain from breaking the rule. With A = B = 10 the impossible plan has energy -156, lower than any legal plan.",
     "level": "concept"
    },
    {
     "q": "To turn a QUBO into an Ising Hamiltonian, each 0/1 variable x is replaced using a qubit's Z value z = ±1. Which substitution is used?",
     "options": [
      "x = z",
      "x = (1 + z)/2",
      "x = (1 − z)/2",
      "x = z²"
     ],
     "answer": 2,
     "explain": "Measuring |0⟩ gives z = +1 and |1⟩ gives z = −1, so x = (1 − z)/2 maps z = +1 to x = 0 and z = −1 to x = 1.",
     "level": "concept"
    },
    {
     "q": "One QAOA layer applies a cost layer and then a mixer layer. What does the mixer e<sup>−iβΣX</sup> do?",
     "options": [
      "Measures every qubit",
      "Marks good plans with a phase that depends on their energy",
      "Removes the infeasible plans from the superposition",
      "Moves amplitude between plans, so that phase differences become probability differences"
     ],
     "answer": 3,
     "explain": "The cost layer only adds phases; the RX mixer lets amplitude flow between bit strings so the phases interfere (व्यतिकरण) and change the probabilities.",
     "level": "concept"
    },
    {
     "q": "At depth p = 1, QAOA gave P(plan obeys both rules) = 0.35; at p = 3 it gave 0.78. What does random guessing give?",
     "options": [
      "1/64 ≈ 0.016",
      "6/64 ≈ 0.094",
      "0.50",
      "0.77"
     ],
     "answer": 1,
     "explain": "Only 6 of the 64 plans obey both rules, so a random plan is legal with probability 6/64. QAOA raises this to 0.78 at p = 3, but brute force on a laptop is still instant for 64 plans.",
     "level": "practical"
    },
    {
     "q": "Qiskit prints the measured bit string 100010. Which plan x = S1 C1 T1 S2 C2 T2 is it?",
     "options": [
      "100010 (Soybean | Cotton)",
      "001010 (Tur | Cotton)",
      "It cannot be decoded without the circuit",
      "010001 (Cotton | Tur)"
     ],
     "answer": 3,
     "explain": "Qiskit writes qubit 0 on the right, so the string must be reversed (b[::-1]): 100010 becomes 010001, Cotton on Plot-1 and Tur on Plot-2.",
     "level": "practical"
    },
    {
     "q": "In Hands-on B, why is the MinMaxScaler fitted on the training rows only?",
     "options": [
      "Because PennyLane cannot read the test rows",
      "To make the angles larger than π",
      "Because the test set has no labels",
      "To prevent data leakage (डेटा रिसाव): test information must not shape the model"
     ],
     "answer": 3,
     "explain": "Fitting the scaler on all data lets the test set influence training, a common mistake in published ML studies.",
     "level": "practical"
    },
    {
     "q": "With angle encoding, a feature x becomes R<sub>Y</sub>(x) on a qubit that starts in |0⟩. What is ⟨Z⟩?",
     "options": [
      "cos x",
      "sin x",
      "cos²(x/2)",
      "x/π"
     ],
     "answer": 0,
     "explain": "R<sub>Y</sub>(x)|0⟩ = cos(x/2)|0⟩ + sin(x/2)|1⟩, so ⟨Z⟩ = cos²(x/2) − sin²(x/2) = cos x. The notebook prints both and they match.",
     "level": "concept"
    },
    {
     "q": "Over 5 random splits, the VQC scored 0.883 and the VQC without entanglement 0.878. What is the honest reading?",
     "options": [
      "Entanglement is what makes the VQC work",
      "The VQC beats random forest",
      "The difference is far smaller than the split-to-split spread, so entanglement made no clear difference here",
      "The experiment is invalid because the numbers differ"
     ],
     "answer": 2,
     "explain": "The SDs are 0.018 and 0.038; Bowles, Ahmed &amp; Schuld (2024) saw the same pattern. Random forest (0.938) beat both.",
     "level": "concept"
    },
    {
     "q": "In Hands-on B, the trained VQC was evaluated with 10, 100 and 1000 shots per prediction. Why does accuracy fall with fewer shots?",
     "options": [
      "Each prediction is an estimate of ⟨Z⟩ from a sample; with few shots fields near the boundary flip at random",
      "The circuit changes when there are fewer shots",
      "Fewer shots means fewer training epochs",
      "Shots only matter for the quantum kernel"
     ],
     "answer": 0,
     "explain": "Accuracy was 0.823 with 10 shots and 0.898 with 1000 (exact 0.900): the standard error of an estimate shrinks as 1/√shots.",
     "level": "concept"
    },
    {
     "q": "VQE minimises E(θ) = ⟨ψ(θ)|Ĥ|ψ(θ)⟩. Why can a correct VQE energy never be below the exact ground-state energy E<sub>0</sub>?",
     "options": [
      "Because Hartree–Fock is always exact",
      "Because the optimiser stops early",
      "Because energies are always positive",
      "Because of the variational principle: any trial state gives E(θ) ≥ E<sub>0</sub>"
     ],
     "answer": 3,
     "explain": "The variational principle (परिवर्तनशील सिद्धांत) makes every trial energy an upper bound; a VQE energy below the exact value signals a bug, such as a Hamiltonian for another bond length.",
     "level": "concept"
    },
    {
     "q": "For H₂, the correlation energy grows from about -19 mHa at 0.7 Å to -233 mHa at 2.5 Å. Why does this matter for fertiliser chemistry?",
     "options": [
      "It shows a quantum computer already beats classical chemistry codes",
      "It proves FeMoco can be simulated on today's machines",
      "Mean-field (Hartree–Fock) fails exactly where bonds stretch and break, which is what a catalyst does",
      "Correlation energy is the energy released by the fertiliser"
     ],
     "answer": 2,
     "explain": "Catalysis is about stretching and breaking bonds; that is where electrons move together and mean field misses most. FeMoco still needs fault-tolerant machines (Reiher et al. 2017: about 111 logical qubits).",
     "level": "concept"
    }
   ]
  },
  "s3": {
   "title": "Case studies",
   "page": "cases.html",
   "questions": [
    {
     "q": "In Case study 1 (Vidarbha ET<sub>0</sub> and Niño-3.4), on how many of the 21 forecasting tasks was the quantum reservoir computer the most accurate model?",
     "options": [
      "0",
      "7",
      "11",
      "17"
     ],
     "answer": 0,
     "level": "concept",
     "explain": "None. SVR and random forest won 17 of 21 tasks; the quantum reservoir finished 8th of 11 on mean rank."
    },
    {
     "q": "The variational quantum regressor (VQR) was nominally best on two Akola tasks. What does the Diebold–Mariano test say about those two wins?",
     "options": [
      "Both are significant at p &lt; 0.01",
      "They are not significant (p = 0.52 and 0.80)",
      "Only the 7-day win is significant",
      "The test was not run"
     ],
     "answer": 1,
     "level": "practical",
     "explain": "The margins over random forest were only 0.8–1.2 % and well inside the noise."
    },
    {
     "q": "Where did the quantum reservoir genuinely do well in Case study 1?",
     "options": [
      "It beat random forest on every site",
      "It won all Niño-3.4 tasks",
      "It beat its classical twin, the echo state network, on 19 of 21 tasks, and tied an LSTM with about 52 times fewer trained weights",
      "It needed no data at all"
     ],
     "answer": 2,
     "level": "concept",
     "explain": "A like-for-like win (quantum vs classical reservoir) and a cost result (few weights, no gradient descent), not an accuracy record."
    },
    {
     "q": "Why did 48 % of random quantum-reservoir settings fail in Case study 1?",
     "options": [
      "They never forgot their starting state (no fading memory), so forecasts drifted",
      "They ran out of qubits",
      "They needed too many shots",
      "Their ridge read-out could not be fitted"
     ],
     "answer": 0,
     "level": "concept",
     "explain": "A reservoir must forget where it started (echo-state property). Strongly disordered quantum reservoirs did not; only 3 % of classical ESN settings failed."
    },
    {
     "q": "In Case study 2A, why can an entangled network of M sensor qubits need about M times fewer shots than M independent sensors?",
     "options": [
      "Entangled qubits are more stable",
      "Classical ML cannot use more than one feature",
      "The quantum side gets more shots",
      "The M phases add up inside the quantum state before measurement, so there is only one shot noise instead of M"
     ],
     "answer": 3,
     "level": "concept",
     "explain": "Standard quantum limit vs Heisenberg limit: the measured savings were 3.5×, 6.1× and 11.5× for 4, 8 and 16 qubits."
    },
    {
     "q": "What is the honest limit of the Case study 2A result?",
     "options": [
      "It used real gravimeters in Vidarbha",
      "Classical ML won most settings",
      "It is a simulation: no entangled gravimeter network exists yet, and at 16 qubits each qubit must keep above about 92 % coherence",
      "It only worked with 1 shot"
     ],
     "answer": 2,
     "level": "practical",
     "explain": "Quantum beat the best of seven tuned classical models in 33 of 33 simulated settings, but an entangled state decoheres M times faster."
    },
    {
     "q": "In the EuroSAT replica (Case study 2B), what happened to the published 92 % accuracy of the hybrid quantum CNN?",
     "options": [
      "It was not reproduced: 83.2 %, while the same classical CNN trained with Adam reached 87.3 %",
      "It was reproduced exactly",
      "It rose to 97 %",
      "The code could not be run"
     ],
     "answer": 0,
     "level": "concept",
     "explain": "The classical baseline in the paper was trained with slow plain SGD; trained like the quantum model it won. An ordinary modern CNN reached 97.1 %."
    },
    {
     "q": "Case study 3: the quantum CNN beat the 26-weight classical CNN on 5 of 6 crop tasks. What is the main reason?",
     "options": [
      "Quantum superposition sees the whole image",
      "Tiny ReLU CNNs often got stuck guessing one class; the QCNN always trained",
      "The QCNN had far more parameters",
      "The QCNN used real quantum hardware"
     ],
     "answer": 1,
     "level": "concept",
     "explain": "Its advantage is reliability of training, not extra power: a tiny CNN that does train is as good or better on the satellite tasks."
    },
    {
     "q": "Which baseline beat the quantum CNN on all six crop tasks of Case study 3?",
     "options": [
      "Nothing beat it",
      "A 44-weight CNN",
      "A 26-weight CNN",
      "Logistic regression with 9 weights on the same 8 PCA numbers"
     ],
     "answer": 3,
     "level": "practical",
     "explain": "Logistic regression was higher on all 6 tasks (significantly on 5); an ordinary CNN on the full image reached 78–99 %."
    },
    {
     "q": "Which item is NOT on the speaker's checklist for reading a quantum ML paper?",
     "options": [
      "Compare with tuned classical baselines on the same features",
      "Report the shot budget and whether results are simulation or hardware",
      "Report only the best seed to keep the paper short",
      "Release code and data"
     ],
     "answer": 2,
     "level": "practical",
     "explain": "The checklist asks for several seeds or splits with mean ± SD, statistical tests, ablations, honest cost and released code and data."
    },
    {
     "q": "In Case study 4 (potato leaf disease photos), what was found in the published dataset before any model was trained?",
     "options": [
      "Nothing: it was used as downloaded",
      "Half of the photos were blank",
      "All late blight photos were mislabelled",
      "12 files were copies of 6 photos filed in two different classes, and 49 photos appeared twice in the same class"
     ],
     "answer": 3,
     "level": "practical",
     "explain": "Duplicates let a copy of a test photo sit in the training set and make every model look better; they were removed and near-copies kept on one side of each split."
    },
    {
     "q": "On all seven potato-disease classes, how did seven voting quantum CNNs compare with a fine-tuned classical EfficientNet-B0?",
     "options": [
      "The QCNN won by 5 points",
      "36.7 % against 87.9 % balanced accuracy",
      "They tied",
      "The QCNN could not be trained"
     ],
     "answer": 1,
     "level": "concept",
     "explain": "The QCNN sees only 8 numbers per photo; the classical network sees the whole photo. Even logistic regression on the same 8 numbers scored 49.3 %."
    }
   ]
  }
 }
};
