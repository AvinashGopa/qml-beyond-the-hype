"""Session 2 quiz (12 questions) -> results/s2_quiz.json.   python scripts/s2_quiz.py

Numbers are read from the speaker's results JSONs so the quiz cannot drift from the hands-ons.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT.parent
A = json.loads((Q / "HA_QAOA_Crop_Allocation/results/handsonA_results.json").read_text())
B = json.loads((Q / "HB_VQC_Crop_Classifier/results/handsonB_results.json").read_text())
C = json.loads((Q / "HC_VQE_Fertiliser_Chemistry/results/handsonC_results.json").read_text())
d = {x["p"]: x for x in A["qaoa_by_depth"]}
s = B["summary"]

QUIZ = [
    dict(q="In Hands-on A, why does the crop plan for 2 plots and 3 crops need exactly 6 qubits?",
         options=["One qubit per yes/no decision \"crop c on plot p\": 2 × 3 = 6",
                  "One qubit per crop and per plot: 3 + 2 + 1 for the water rule",
                  "Qiskit needs at least 6 qubits to run QAOA",
                  "2<sup>6</sup> = 64 is the number of profit values in the table"],
         answer=0, level="concept",
         explain="Each variable x<sub>i</sub> = 1 means \"crop c on plot p\". Six binary decisions give 2<sup>6</sup> = 64 possible plans and need six qubits."),
    dict(q="With penalties A = B = 10 instead of 100, the lowest QUBO energy belongs to \"Soybean+Cotton+Tur | Cotton+Tur\". What went wrong?",
         options=["The optimiser got stuck in a local minimum",
                  "The penalty was smaller than the extra profit from breaking the rule, so breaking it became \"cheaper\"",
                  "Qiskit reversed the bit string",
                  "The water budget was set too high"],
         answer=1, level="concept",
         explain="A penalty must cost more than the largest gain from breaking the rule. With A = B = 10 the impossible plan has energy "
                 f"{A['small_penalty_top3'][0]['energy']:.0f}, lower than any legal plan."),
    dict(q="To turn a QUBO into an Ising Hamiltonian, each 0/1 variable x is replaced using a qubit's Z value z = ±1. Which substitution is used?",
         options=["x = z", "x = (1 + z)/2", "x = (1 − z)/2", "x = z²"],
         answer=2, level="concept",
         explain="Measuring |0⟩ gives z = +1 and |1⟩ gives z = −1, so x = (1 − z)/2 maps z = +1 to x = 0 and z = −1 to x = 1."),
    dict(q="One QAOA layer applies a cost layer and then a mixer layer. What does the mixer e<sup>−iβΣX</sup> do?",
         options=["Measures every qubit",
                  "Marks good plans with a phase that depends on their energy",
                  "Moves amplitude between plans, so that phase differences become probability differences",
                  "Removes the infeasible plans from the superposition"],
         answer=2, level="concept",
         explain="The cost layer only adds phases; the RX mixer lets amplitude flow between bit strings so the phases interfere (व्यतिकरण) and change the probabilities."),
    dict(q=f"At depth p = 1, QAOA gave P(plan obeys both rules) = {d[1]['P_feasible']:.2f}; at p = 3 it gave {d[3]['P_feasible']:.2f}. "
           "What does random guessing give?",
         options=["1/64 ≈ 0.016", "6/64 ≈ 0.094", "0.50", f"{d[4]['P_feasible']:.2f}"],
         answer=1, level="practical",
         explain="Only 6 of the 64 plans obey both rules, so a random plan is legal with probability 6/64. QAOA raises this to "
                 f"{d[3]['P_feasible']:.2f} at p = 3, but brute force on a laptop is still instant for 64 plans."),
    dict(q="Qiskit prints the measured bit string 100010. Which plan x = S1 C1 T1 S2 C2 T2 is it?",
         options=["100010 (Soybean | Cotton)", "010001 (Cotton | Tur)", "001010 (Tur | Cotton)", "It cannot be decoded without the circuit"],
         answer=1, level="practical",
         explain="Qiskit writes qubit 0 on the right, so the string must be reversed (b[::-1]): 100010 becomes 010001, Cotton on Plot-1 and Tur on Plot-2."),
    dict(q="In Hands-on B, why is the MinMaxScaler fitted on the training rows only?",
         options=["Because PennyLane cannot read the test rows",
                  "To prevent data leakage (डेटा रिसाव): test information must not shape the model",
                  "To make the angles larger than π",
                  "Because the test set has no labels"],
         answer=1, level="practical",
         explain="Fitting the scaler on all data lets the test set influence training, a common mistake in published ML studies."),
    dict(q="With angle encoding, a feature x becomes R<sub>Y</sub>(x) on a qubit that starts in |0⟩. What is ⟨Z⟩?",
         options=["sin x", "cos x", "cos²(x/2)", "x/π"],
         answer=1, level="concept",
         explain="R<sub>Y</sub>(x)|0⟩ = cos(x/2)|0⟩ + sin(x/2)|1⟩, so ⟨Z⟩ = cos²(x/2) − sin²(x/2) = cos x. The notebook prints both and they match."),
    dict(q=f"Over 5 random splits, the VQC scored {s['VQC (4 qubits, 2 layers)']['mean']:.3f} and the VQC without entanglement "
           f"{s['VQC without entanglement']['mean']:.3f}. What is the honest reading?",
         options=["Entanglement is what makes the VQC work",
                  "The difference is far smaller than the split-to-split spread, so entanglement made no clear difference here",
                  "The VQC beats random forest",
                  "The experiment is invalid because the numbers differ"],
         answer=1, level="concept",
         explain=f"The SDs are {s['VQC (4 qubits, 2 layers)']['sd']:.3f} and {s['VQC without entanglement']['sd']:.3f}; Bowles, Ahmed &amp; Schuld (2024) "
                 f"saw the same pattern. Random forest ({s['Random forest']['mean']:.3f}) beat both."),
    dict(q="In Hands-on B, the trained VQC was evaluated with 10, 100 and 1000 shots per prediction. Why does accuracy fall with fewer shots?",
         options=["The circuit changes when there are fewer shots",
                  "Each prediction is an estimate of ⟨Z⟩ from a sample; with few shots fields near the boundary flip at random",
                  "Fewer shots means fewer training epochs",
                  "Shots only matter for the quantum kernel"],
         answer=1, level="concept",
         explain=f"Accuracy was {B['shots_effect_seed0']['10']['mean']:.3f} with 10 shots and {B['shots_effect_seed0']['1000']['mean']:.3f} with 1000 "
                 "(exact 0.900): the standard error of an estimate shrinks as 1/√shots."),
    dict(q="VQE minimises E(θ) = ⟨ψ(θ)|Ĥ|ψ(θ)⟩. Why can a correct VQE energy never be below the exact ground-state energy E<sub>0</sub>?",
         options=["Because of the variational principle: any trial state gives E(θ) ≥ E<sub>0</sub>",
                  "Because Hartree–Fock is always exact",
                  "Because the optimiser stops early",
                  "Because energies are always positive"],
         answer=0, level="concept",
         explain="The variational principle (परिवर्तनशील सिद्धांत) makes every trial energy an upper bound; a VQE energy below the exact value signals a bug, such as a Hamiltonian for another bond length."),
    dict(q=f"For H₂, the correlation energy grows from about {1000 * C['h2_curve'][4]['exact'] - 1000 * C['h2_curve'][4]['hf']:.0f} mHa at 0.7 Å "
           f"to {1000 * C['h2_summary']['corr_at_2p5']:.0f} mHa at 2.5 Å. Why does this matter for fertiliser chemistry?",
         options=["It shows a quantum computer already beats classical chemistry codes",
                  "Mean-field (Hartree–Fock) fails exactly where bonds stretch and break, which is what a catalyst does",
                  "It proves FeMoco can be simulated on today's machines",
                  "Correlation energy is the energy released by the fertiliser"],
         answer=1, level="concept",
         explain="Catalysis is about stretching and breaking bonds; that is where electrons move together and mean field misses most. "
                 "FeMoco still needs fault-tolerant machines (Reiher et al. 2017: about 111 logical qubits)."),
]


def main():
    assert len(QUIZ) == 12
    for x in QUIZ:
        assert len(x["options"]) == 4 and 0 <= x["answer"] < 4
    # place the correct option at a varied position (the distractors keep their order)
    target = [0, 1, 2, 3, 1, 3, 3, 0, 2, 0, 3, 2]
    out = []
    for x, t in zip(QUIZ, target):
        opts = list(x["options"]); right = opts.pop(x["answer"]); opts.insert(t, right)
        out.append(dict(q=x["q"], options=opts, answer=t, explain=x["explain"], level=x["level"]))
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "s2_quiz.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print("results/s2_quiz.json:", len(out), "questions; answer positions", [x["answer"] for x in out])


if __name__ == "__main__":
    main()
