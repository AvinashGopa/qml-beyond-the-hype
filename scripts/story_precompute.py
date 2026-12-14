"""Numbers for the story page (docs/story.html): "Why quantum, why quantum machine learning, and what impact".

    "$Q/.venv/bin/python" scripts/story_precompute.py

Reads the speaker's own results files (read-only) and runs a few small Qiskit circuits (exact simulator, fixed seeds).
Writes results/story_keys.json (every number quoted in the text) and docs/assets/story_data.js (window.STORY_DATA for the widgets).
"""
import csv
import json
import math
import statistics
from pathlib import Path

import numpy as np
import qiskit
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT.parent
OUT_KEYS = ROOT / "results" / "story_keys.json"
OUT_JS = ROOT / "docs" / "assets" / "story_data.js"


def jload(rel):
    return json.loads((Q / rel).read_text(encoding="utf-8"))


def rows(rel):
    with open(Q / rel, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


K = {"versions": {"qiskit": qiskit.__version__, "numpy": np.__version__}}

# ------------------------------------------------------------------ L1 lecture results
L = jload("L1_Lecture_QML_Agri_Climate/results/lecture_results.json")
K["three_circuits"] = L["three_circuits_1000_shots"]
K["sv_bytes"] = {int(k): v for k, v in L["statevector_bytes"].items()}
for n, b in K["sv_bytes"].items():
    assert b == 16 * 2 ** n, (n, b)
K["bp_var"] = {int(k): v for k, v in L["barren_plateau_var"].items()}
ns = np.array(sorted(K["bp_var"]))
lv = np.log([K["bp_var"][n] for n in ns])
slope, icpt = np.polyfit(ns, lv, 1)
assert abs(slope - L["barren_fit_slope_per_qubit"]) < 1e-6, slope
K["bp_slope"] = float(slope)
K["bp_intercept"] = float(icpt)
K["bp_factor_per_qubit"] = float(math.exp(slope))           # variance multiplied by this per extra qubit
K["bp_var_50"] = float(math.exp(icpt + slope * 50))          # extrapolation, labelled as such on the page
K["bp_shots_50"] = float(1 / K["bp_var_50"])
K["shots_true_p"] = L["shots_true_p"]
K["shots_sd_obs"] = L["shots_sd_observed"]
K["shots_sd_th"] = L["shots_sd_theory"]
K["anim_shots_est"] = L["anim_shots_final_estimate"]

# ------------------------------------------------------------------ Qiskit runs for the widgets (exact simulator, seeded)
sampler = StatevectorSampler(seed=2026)


def counts_of(qc, shots):
    res = sampler.run([qc], shots=shots).result()[0]
    return res.data.meas.get_counts()


# (a) two-path interference: H, phase P(phi), H; 1000 shots per phase
interf = []
for i in range(25):
    phi = i * math.pi / 12
    qc = QuantumCircuit(1)
    qc.h(0)
    qc.p(phi, 0)
    qc.h(0)
    qc.measure_all()
    c = counts_of(qc, 1000)
    interf.append({"deg": i * 15, "n0": c.get("0", 0), "n1": c.get("1", 0), "p0": math.cos(phi / 2) ** 2})
K["interf"] = interf
K["interf_phi0_n0"] = interf[0]["n0"]
K["interf_phi180_n1"] = interf[12]["n1"]

# (b) one qubit RY(theta): shots of 10, 100, 1000 at each angle
ry = []
for deg in range(0, 181, 15):
    th = math.radians(deg)
    rec = {"deg": deg, "p1": math.sin(th / 2) ** 2}
    for shots in (10, 100, 1000):
        qc = QuantumCircuit(1)
        qc.ry(th, 0)
        qc.measure_all()
        rec[f"k{shots}"] = counts_of(qc, shots).get("1", 0)
    ry.append(rec)
K["ry"] = ry

# (c) Bell pair, 1000 shots (re-run here to show the same pattern as the lecture)
qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
qc.measure_all()
K["bell_rerun"] = counts_of(qc, 1000)

# ------------------------------------------------------------------ hardware arithmetic
K["fid2q"] = 0.96
K["fid1q"] = 0.997
K["fid_50"] = 0.96 ** 50
K["grover_N"] = 1_000_000
K["grover_steps"] = round(math.pi / 4 * math.sqrt(1_000_000))
K["two_pow_50"] = 2 ** 50

# ------------------------------------------------------------------ Hands-on A (QAOA)
A = jload("HA_QAOA_Crop_Allocation/results/handsonA_results.json")
K["ha_opt_plan"] = A["optimum"]["plan"]
K["ha_opt_profit"] = A["optimum"]["profit"]
K["ha_n_feasible"] = A["n_feasible"]
K["ha_n_plans"] = 2 ** 6
K["ha_random_feasible"] = A["n_feasible"] / 2 ** 6
K["ha_random_opt"] = A["random_guess_P_opt"]
K["ha_depth"] = [{"p": d["p"], "P_feasible": d["P_feasible"], "P_opt": d["P_opt"], "best": d["best_sampled_plan"],
                  "rank": d["rank_of_optimum"], "shots": d["shots"]} for d in A["qaoa_by_depth"]]
K["ha_p3_feasible"] = A["qaoa_by_depth"][2]["P_feasible"]
K["ha_p3_opt"] = A["qaoa_by_depth"][2]["P_opt"]

# ------------------------------------------------------------------ Hands-on B (VQC)
B = jload("HB_VQC_Crop_Classifier/results/handsonB_results.json")
K["hb"] = {m: v["mean"] for m, v in B["summary"].items()}
K["hb_sd"] = {m: v["sd"] for m, v in B["summary"].items()}
K["hb_params"] = B["vqc_n_params"]
K["hb_n_splits"] = len(B["repeated_splits"])

# ------------------------------------------------------------------ Hands-on C (VQE)
C = jload("HC_VQE_Fertiliser_Chemistry/results/handsonC_results.json")
K["hc_h2_err"] = C["h2_eq"]["vqe_error"]
K["hc_h2_exact"] = C["h2_eq"]["exact"]
K["hc_h2_qubits"] = C["h2_eq"]["qubits"]
K["hc_n2_qubits"] = C["n2"]["qubits"]
K["hc_n2_err"] = C["n2"]["vqe"] - C["n2"]["exact"]
K["hc_scaling"] = C["scaling"]
fem = [s for s in C["scaling"] if s["system"].startswith("FeMoco")][0]
K["femoco_qubits"] = fem["qubits"]
K["femoco_bytes"] = fem["memory_bytes"]

# ------------------------------------------------------------------ Case study 1 (QRC, Vidarbha)
S1 = jload("CS_Quantum_Reservoir_Vidarbha/results/summary_stats.json")
K["cs1_mean_rank"] = S1["mean_rank"]
order = sorted(S1["mean_rank"], key=S1["mean_rank"].get)
K["cs1_order"] = order
K["cs1_qrc_rank"] = order.index("QRC") + 1
K["cs1_vqr_rank"] = order.index("VQR") + 1
K["cs1_n_models"] = S1["k"]
K["cs1_n_tasks"] = S1["N"]
K["cs1_qrc_wins"] = S1["qrc_task_wins"]
win = rows("CS_Quantum_Reservoir_Vidarbha/results/winners.csv")
assert len(win) == S1["N"]
K["cs1_winner_counts"] = {m: sum(r["winner"] == m for r in win) for m in sorted({r["winner"] for r in win})}
K["cs1_vqr_wins"] = [{"task": r["task"], "gain": float(r["vqr_gain_pct"])} for r in win if r["winner"] == "VQR"]
wh = {r["competitor"]: r for r in rows("CS_Quantum_Reservoir_Vidarbha/results/wilcoxon_holm.csv")}
K["cs1_vs_esn"] = [int(wh["ESN"]["qrc_wins"]), int(wh["ESN"]["losses"]), float(wh["ESN"]["p_holm"])]
K["cs1_vs_lstm"] = [int(wh["LSTM"]["qrc_wins"]), int(wh["LSTM"]["losses"]), float(wh["LSTM"]["p_holm"])]
tm = rows("CS_Quantum_Reservoir_Vidarbha/results/test_metrics.csv")
med = {m: statistics.median(float(r["n_trainable"]) for r in tm if r["model"] == m) for m in ("QRC", "LSTM")}
K["cs1_w_qrc"], K["cs1_w_lstm"] = med["QRC"], med["LSTM"]
K["cs1_w_ratio"] = med["LSTM"] / med["QRC"]
esp = jload("CS_Quantum_Reservoir_Vidarbha/results/esp_summary.json")
K["cs1_esp_fail"] = esp["qrc_rejected"] / esp["qrc_total"]
K["cs1_esp_fail_esn"] = esp["esn_rejected"] / esp["esn_total"]
# Is there a significance test of VQR against the best classical model? (dm_tests.csv compares the QRC only.)
dm = rows("CS_Quantum_Reservoir_Vidarbha/results/dm_tests.csv")
K["cs1_dm_has_vqr_vs_best"] = False  # every row of dm_tests.csv is "QRC vs competitor"
assert all("competitor" in r for r in dm)

# ------------------------------------------------------------------ Case study 2 (where QML wins)
A2 = rows("CS2_Where_QML_Wins/results/partA_main_summary.csv")
gains = [float(r["gain_pp"]) for r in A2]
K["cs2_n_settings"] = len(A2)
K["cs2_n_wins"] = sum(g > 0 for g in gains)
K["cs2_n_sig"] = sum(float(r["max_mcnemar_p"]) < 0.01 for r in A2)
r16 = [r for r in A2 if r["M"] == "16" and r["nu"] == "64"][0]
K["cs2_16_64"] = [float(r16["Quantum (trained)"]), float(r16["Best classical"])]
kn = jload("CS2_Where_QML_Wins/results/partA_key_numbers.json")
K["cs2_shot_ratio"] = {r["M"]: r["classical"] / r["quantum"] for r in kn["shots_to_target"]["rows"]}
pb = {r["model"]: r for r in jload("CS2_Where_QML_Wins/results/partB/partB_summary.json")["summary"]}
K["cs2b_qnn"] = pb["QNN-paper50"]["final_mean"]
K["cs2b_cnn_adam"] = pb["CNNv1-Adam50"]["final_mean"]
K["cs2b_cnn_modern"] = pb["CNN-strong"]["final_mean"]
K["cs2b_cnn_paper"] = pb["CNNv1-paperSGD"]["final_mean"]
K["cs2b_paper_claim"] = 0.92    # Sebastianelli et al. 2022 as quoted in the speaker's CS2 deck

# ------------------------------------------------------------------ Case study 3 (QCNN)
S3 = jload("CS3_QCNN_Crop_Images/notebook/results/summary.json")
K["cs3"] = S3
K["cs3_n_tasks"] = len(S3)
K["cs3_beats_cnn26"] = sum(v["QCNN-SU4"] > v["CNN-26 paper"] for v in S3.values())
K["cs3_lr_beats"] = sum(v["LogReg"] > v["QCNN-SU4"] for v in S3.values())
K["cs3_small_beats"] = sum(v["SmallCNN"] > v["QCNN-SU4"] for v in S3.values())
K["cs3_level_cnn44"] = sum(abs(v["QCNN-SU4"] - v["CNN-44 paper"]) < 5 for v in S3.values())
E1 = rows("CS3_QCNN_Crop_Images/notebook/results/E1_reproduction.csv")
pick = lambda t: float([r for r in E1 if r["task"] == t and r["features"] == "pca8" and r["model"] == "QCNN-SU4"][0]["mean"])
K["cs3_mnist"], K["cs3_fashion"] = pick("MNIST 0 vs 1"), pick("Fashion 0 vs 1")
pairs = rows("CS3_QCNN_Crop_Images/notebook/results/E2_paired.csv")
sr = [r for r in pairs if r["task"] == "iBean: angular leaf spot vs bean rust" and r["b"] == "CNN-26 (paper)"][0]
K["cs3_spot_rust"] = [float(sr["mean_a"]), float(sr["mean_b"]), float(sr["p"]), int(sr["wins"])]

OUT_KEYS.parent.mkdir(parents=True, exist_ok=True)
OUT_KEYS.write_text(json.dumps(K, indent=1, ensure_ascii=False), encoding="utf-8")
OUT_JS.write_text("window.STORY_DATA = " + json.dumps({"keys": K}, ensure_ascii=False) + ";\n", encoding="utf-8")
print("wrote", OUT_KEYS.relative_to(ROOT), "and", OUT_JS.relative_to(ROOT))
for k in ("bp_factor_per_qubit", "bp_var_50", "bp_shots_50", "interf_phi0_n0", "interf_phi180_n1", "fid_50", "ha_p3_feasible",
          "ha_random_feasible", "cs1_qrc_rank", "cs1_vqr_rank", "cs1_vqr_wins", "cs1_w_ratio", "cs1_esp_fail", "cs2_n_settings", "cs2_n_wins",
          "cs2_n_sig", "cs2_16_64", "cs2_shot_ratio", "cs2b_qnn", "cs2b_cnn_adam", "cs2b_cnn_modern", "cs3_beats_cnn26", "cs3_lr_beats",
          "cs3_small_beats", "cs3_level_cnn44", "cs3_mnist", "cs3_fashion", "cs3_spot_rust", "bell_rerun", "grover_steps", "femoco_bytes"):
    print(f"  {k}: {K[k]}")
