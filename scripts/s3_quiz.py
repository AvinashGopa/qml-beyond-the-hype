"""Case studies page (s3): 12 quiz questions -> results/s3_quiz.json (numbers read from results/s3_keys.json)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
K = json.loads((ROOT / "results" / "s3_keys.json").read_text(encoding="utf-8"))
k1, k2, k3, k4 = K["cs1"], K["cs2"], K["cs3"], K["cs4"]

QUIZ = [
    dict(q="In Case study 1 (Vidarbha ET<sub>0</sub> and Niño-3.4), on how many of the 21 forecasting tasks was the quantum reservoir computer the most accurate model?",
         options=[f"{k1['qrc_task_wins']}", "7", "11", "17"], answer=0, level="concept",
         explain=f"None. SVR and random forest won {k1['sv_rf_wins']} of 21 tasks; the quantum reservoir finished {k1['qrc_place']}th of 11 on mean rank."),
    dict(q="The variational quantum regressor (VQR) was nominally best on two Akola tasks. What does the Diebold–Mariano test say about those two wins?",
         options=["Both are significant at p &lt; 0.01", "They are not significant (p = "
                  f"{k1['vqr_wins'][0]['dm_p']:.2f} and {k1['vqr_wins'][1]['dm_p']:.2f})", "Only the 7-day win is significant",
                  "The test was not run"], answer=1, level="practical",
         explain=f"The margins over random forest were only {k1['vqr_wins'][1]['gain']:.1f}–{k1['vqr_wins'][0]['gain']:.1f} % and well inside the noise."),
    dict(q="Where did the quantum reservoir genuinely do well in Case study 1?",
         options=["It beat random forest on every site", "It beat its classical twin, the echo state network, on 19 of 21 tasks, and tied an LSTM with about 52 times fewer trained weights",
                  "It won all Niño-3.4 tasks", "It needed no data at all"], answer=1, level="concept",
         explain="A like-for-like win (quantum vs classical reservoir) and a cost result (few weights, no gradient descent), not an accuracy record."),
    dict(q=f"Why did {k1['esp_qrc_pct']} % of random quantum-reservoir settings fail in Case study 1?",
         options=["They ran out of qubits", "They never forgot their starting state (no fading memory), so forecasts drifted",
                  "They needed too many shots", "Their ridge read-out could not be fitted"], answer=1, level="concept",
         explain=f"A reservoir must forget where it started (echo-state property). Strongly disordered quantum reservoirs did not; only {k1['esp_esn_pct']} % of classical ESN settings failed."),
    dict(q="In Case study 2A, why can an entangled network of M sensor qubits need about M times fewer shots than M independent sensors?",
         options=["Entangled qubits are more stable", "The M phases add up inside the quantum state before measurement, so there is only one shot noise instead of M",
                  "Classical ML cannot use more than one feature", "The quantum side gets more shots"], answer=1, level="concept",
         explain=f"Standard quantum limit vs Heisenberg limit: the measured savings were {k2['shots']['4']['ratio']}×, {k2['shots']['8']['ratio']}× and {k2['shots']['16']['ratio']}× for 4, 8 and 16 qubits."),
    dict(q="What is the honest limit of the Case study 2A result?",
         options=["It used real gravimeters in Vidarbha", "It is a simulation: no entangled gravimeter network exists yet, and at 16 qubits each qubit must keep above about "
                  f"{round(100 * k2['eta_cross']['16'])} % coherence", "Classical ML won most settings", "It only worked with 1 shot"], answer=1, level="practical",
         explain=f"Quantum beat the best of seven tuned classical models in {k2['n_q_wins']} of {k2['n_settings']} simulated settings, but an entangled state decoheres M times faster."),
    dict(q="In the EuroSAT replica (Case study 2B), what happened to the published 92 % accuracy of the hybrid quantum CNN?",
         options=[f"It was not reproduced: {k2['b_q50']} %, while the same classical CNN trained with Adam reached {k2['b_adam50']} %",
                  "It was reproduced exactly", "It rose to 97 %", "The code could not be run"], answer=0, level="concept",
         explain=f"The classical baseline in the paper was trained with slow plain SGD; trained like the quantum model it won. An ordinary modern CNN reached {k2['b_strong']} %."),
    dict(q="Case study 3: the quantum CNN beat the 26-weight classical CNN on 5 of 6 crop tasks. What is the main reason?",
         options=["Quantum superposition sees the whole image", "Tiny ReLU CNNs often got stuck guessing one class; the QCNN always trained",
                  "The QCNN had far more parameters", "The QCNN used real quantum hardware"], answer=1, level="concept",
         explain="Its advantage is reliability of training, not extra power: a tiny CNN that does train is as good or better on the satellite tasks."),
    dict(q="Which baseline beat the quantum CNN on all six crop tasks of Case study 3?",
         options=["Nothing beat it", "A 44-weight CNN", "A 26-weight CNN", "Logistic regression with 9 weights on the same 8 PCA numbers"], answer=3, level="practical",
         explain=f"Logistic regression was higher on all {k3['lr_beats']} tasks (significantly on {k3['lr_sig']}); an ordinary CNN on the full image reached {k3['small_min']:.0f}–{k3['small_max']:.0f} %."),
    dict(q="Which item is NOT on the speaker's checklist for reading a quantum ML paper?",
         options=["Compare with tuned classical baselines on the same features", "Report the shot budget and whether results are simulation or hardware",
                  "Release code and data", "Report only the best seed to keep the paper short"], answer=3, level="practical",
         explain="The checklist asks for several seeds or splits with mean ± SD, statistical tests, ablations, honest cost and released code and data."),
    dict(q="In Case study 4 (potato leaf disease photos), what was found in the published dataset before any model was trained?",
         options=["Nothing: it was used as downloaded", f"{k4['cleaning']['conflicting_label_copies']} files were copies of 6 photos filed in two different classes, and {k4['cleaning']['same_class_copies']} photos appeared twice in the same class",
                  "Half of the photos were blank", "All late blight photos were mislabelled"], answer=1, level="practical",
         explain="Duplicates let a copy of a test photo sit in the training set and make every model look better; they were removed and near-copies kept on one side of each split."),
    dict(q="On all seven potato-disease classes, how did seven voting quantum CNNs compare with a fine-tuned classical EfficientNet-B0?",
         options=[f"{k4['s_q']} % against {k4['s_ft']} % balanced accuracy", "The QCNN won by 5 points", "They tied", "The QCNN could not be trained"],
         answer=0, level="concept",
         explain=f"The QCNN sees only 8 numbers per photo; the classical network sees the whole photo. Even logistic regression on the same 8 numbers scored {k4['s_lr']} %."),
]


# move the correct option to a chosen position so that answers are spread over a-d
TARGET = [0, 1, 2, 0, 3, 2, 0, 1, 3, 2, 3, 1]
for q, t in zip(QUIZ, TARGET):
    right = q["options"].pop(q["answer"])
    q["options"].insert(t, right)
    q["answer"] = t


def main():
    assert len(QUIZ) == 12 and all(len(q["options"]) == 4 for q in QUIZ)
    (ROOT / "results" / "s3_quiz.json").write_text(json.dumps(QUIZ, indent=1, ensure_ascii=False), encoding="utf-8")
    print("results/s3_quiz.json:", len(QUIZ), "questions; answer positions", [q["answer"] for q in QUIZ])


if __name__ == "__main__":
    main()
