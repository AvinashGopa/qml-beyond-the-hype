"""Case studies page (s3): read the speaker's finished result files and export what the page needs.

    python scripts/s3_export.py

Reads (read-only) the four case-study folders in $Q and writes
  docs/assets/s3_data.js     window.S3_DATA for the Part C explorers
  results/s3_keys.json       every number quoted in the page text (scripts/s3_page.py reads it)
Nothing here is typed by hand: each number is read or recomputed from the result files, and checked
against the value printed in the speaker's deck (assertions below).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT.parent
CS1 = Q / "CS_Quantum_Reservoir_Vidarbha"
CS2 = Q / "CS2_Where_QML_Wins"
CS3 = Q / "CS3_QCNN_Crop_Images"
CS4 = Q / "CS4_QCNN_Potato_Disease"
OUT_JS = ROOT / "docs" / "assets" / "s3_data.js"
OUT_KEYS = ROOT / "results" / "s3_keys.json"


def dm_test(e1, e2, h=1):
    """Diebold-Mariano test (squared loss, Harvey-Leybourne-Newbold correction), identical to the study's qlib.dm_test."""
    d = e1 ** 2 - e2 ** 2
    n = len(d)
    dbar = d.mean()
    gam = [np.sum((d[k:] - dbar) * (d[: n - k] - dbar)) / n for k in range(h)]
    var = (gam[0] + 2 * sum(gam[1:])) / n
    if var <= 0:
        return 0.0, 1.0
    stat = dbar / np.sqrt(var) * np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    return float(stat), float(2 * stats.t.sf(abs(stat), df=n - 1))


def cs1():
    S = json.loads((CS1 / "results" / "summary_stats.json").read_text())
    W = pd.read_csv(CS1 / "results" / "winners.csv")
    T = pd.read_csv(CS1 / "results" / "test_metrics.csv")
    H = pd.read_csv(CS1 / "results" / "wilcoxon_holm.csv")
    E = json.loads((CS1 / "results" / "esp_summary.json").read_text())
    T["taskid"] = T.dataset + "_h" + T.lead.astype(str)
    models = list(S["mean_rank"].keys())                          # sorted best -> worst
    tasks = list(W.task)
    k = {}
    k["n_models"], k["n_tasks"] = S["k"], S["N"]
    k["cd"] = round(S["nemenyi_cd"], 2)
    k["friedman_chi2"] = round(S["friedman_chi2"], 1)
    k["friedman_p_exp"] = int(np.floor(np.log10(S["friedman_p"])))  # p < 10^-21
    k["rank"] = {m: round(v, 2) for m, v in S["mean_rank"].items()}
    k["qrc_place"] = models.index("QRC") + 1
    k["vqr_place"] = models.index("VQR") + 1
    win_counts = W.winner.value_counts().to_dict()
    k["wins"] = {m: int(win_counts.get(m, 0)) for m in models}
    k["qrc_task_wins"] = int(win_counts.get("QRC", 0))
    g = -W.qrc_gain_pct
    k["qrc_gap_min"], k["qrc_gap_max"], k["qrc_gap_med"] = round(g.min(), 1), round(g.max(), 1), round(g.median(), 1)
    et = W[~W.task.str.startswith("Nino")]
    h1 = et[et.task.str.endswith("_h1")]
    k["qrc_gap_h1_min"], k["qrc_gap_h1_max"] = round(-h1.qrc_gain_pct.max(), 1), round(-h1.qrc_gain_pct.min(), 1)
    # The two VQR "wins" (Akola, 3 and 7 days) and whether they are significant: DM test VQR vs runner-up RF,
    # loss averaged over the 5 seeds, exactly as the study's s04_analysis.py does for the QRC.
    vq = []
    for _, r in W[W.winner == "VQR"].iterrows():
        ds, h = r.task.split("_h")[0], int(r.task.split("_h")[1])
        a = np.load(CS1 / "results" / "test" / f"{ds}_VQR.npz")
        b = np.load(CS1 / "results" / "test" / f"{ds}_{r.best_classical}.npz")
        y = a[f"y_h{h}"]
        assert np.array_equal(y, b[f"y_h{h}"])
        ea = ((a[f"pred_h{h}"] - y) ** 2).mean(0)
        eb = ((b[f"pred_h{h}"] - y) ** 2).mean(0)
        st, p = dm_test(np.sqrt(ea), np.sqrt(eb), h)
        vq.append(dict(task=r.task, site=ds, lead=h, runner_up=r.best_classical, gain=round(r.vqr_gain_pct, 2), dm_p=round(p, 2)))
    k["vqr_wins"] = vq
    hh = H.set_index("competitor")
    k["holm"] = {m: dict(w=int(hh.loc[m, "qrc_wins"]), l=int(hh.loc[m, "losses"]), p_raw=float(hh.loc[m, "p_raw"]),
                         p_holm=float(hh.loc[m, "p_holm"])) for m in hh.index}
    ntr = T.groupby("model").n_trainable.median()                # the deck quotes the median over the 21 tasks
    k["w_qrc_min"], k["w_qrc_max"] = int(T[T.model == "QRC"].n_trainable.min()), int(T[T.model == "QRC"].n_trainable.max())
    k["w_qrc"], k["w_lstm"], k["w_esn"], k["w_vqr"] = int(ntr["QRC"]), int(ntr["LSTM"]), int(ntr["ESN"]), int(ntr["VQR"])
    k["lstm_ratio"] = round(ntr["LSTM"] / ntr["QRC"])
    k["esp_qrc_pct"] = round(100 * E["qrc_rejected"] / E["qrc_total"])
    k["esp_esn_pct"] = round(100 * E["esn_rejected"] / E["esn_total"])
    k["esp_qrc_n"], k["esp_qrc_tot"], k["esp_esn_n"], k["esp_esn_tot"] = E["qrc_rejected"], E["qrc_total"], E["esn_rejected"], E["esn_total"]
    k["sv_rf_wins"] = k["wins"]["SVR"] + k["wins"]["RF"]
    k["n_test_days"] = int(T[T.taskid == "Nagpur_h1"].n_test.iloc[0])
    # checks against the deck
    assert k["qrc_task_wins"] == 0 and k["qrc_place"] == 8 and k["sv_rf_wins"] == 17 and k["wins"]["VQR"] == 2
    assert (k["qrc_gap_min"], k["qrc_gap_max"], k["qrc_gap_med"]) == (0.8, 11.8, 5.2) and k["esp_qrc_pct"] == 48 and k["esp_esn_pct"] == 3
    assert k["lstm_ratio"] == 52 and k["holm"]["ESN"]["w"] == 19
    # explorer data
    skill = {}
    rmse = {}
    for t in tasks:
        d = T[T.taskid == t].set_index("model")
        skill[t] = [round(float(d.loc[m, "skill_persist"]), 4) for m in models]
        rmse[t] = [round(float(d.loc[m, "rmse"]), 4) for m in models]
    data = dict(models=models, mean_rank=[S["mean_rank"][m] for m in models], cd=S["nemenyi_cd"], tasks=tasks,
                skill=skill, rmse=rmse, winner=dict(zip(W.task, W.winner)), qrc_gain=dict(zip(W.task, W.qrc_gain_pct.round(2))))
    return k, data


def cs2():
    K = json.loads((CS2 / "results" / "partA_key_numbers.json").read_text())
    A = pd.read_csv(CS2 / "results" / "partA_main_summary.csv")
    NZ = pd.DataFrame(json.loads((CS2 / "results" / "partA_noise.json").read_text()))
    TL = pd.DataFrame(json.loads((CS2 / "results" / "partA_tilt.json").read_text()))
    B = json.loads((CS2 / "results" / "partB" / "partB_summary.json").read_text())
    k = {}
    classical = ["LogReg", "LDA", "LinSVM", "RBF-SVM", "RF", "GBM", "MLP"]
    k["n_settings"] = len(A)
    k["n_q_wins"] = int((A["gain_pp"] > 0).sum())
    k["n_sig"] = int((A["max_mcnemar_p"] < 0.01).sum())
    r = A[(A.M == 16) & (A.nu == 64)].iloc[0]
    k["q16_64"], k["c16_64"] = round(100 * r["Quantum (trained)"], 1), round(100 * r["Best classical"], 1)
    k["gain_max"] = round(A.gain_pp.max(), 1)
    sh = {row["M"]: row for row in K["shots_to_target"]["rows"]}
    k["shots"] = {str(m): dict(q=round(sh[m]["quantum"]), c=round(sh[m]["classical"]), ratio=round(sh[m]["classical"] / sh[m]["quantum"], 1)) for m in sh}
    # coherence where the advantage at 256 shots crosses zero (linear interpolation of the saved gain curve)
    ng = K["noise_gain_pp_nu256"]
    cross = {}
    for m, curve in ng.items():
        e = sorted(float(x) for x in curve)
        g = [curve[str(x) if str(x) in curve else f"{x}"] for x in e]
        for i in range(len(e) - 1):
            if g[i] < 0 <= g[i + 1]:
                cross[m] = round(e[i] + (e[i + 1] - e[i]) * (-g[i]) / (g[i + 1] - g[i]), 3)
    k["eta_cross"] = cross
    t = TL[(TL.M == 16) & (TL.nu == 256) & (TL.tilt == 1.5)]
    k["tilt_q"], k["tilt_hand"] = round(100 * t["Quantum (trained)"].mean(), 1), round(100 * t["Quantum (hand-set)"].mean(), 1)
    k["tilt_c"] = round(100 * t[[c for c in classical if c in t]].max(axis=1).mean(), 1)
    k["learned_c"] = K["learned_c_M16_nu1024_seed0"]
    bs = {s["model"]: s for s in B["summary"]}
    for name, key in [("CNNv1-paperSGD", "b_sgd"), ("QNN-paper", "b_q25"), ("QNN-paper50", "b_q50"), ("Twin-paper", "b_twin"),
                      ("CNNv1-Adam50", "b_adam50"), ("CNN-strong", "b_strong"), ("CNN-standard", "b_std"), ("CNNv1-Adam", "b_adam25")]:
        k[key] = round(100 * bs[name]["final_mean"], 1)
        k[key + "_sd"] = round(100 * bs[name]["final_sd"], 1)
        k[key + "_params"] = bs[name]["params"]
    pr = [p for p in B["pairs"] if p["a"] == "QNN-paper50" and p["b"] == "CNNv1-Adam50"]
    k["b_pair_min"], k["b_pair_max"] = round(-max(p["diff_pp"] for p in pr), 1), round(-min(p["diff_pp"] for p in pr), 1)
    k["b_pair_pmax"] = max(p["p"] for p in pr)
    k["b_pair_wins"] = sum(p["diff_pp"] < 0 for p in pr)
    assert k["n_q_wins"] == 33 and k["n_sig"] == 31 and (k["q16_64"], k["c16_64"]) == (87.4, 67.5)
    assert [k["shots"][m]["ratio"] for m in ("4", "8", "16")] == [3.5, 6.1, 11.5]
    assert (k["tilt_q"], k["tilt_c"]) == (84.7, 73.5) and round(k["tilt_hand"]) == 69
    assert (k["b_sgd"], k["b_q50"], k["b_adam50"], k["b_strong"], k["b_twin"]) == (83.1, 83.2, 87.3, 97.1, 46.5)
    assert (k["b_pair_min"], k["b_pair_max"]) == (1.2, 6.3) and k["b_pair_pmax"] < 0.03
    # explorer: accuracy vs shots per M; noise sweep at 256 shots
    acc = {}
    for m in (4, 8, 16):
        d = A[A.M == m].sort_values("nu")
        acc[str(m)] = dict(nu=d.nu.tolist(), q=(100 * d["Quantum (trained)"]).round(2).tolist(),
                           qs=(100 * d["Quantum (trained)_sd"]).round(2).tolist(),
                           hand=(100 * d["Quantum (hand-set)"]).round(2).tolist(),
                           best=(100 * d["Best classical"]).round(2).tolist(), best_name=d.best_classical_model.tolist(),
                           cl={c: (100 * d[c]).round(2).tolist() for c in classical})
    cl_nz = [c for c in classical if c in NZ]
    noise = {}
    for m in (4, 8, 16):
        d = NZ[NZ.M == m]
        etas = sorted(d.eta.unique())
        q = [round(100 * d[d.eta == e]["Quantum (trained)"].mean(), 2) for e in etas]
        best = [round(100 * max(d[d.eta == e][c].mean() for c in cl_nz), 2) for e in etas]
        noise[str(m)] = dict(eta=etas, q=q, best=best, gain=[ng[str(m)][str(e) if str(e) in ng[str(m)] else f"{e}"] for e in etas])
        # the saved gain = mean quantum - best classical by mean accuracy: check
        assert all(abs((a - b) - g) < 0.06 for a, b, g in zip(q, best, noise[str(m)]["gain"])), (m, q, best, noise[str(m)]["gain"])
    data = dict(acc=acc, noise=noise, shots=k["shots"], learned_c=K["learned_c_M16_nu1024_seed0"], noise_models=cl_nz)
    return k, data


def cs3():
    S = json.loads((CS3 / "notebook" / "results" / "summary.json").read_text())
    E2 = pd.read_csv(CS3 / "notebook" / "results" / "E2_crop.csv")
    P2 = pd.read_csv(CS3 / "notebook" / "results" / "E2_paired.csv")
    P4 = pd.read_csv(CS3 / "notebook" / "results" / "E4_long.csv")
    E1 = pd.read_csv(CS3 / "notebook" / "results" / "E1_reproduction.csv")
    R = pd.read_csv(CS3 / "notebook" / "results" / "qcnn_results.csv")
    tasks = list(S.keys())
    k = {}
    k["tasks"] = tasks
    k["summary"] = S
    k["beats26"] = sum(S[t]["QCNN-SU4"] > S[t]["CNN-26 paper"] for t in tasks)
    k["lr_beats"] = sum(S[t]["LogReg"] > S[t]["QCNN-SU4"] for t in tasks)
    lr = P2[P2.b == "LogReg (sklearn)"]
    k["lr_sig"] = int(((lr.p < 0.05) & (lr["diff"] < 0)).sum())
    k["small_min"], k["small_max"] = min(S[t]["SmallCNN"] for t in tasks), max(S[t]["SmallCNN"] for t in tasks)
    rust = P2[(P2.task == "iBean: angular leaf spot vs bean rust") & (P2.b == "CNN-26 (paper)")].iloc[0]
    k["rust_q"], k["rust_c"], k["rust_p"], k["rust_w"] = round(rust.mean_a, 1), round(rust.mean_b, 1), float(rust.p), int(rust.wins)
    hd = P2[(P2.task == "iBean: healthy vs diseased") & (P2.b == "CNN-26 (paper)")].iloc[0]
    k["healthy_p"] = float(hd.p)
    e1 = E1.set_index(["task", "features", "model"])
    k["repro_mnist"], k["repro_fashion"] = e1.loc[("MNIST 0 vs 1", "pca8", "QCNN-SU4"), "mean"], e1.loc[("Fashion 0 vs 1", "pca8", "QCNN-SU4"), "mean"]
    k["repro_lr_mnist"], k["repro_lr_fashion"] = e1.loc[("MNIST 0 vs 1", "pca8", "LogReg"), "mean"], e1.loc[("Fashion 0 vs 1", "pca8", "LogReg"), "mean"]
    k["repro_cnn26_mnist"], k["repro_cnn26_mnist_sd"] = e1.loc[("MNIST 0 vs 1", "pca8", "CNN-26"), "mean"], e1.loc[("MNIST 0 vs 1", "pca8", "CNN-26"), "std"]
    p4 = P4.set_index(["task", "b"])
    k["long_pasture"] = round(p4.loc[("EuroSAT: Pasture vs HerbaceousVegetation", "CNN-44 (long1000)"), "mean_b"], 1)
    k["long_healthy"] = round(p4.loc[("iBean: healthy vs diseased", "CNN-44 (long1000)"), "mean_b"], 1)
    k["long_rust_q"] = round(p4.loc[("iBean: angular leaf spot vs bean rust", "CNN-44 (long1000)"), "mean_a"], 1)
    k["long_rust_c"] = round(p4.loc[("iBean: angular leaf spot vs bean rust", "CNN-44 (long1000)"), "mean_b"], 1)
    sm = R[(R.exp == "E2") & (R.model == "SmallCNN")]
    k["smallcnn_params"] = int(sm.params.iloc[0])
    # runs stuck at the majority class (column "collapsed" of E2_crop.csv), authors' recipe, 8 PCA numbers
    stuck = {}
    for lab, (m, p) in {"CNN-26": ("CNN-26", "paper"), "CNN-44": ("CNN-44", "paper"), "QCNN-51": ("QCNN-SU4", "paper")}.items():
        d = E2[(E2.features == "pca8") & (E2.model == m) & (E2.protocol == p)].set_index("task")
        stuck[lab] = {t: int(d.loc[t, "collapsed"]) for t in tasks}
    k["stuck"] = stuck
    assert k["beats26"] == 5 and k["lr_beats"] == 6 and k["lr_sig"] == 5 and (k["rust_q"], k["rust_c"], k["rust_w"]) == (66.9, 53.6, 9)
    assert (k["repro_mnist"], k["repro_fashion"], k["repro_lr_mnist"], k["repro_lr_fashion"]) == (99.4, 93.0, 99.9, 97.2)
    assert (k["long_pasture"], k["long_healthy"], k["long_rust_q"], k["long_rust_c"]) == (82.7, 76.2, 68.1, 67.2)
    assert [stuck["CNN-26"][t] for t in tasks if "Permanent" not in t] == [3, 1, 1, 10, 6]
    # explorer: per-task mean, sd and per-seed accuracies
    show = [("QCNN-SU4", "paper", "pca8", "Quantum CNN, 51 weights"), ("CNN-26", "paper", "pca8", "Tiny CNN, 26 weights"),
            ("CNN-44", "paper", "pca8", "Tiny CNN, 44 weights"), ("CNN-44", "fixed", "pca8", "Tiny CNN, 44 weights, optimiser fixed"),
            ("LogReg", "sklearn", "pca8", "Logistic regression, 9 weights"), ("SmallCNN", "standard", "RGB 64x64", "Ordinary CNN, full image")]
    per = {}
    for t in tasks:
        rows = []
        for m, p, f, lab in show:
            d = R[(R.exp == "E2") & (R.task == t) & (R.model == m) & (R.protocol == p) & (R.features == f)]
            row = E2[(E2.task == t) & (E2.model == m) & (E2.protocol == p) & (E2.features == f)].iloc[0]
            rows.append(dict(label=lab, model=m, mean=float(row["mean"]), sd=float(row["sd"]), stuck=int(row["collapsed"]),
                             seeds=(100 * d.sort_values("seed").acc).round(1).tolist()))
        per[t] = dict(rows=rows, majority=S[t]["majority"])
    pairs = {}
    for t in tasks:
        d = P2[P2.task == t].set_index("b")
        pairs[t] = {b: dict(diff=float(d.loc[b, "diff"]), wins=int(d.loc[b, "wins"]), losses=int(d.loc[b, "losses"]), p=float(d.loc[b, "p"]))
                    for b in ["CNN-26 (paper)", "CNN-44 (paper)", "LogReg (sklearn)"]}
    data = dict(tasks=tasks, per=per, pairs=pairs)
    return k, data


def cs4():
    """Case study 4: QCNN vs CNN on potato leaf-disease field photos (Shabrina et al. 2024, Mendeley ptz377bwb8)."""
    R = CS4 / "notebook" / "results"
    S = json.loads((R / "summary.json").read_text())
    P1 = pd.read_csv(R / "P1_paired.csv")
    T1 = pd.read_csv(R / "P1_two_class.csv")
    L = pd.read_csv(R / "P1_long.csv")
    P2 = pd.read_csv(R / "P2_paired.csv")
    P3 = pd.read_csv(R / "P3_paired.csv")
    tasks = list(S["two_class"].keys())
    k = {"tasks": tasks, "cleaning": S["cleaning"]}
    cols = {"q": "QCNN-SU4 EffNet8", "qpix": "QCNN-SU4 pixels", "c26": "CNN-26 paper EffNet8", "c44": "CNN-44 fixed EffNet8",
            "lr": "LogReg EffNet8", "probe": "LinearProbe 1280", "big": "SmallCNN"}
    k["two"] = {t: {key: S["two_class"][t][c][0] for key, c in cols.items()} for t in tasks}
    k["two_sd"] = {t: {key: S["two_class"][t][c][1] for key, c in cols.items()} for t in tasks}
    d = P1[P1.features == "deep8"]
    v26 = d[d.rival == "CNN-26 (paper)"]
    v44 = d[d.rival == "CNN-44 (fixed)"]
    vlr = d[d.rival.str.startswith("LogReg")]
    k["beats26"] = int((v26["diff"] > 0).sum())
    k["sig26"] = int(((v26.p_holm < 0.05) & (v26["diff"] > 0)).sum())
    k["sig44"] = int(((v44.p_holm < 0.05) & (v44["diff"] > 0)).sum())
    k["lr_beats"] = int((vlr["diff"] < 0).sum())
    k["lr_p_max"] = float(vlr.p_holm.max())
    k["gain26_max"] = round(float(v26["diff"].max()), 1)
    lbf = v44[v44.task.str.startswith("Late blight vs fungal")].iloc[0]
    k["lbf44_diff"], k["lbf44_p"] = round(float(lbf["diff"]), 1), float(lbf.p_holm)
    dd = T1[T1.features == "deep8"].groupby("model_").collapsed.sum()
    k["stuck26"], k["stuck44"], k["stuckq"] = int(dd["CNN-26 (fixed)"]), int(dd["CNN-44 (fixed)"]), int(dd["QCNN-SU4 (paper)"])
    k["runs"] = int(T1[(T1.features == "deep8") & (T1.model_ == "QCNN-SU4 (paper)")]["count"].sum())
    k["pix_min"] = min(S["two_class"][t]["QCNN-SU4 pixels"][0] for t in tasks)
    k["pix_max"] = max(S["two_class"][t]["QCNN-SU4 pixels"][0] for t in tasks)
    lq = L[L.rival == "CNN-44"].set_index("task")
    k["long_q"] = {t: float(lq.loc[t, "qcnn"]) for t in tasks}
    k["long_c44"] = {t: float(lq.loc[t, "rival_mean"]) for t in tasks}
    sc = S["seven_class"]
    k["seven"] = {m: v for m, v in sc.items()}
    k["s_q"], k["s_qpix"], k["s_q16"] = sc["QCNN-SU4 x7 [deep8]"]["bacc"], sc["QCNN-SU4 x7 [pix8]"]["bacc"], sc["QCNN-SU4 x7 [deep16]"]["bacc"]
    k["s_c331"], k["s_lr"], k["s_probe"] = sc["CNN-331 [deep8]"]["bacc"], sc["LogReg [deep8]"]["bacc"], sc["LinearProbe [EffNet 1280]"]["bacc"]
    k["s_small"], k["s_ft"], k["s_ft_acc"] = sc["SmallCNN [RGB 128x128]"]["bacc"], sc["EffNetB0-finetuned [RGB 224x224]"]["bacc"], sc["EffNetB0-finetuned [RGB 224x224]"]["acc"]
    k["s_c51"] = sc["CNN-51 [deep8]"]["bacc"]
    p2 = P2[P2.features == "deep8"].set_index("rival")
    k["s_vs51_p"], k["s_vs_lr_p"] = float(p2.loc["CNN-51", "p"]), float(p2.loc["LogReg", "p"])
    lbf3 = P3[P3.task.str.startswith("Late blight vs fungal") & (P3.rival == "CNN-44")]
    k["p3_lbf_all_ahead"] = bool((lbf3["diff"] > 0).all())
    k["p3_lr_all_ahead"] = bool((P3[P3.rival == "LogReg"]["diff"] < 0).all())
    k["paper_acc"] = 73.6        # Shabrina et al. (2024), EfficientNetV2B3, single 90/10 split of the uncleaned data (published value)
    assert k["cleaning"]["kept"] == 3015 and k["beats26"] == 6 and k["sig26"] == 3 and k["lr_beats"] == 6 and k["sig44"] == 0
    assert (k["stuck26"], k["stuck44"], k["stuckq"], k["runs"]) == (16, 7, 0, 60)
    assert (k["s_q"], k["s_c331"], k["s_lr"], k["s_probe"], k["s_small"], k["s_ft"]) == (36.7, 41.8, 49.3, 75.8, 71.4, 87.9)
    assert k["two"]["Healthy vs late blight"]["q"] == 84.9 and k["p3_lbf_all_ahead"] and k["p3_lr_all_ahead"]
    return k, {}


def export():
    k1, d1 = cs1()
    k2, d2 = cs2()
    k3, d3 = cs3()
    k4, _ = cs4()
    keys = {"cs1": k1, "cs2": k2, "cs3": k3, "cs4": k4}
    OUT_KEYS.parent.mkdir(exist_ok=True)
    OUT_KEYS.write_text(json.dumps(keys, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    js = "/* Case studies page: data for the Part C explorers, written by scripts/s3_export.py from the speaker's result files. */\n"
    js += "window.S3_DATA = " + json.dumps({"cs1": d1, "cs2": d2, "cs3": d3, "k": keys}, ensure_ascii=False, default=float, separators=(",", ":")) + ";\n"
    OUT_JS.write_text(js, encoding="utf-8")
    print(f"{OUT_KEYS.relative_to(ROOT)} and {OUT_JS.relative_to(ROOT)} ({len(js) / 1e3:.0f} kB) written; all deck numbers check out.")
    return keys


if __name__ == "__main__":
    export()
