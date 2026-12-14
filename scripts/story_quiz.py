"""Quiz for the story page: results/story_quiz.json (12 questions). Numbers are read from results/story_keys.json.

    "$Q/.venv/bin/python" scripts/story_quiz.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
K = json.loads((ROOT / "results" / "story_keys.json").read_text(encoding="utf-8"))
hb = K["hb"]

Q = [
    {"q": "In the lecture, two Hadamard gates in a row on |0⟩ were measured 1000 times. What came out, and why?",
     "options": ["About 500 zeros and 500 ones, because each H makes a fair coin",
                 f"{K['three_circuits']['H-H']['0']} zeros, because the two routes to 1 cancel (interference)",
                 "1000 ones, because two H gates flip the qubit",
                 "Random results, because the second H measures the qubit"],
     "answer": 1, "explain": "HH|0⟩ = |0⟩: the two routes to |1⟩ carry +½ and −½ and cancel. This is interference, the engine of quantum algorithms.", "level": "concept"},
    {"q": "Why did Feynman (1981–82) argue that a quantum computer is needed to simulate nature?",
     "options": ["Classical computers are too slow at arithmetic",
                 "The exact state of n interacting quantum particles needs about 2<sup>n</sup> numbers, which classical memory cannot hold for large n",
                 "Quantum computers have more memory chips",
                 "Classical computers cannot use complex numbers"],
     "answer": 1, "explain": "Every added qubit (or particle) doubles the number of amplitudes: the 2<sup>n</sup> wall.", "level": "concept"},
    {"q": f"Storing the full state of n qubits takes 16 × 2<sup>n</sup> bytes. Roughly how much do 30 qubits need?",
     "options": ["16 KB", "17 MB", "17 GB", "18 PB"], "answer": 2,
     "explain": f"16 × 2<sup>30</sup> = {K['sv_bytes']['30']:,} bytes ≈ 17 GB, a workstation; 50 qubits would need about 18 PB.", "level": "practical"},
    {"q": "A 50-qubit computer holds 2<sup>50</sup> amplitudes. What does one measurement give you?",
     "options": ["All 2<sup>50</sup> answers", "The best of the 2<sup>50</sup> answers", "One random 50-bit string", "The average of all answers"],
     "answer": 2, "explain": "Measurement is sampling: one shot returns one bit string, with probability |amplitude|². Algorithms must make the right answer likely first.", "level": "concept"},
    {"q": "Why did Shor's 1994 algorithm lead NIST to publish post-quantum cryptography standards in 2024?",
     "options": ["It speeds up all encryption",
                 "A large error-corrected quantum computer could factor big numbers quickly and break RSA and elliptic-curve cryptography",
                 "It proved that encryption is impossible",
                 "It made passwords shorter"],
     "answer": 1, "explain": "RSA and elliptic-curve cryptography rely on factoring (and discrete logarithms) being slow; FIPS 203, 204 and 205 replace them with algorithms not known to be broken by quantum computers.", "level": "concept"},
    {"q": "Grover's algorithm searches N = 1 000 000 unsorted items. About how many quantum steps does it need?",
     "options": ["1", "20", f"{K['grover_steps']}", "500 000"], "answer": 2,
     "explain": "About (π/4)√N ≈ 785 steps: a quadratic speed-up, against about 500 000 checks on average classically.", "level": "practical"},
    {"q": "A two-qubit gate has 96 % fidelity. Roughly how much of the signal survives 50 such gates in a row?",
     "options": ["96 %", "about 50 %", f"about {round(100 * K['fid_50'])} %", "about 1 %"], "answer": 2,
     "explain": "0.96<sup>50</sup> ≈ 0.13: noise limits circuit depth on NISQ machines such as the 25-qubit QpiAI-Indus.", "level": "practical"},
    {"q": "What did Google's Willow chip (Nature 2025) show for the first time?",
     "options": ["Factoring of a 2048-bit RSA key",
                 "Error correction below threshold: larger surface codes gave fewer logical errors",
                 "A 1000-qubit universal computer",
                 "Quantum machine learning beating deep learning"],
     "answer": 1, "explain": "Each step up in code distance (3 → 5 → 7) cut the logical error by about 2.1×; useful chemistry and cryptography still need many more logical qubits.", "level": "concept"},
    {"q": "In a hybrid (variational) quantum model, which part is done by an ordinary computer?",
     "options": ["Encoding the data into rotations", "Running the entangling gates", "Updating the circuit angles θ to reduce the loss", "Measuring the qubits"],
     "answer": 2, "explain": "The quantum chip evaluates the circuit; a classical optimiser (Adam, COBYLA) updates θ, often using parameter-shift gradients.", "level": "concept"},
    {"q": f"The lecture measured barren plateaus: the gradient variance fell from {K['bp_var']['2']:.3f} at 2 qubits to {K['bp_var']['10']:.5f} at 10. What does this mean for training?",
     "options": ["Training gets faster with more qubits",
                 "Gradients shrink about 2× per extra qubit, so large random circuits need enormous numbers of shots to train",
                 "A better optimiser removes the problem",
                 "It only happens on real hardware, not in simulation"],
     "answer": 1, "explain": "The variance falls by a factor of about 2 per qubit; to see the gradient above shot noise you need roughly 1/Var shots, which explodes with size.", "level": "concept"},
    {"q": f"In Hands-on B (rice or jute, 5 random splits), how did the 4-qubit VQC compare with a random forest?",
     "options": [f"VQC {hb['VQC (4 qubits, 2 layers)']:.3f} vs random forest {hb['Random forest']:.3f}: competitive, not better",
                 "VQC 0.99 vs random forest 0.80: a clear quantum win",
                 "Both exactly equal",
                 "The VQC could not be trained"],
     "answer": 0, "explain": "On ordinary (classical) farm data the quantum models matched but did not beat tuned classical models, as Bowles et al. (2024) also found.", "level": "practical"},
    {"q": "In the workshop's case studies, where did quantum machine learning most clearly win?",
     "options": ["Forecasting Vidarbha reference evapotranspiration",
                 "Classifying EuroSAT satellite images",
                 f"Learning from a simulated network of entangled quantum sensors ({100 * K['cs2_16_64'][0]:.1f} % vs {100 * K['cs2_16_64'][1]:.1f} % at 16 qubits, 64 shots)",
                 "Beating logistic regression on bean-leaf images"],
     "answer": 2, "explain": "Theory (Huang et al. 2021, 2022) predicts the clearest advantage for quantum data; the simulated sensor network won in all 33 settings, but no such network exists yet.", "level": "practical"},
]

# vary the position of the correct option
WANT = [1, 3, 2, 0, 0, 2, 3, 1, 2, 3, 0, 2]
for x, w in zip(Q, WANT):
    right = x["options"].pop(x["answer"])
    x["options"].insert(w, right)
    x["answer"] = w

assert len(Q) == 12 and all(len(x["options"]) == 4 and 0 <= x["answer"] < 4 for x in Q)
(ROOT / "results" / "story_quiz.json").write_text(json.dumps(Q, indent=1, ensure_ascii=False), encoding="utf-8")
print("results/story_quiz.json:", len(Q), "questions; answer positions", [x["answer"] for x in Q])
