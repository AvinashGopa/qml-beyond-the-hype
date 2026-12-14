"""Session 1 quiz: results/s1_quiz.json (12 questions), numbers from the executed notebooks and the speaker's results.

    python scripts/s1_quiz.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
k1 = json.loads((ROOT / "results" / "s1_nb1_keys.json").read_text())
k2 = json.loads((ROOT / "results" / "s1_nb2_keys.json").read_text())
spk = json.loads((ROOT / "results" / "s1_speaker_numbers.json").read_text())
hb = spk["hb"]["summary"]
sd = spk["lecture"]["shots_sd_observed"]

Q = [
    {"q": "A qubit is in the state √0.7 |0⟩ + √0.3 |1⟩. What is the probability of reading 1?",
     "options": ["0.3", "√0.3 ≈ 0.548", "0.7", "0.5, because a qubit is both 0 and 1"], "answer": 0,
     "explain": "Probabilities are the <b>squares</b> of the amplitudes: |√0.3|² = 0.3. The amplitudes themselves are not probabilities.",
     "level": "concept"},
    {"q": "The gate R<sub>Y</sub>(θ) is applied to |0⟩. For which angle is P(1) = 0.5?",
     "options": ["θ = 45°", "θ = 180°", "θ = 90°", "θ = 30°"], "answer": 2,
     "explain": "P(1) = sin²(θ/2). For θ = 90°, sin²(45°) = 0.5; θ = 180° gives P(1) = 1 (the south pole, |1⟩).",
     "level": "concept"},
    {"q": f"The speaker estimated P(1) = 0.3 with 100 shots, 40 times. The observed SD was {sd['100']:.3f}. What SD do you expect with 400 shots?",
     "options": [f"about {sd['100'] / 4:.4f} (a quarter)", f"about {sd['100'] / 2:.3f} (half)", f"about {sd['100']:.3f} (unchanged)", "0, because 400 shots are exact"],
     "answer": 1,
     "explain": "SE = √(p(1−p)/n) falls as 1/√n: four times the shots halve the error.",
     "level": "practical"},
    {"q": "You apply H twice to |0⟩ and measure 1000 times. What do you get?",
     "options": ["about 500 zeros and 500 ones", "about 250 of each of four outcomes", "only ones", f"only zeros (Notebook 1: {k1['hh0']} of 1000)"],
     "answer": 3,
     "explain": "H·H = I: the two routes to |1⟩ carry +½ and −½ and cancel (interference), so every shot reads 0.",
     "level": "concept"},
    {"q": "Which statement about quantum computers is correct?",
     "options": ["They try all answers in parallel and output the best one",
                 "A qubit stores infinitely many bits that can all be read out",
                 "They are faster than classical computers at every task",
                 "A measurement returns one random outcome; an algorithm helps only if interference makes wrong answers cancel"],
     "answer": 3,
     "explain": "Measuring a superposition gives one random answer. Speed-ups need interference designed for the problem, which is why only some problems gain.",
     "level": "concept"},
    {"q": "H on the first qubit of |00⟩, then CNOT (control first, target second). Which outcomes appear in 1000 shots?",
     "options": ["00, 01, 10 and 11 equally often", f"only 00 and 11 (Notebook 1: {k1['bell00']} and {k1['bell11']})", "only 01 and 10", "only 00"],
     "answer": 1,
     "explain": "The circuit makes the Bell state (|00⟩ + |11⟩)/√2: each qubit alone is a fair coin, but the two always agree. That is entanglement.",
     "level": "concept"},
    {"q": "How much memory does an exact state vector of 40 qubits need (16 bytes per amplitude)?",
     "options": ["about 640 bytes", "about 17 GB", "about 18 TB", "about 18 PB"], "answer": 2,
     "explain": "16 × 2⁴⁰ ≈ 1.76 × 10¹³ bytes ≈ 18 TB. Every extra qubit doubles it; 50 qubits need about 18 PB.",
     "level": "practical"},
    {"q": "A two-qubit gate has 96 % fidelity. Roughly how much signal is left after 50 such gates, if errors are independent?",
     "options": ["96 %", "about 50 %", f"about {round(100 * 0.96 ** 50)} %", "about 0.04 %"], "answer": 2,
     "explain": f"0.96⁵⁰ ≈ {0.96 ** 50:.2f}. Deep circuits drown in noise on today's NISQ hardware; each extra '9' of fidelity matters.",
     "level": "practical"},
    {"q": "You have 1024 features. How many qubits does <b>amplitude</b> encoding need, and what is the catch?",
     "options": ["10 qubits, but preparing the state generally needs about 1024 gates", "1024 qubits; no catch",
                 "2 qubits, because qubits store infinite information", "512 qubits; one per pair of features"], "answer": 0,
     "explain": "2¹⁰ = 1024 amplitudes fit in 10 qubits, but loading them is expensive: the data-loading bottleneck can cancel any speed-up.",
     "level": "concept"},
    {"q": "The parameter-shift rule computes ∂f/∂θ for a rotation gate as …",
     "options": ["[f(θ + 10⁻⁶) − f(θ − 10⁻⁶)] / (2·10⁻⁶), an approximation",
                 "by back-propagation inside the quantum chip",
                 "[f(θ + π/2) − f(θ − π/2)] / 2, exact and needing only two circuit runs", "f(θ) · cos θ"], "answer": 2,
     "explain": f"Shifting by ±π/2 gives the exact derivative (Notebook 2: it matched finite differences to {k2['ps_fd_diff']}), so it works on hardware.",
     "level": "concept"},
    {"q": f"In Notebook 2 (rice vs jute, 5 splits) the random forest scored {k2['rf_mean']} ± {k2['rf_sd']}. What did the NumPy VQC score?",
     "options": [f"{k2['vqc_mean']} ± {k2['vqc_sd']}, below the forest", "0.99, far above the forest",
                 f"exactly {k2['rf_mean']}, a tie on every split", "it could not be trained at all"], "answer": 0,
     "explain": f"The classical models lead, as in Hands-on B (RF {hb['Random forest']['mean']:.3f}, VQC {hb['VQC (4 qubits, 2 layers)']['mean']:.3f}). Removing the CNOTs gave {k2['noent_mean']} ± {k2['noent_sd']}: entanglement did not help here.",
     "level": "practical"},
    {"q": "What is a barren plateau?",
     "options": ["A region of farmland with poor soil used as a test set",
                 "The point where a quantum computer runs out of memory", "A hardware fault in superconducting qubits",
                 "A loss landscape so flat that gradients vanish; in random circuits the gradient variance shrinks exponentially with qubits"], "answer": 3,
     "explain": f"Our NumPy run: the gradient variance shrank about {k2['bp_factor']}× per extra qubit (speaker: {k2['bp_factor_spk']}×), so large random circuits cannot be trained with affordable shots.",
     "level": "concept"},
]

assert len(Q) == 12 and all(len(q["options"]) == 4 and 0 <= q["answer"] < 4 for q in Q)
(ROOT / "results" / "s1_quiz.json").write_text(json.dumps(Q, indent=1, ensure_ascii=False))
print("results/s1_quiz.json:", len(Q), "questions; answer positions", [q["answer"] for q in Q])
