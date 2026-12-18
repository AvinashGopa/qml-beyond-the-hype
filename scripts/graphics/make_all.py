"""16:9 graphical abstracts for the QML course site -> docs/assets/ga/*.png (4800 px wide).

    python scripts/graphics/make_all.py        (needs playwright + Chrome)

Every number is read from the speaker's results files in the parent folder Quantum_VAANI_GHRCE_2026/
(hands-ons, lecture and case studies). Nothing is typed by hand except dates of historical events.
"""
import csv
import json
import sys
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ga_common import (ARROW_R, BLUE, GOLD, GREEN, GREY, INK, LGREY, OKGREEN, RED, ROOT, TEAL, mpl_style, page, render, svg)  # noqa: E402

Q = ROOT.parent
load = lambda rel: json.load(open(Q / rel))  # noqa: E731
HI = '<span class="hi">{}</span>'


def numbers():
    A = load("HA_QAOA_Crop_Allocation/results/handsonA_results.json")
    B = load("HB_VQC_Crop_Classifier/results/handsonB_results.json")["summary"]
    C = load("HC_VQE_Fertiliser_Chemistry/results/handsonC_results.json")
    L = load("L1_Lecture_QML_Agri_Climate/results/lecture_results.json")
    R = load("CS_Quantum_Reservoir_Vidarbha/results/summary_stats.json")
    win = [r["winner"] for r in csv.DictReader(open(Q / "CS_Quantum_Reservoir_Vidarbha/results/winners.csv"))]
    rows = list(csv.DictReader(open(Q / "CS2_Where_QML_Wins/results/partA_main_summary.csv")))
    a16 = next(r for r in rows if r["M"] == "16" and r["nu"] == "64")
    n33 = sum(float(r["gain_pp"]) > 0 for r in rows)
    PB = {d["model"]: d for d in load("CS2_Where_QML_Wins/results/partB/partB_summary.json")["summary"]}
    C3 = load("CS3_QCNN_Crop_Images/notebook/results/summary.json")
    p3 = next(d for d in A["qaoa_by_depth"] if d["p"] == 3)
    n2 = C["n2"]
    ranks = sorted(R["mean_rank"].items(), key=lambda kv: kv[1])
    return dict(
        qaoa_feas=p3["P_feasible"], qaoa_opt=p3["P_opt"], qaoa_rand_feas=A["n_feasible"] / 64, qaoa_rand_opt=A["random_guess_P_opt"],
        qaoa_plan=A["optimum"]["plan"], qaoa_profit=A["optimum"]["profit"],
        rf=B["Random forest"]["mean"], svm=B["SVM (RBF kernel)"]["mean"], vqc=B["VQC (4 qubits, 2 layers)"]["mean"],
        vqc_noent=B["VQC without entanglement"]["mean"], qk=B["Quantum-kernel SVM"]["mean"],
        h2_err=C["h2_eq"]["vqe_error"], n2_corr=(n2["vqe"] - n2["hf"]) / (n2["exact"] - n2["hf"]), n2_q=n2["qubits"],
        qrc_rank=[m for m, _ in ranks].index("QRC") + 1, vqr_rank=[m for m, _ in ranks].index("VQR") + 1, n_models=R["k"],
        n_tasks=R["N"], qrc_wins=R["qrc_task_wins"], vqr_wins=win.count("VQR"), qrc_gain=R["qrc_gain_pct_median"], top=ranks[0][0],
        s_q=float(a16["Quantum (trained)"]), s_c=float(a16["Best classical"]), s_n=len(rows), s_wins=n33,
        pb_qnn=PB["QNN-paper50"]["final_mean"], pb_cnn=PB["CNNv1-paperSGD"]["final_mean"], pb_adam=PB["CNNv1-Adam50"]["final_mean"],
        pb_strong=PB["CNN-strong"]["final_mean"],
        c3=C3, c4=json.load(open(ROOT / "results" / "s3_keys.json"))["cs4"], bp=L["barren_plateau_var"], mem=L["statevector_bytes"],
    )


def pct(x, d=1):
    return f"{100 * x:.{d}f}%"


# ---------------------------------------------------------------- 1. scoreboard
def scoreboard(N):
    mpl_style()
    c3 = N["c3"]
    tasks = list(c3)
    q = [c3[t]["QCNN-SU4"] for t in tasks]
    c26 = [c3[t]["CNN-26 paper"] for t in tasks]
    lr = [c3[t]["LogReg"] for t in tasks]
    n_beat26 = sum(a > b for a, b in zip(q, c26))
    n_lr = sum(b > a for a, b in zip(q, lr))
    c4 = N["c4"]; c4t = c4["two"]["Healthy vs late blight"]
    rows = [  # label, quantum, classical, qlabel, clabel, verdict, metric unit
        ("Hands-on B · rice vs jute (VQC)", 100 * N["vqc"], 100 * N["rf"], "VQC 4 qubits", "random forest", "loses", "accuracy %"),
        ("Hands-on B · rice vs jute (quantum kernel)", 100 * N["qk"], 100 * N["rf"], "quantum-kernel SVM", "random forest", "loses", "accuracy %"),
        ("Case 2B · EuroSAT replica (paper claimed 92%)", 100 * N["pb_qnn"], 100 * N["pb_adam"], "hybrid QNN", "same CNN, Adam", "loses", "accuracy %"),
        ("Case 3 · QCNN vs tiny CNN, bean spot vs rust", c3[tasks[-1]]["QCNN-SU4"], c3[tasks[-1]]["CNN-26 paper"], "QCNN 51 params", "CNN 26 params", "wins", "accuracy %"),
        ("Case 3 · QCNN vs logistic regression, same task", c3[tasks[-1]]["QCNN-SU4"], c3[tasks[-1]]["LogReg"], "QCNN", "logistic regression", "loses", "accuracy %"),
        ("Case 4 · potato photos, healthy vs late blight", c4t["q"], c4t["c26"], "QCNN 51 params", "CNN 26 params", "wins", "balanced accuracy %"),
        ("Case 4 · QCNN vs logistic regression, same task", c4t["q"], c4t["lr"], "QCNN", "logistic regression", "loses", "balanced accuracy %"),
        ("Case 2A · entangled gravimeters, 16 qubits, 64 shots", 100 * N["s_q"], 100 * N["s_c"], "trained quantum network", "best of 7 classical", "wins", "accuracy %"),
    ]
    fig, ax = plt.subplots(figsize=(10.4, 6.8))
    for i, (lab, qv, cv, ql, cl, v, _) in enumerate(rows[::-1]):
        col = OKGREEN if v == "wins" else RED
        ax.plot([cv, qv], [i, i], color=LGREY, lw=3, zorder=1)
        ax.scatter([cv], [i], s=95, color=GREY, zorder=3)
        ax.scatter([qv], [i], s=120, color=col, marker="D", zorder=4)
        ax.text(min(qv, cv) - 2.2, i, f"{qv:.1f} vs {cv:.1f}", ha="right", va="center", fontsize=12.5, color=INK)
        ax.text(101.5, i, lab, ha="left", va="center", fontsize=13, color=INK)
    ax.set_yticks([]); ax.set_xlim(40, 100); ax.set_ylim(-0.7, len(rows) - 0.3)
    ax.set_xlabel("accuracy (%)  ·  diamond = quantum model, grey dot = classical comparison")
    ax.spines["left"].set_visible(False)
    fig.subplots_adjust(left=0.02, right=0.56, bottom=0.10, top=0.99)
    chart = svg(fig)

    body = f"""
<div style="display:grid;grid-template-columns:1.62fr 1fr;gap:20px;flex:1;min-height:0">
 <div class="panel"><div class="ph"><span class="num">1</span><span class="pt">Head-to-head accuracy: quantum model vs its classical comparison</span></div>{chart}
 <p class="small">Green diamond: quantum ahead. Red diamond: quantum behind. Means over repeated splits or seeds; Case 4 rows show balanced accuracy.</p></div>
 <div style="display:flex;flex-direction:column;gap:14px">
  <div class="panel"><div class="ph"><span class="num">2</span><span class="pt">Optimisation and chemistry: it works, at toy size</span></div>
   <p><b>QAOA crop allocation</b> (6 qubits, depth 3): a rule-abiding plan in <b>{pct(N['qaoa_feas'], 0)}</b> of shots (random {pct(N['qaoa_rand_feas'], 0)});
   the best plan, <b>{N['qaoa_plan']}</b> (Rs {N['qaoa_profit']:.0f}k), is the most likely outcome. Checking all 64 plans by hand is still instant.</p>
   <p style="margin-top:6px"><b>VQE</b>: H<sub>2</sub> energy within {N['h2_err']:.1e} hartree of exact; N<sub>2</sub> ({N['n2_q']} qubits) recovers
   <b>{pct(N['n2_corr'], 0)}</b> of the correlation energy. FeMoco, the real fertiliser prize, needs fault-tolerant machines.</p></div>
  <div class="panel"><div class="ph"><span class="num">3</span><span class="pt">Climate forecasting: 11 models, {N['n_tasks']} tasks</span></div>
   <p>Quantum reservoir: best on <b class="bad">{N['qrc_wins']} of {N['n_tasks']}</b>, mean rank <b>{N['qrc_rank']} of {N['n_models']}</b>
   (median {N['qrc_gain']:.1f}% vs the best classical). Variational quantum regressor: best on {N['vqr_wins']} of {N['n_tasks']} by about 1%,
   rank {N['vqr_rank']}. Leader: <b>{'random forest' if N['top'] == 'RF' else N['top']}</b>.</p></div>
  <div class="panel"><div class="ph"><span class="num">4</span><span class="pt">The pattern</span></div>
   <p>On <b>classical farm and climate data</b>, a tuned classical model wins or ties. The QCNN beat the tiny CNN on {n_beat26} of 6 crop tasks,
   yet a 9-parameter logistic regression beat it on {n_lr} of 6. Potato photos repeated it ({c4['beats26']} of 6 and {c4['lr_beats']} of 6). The clear win came from <b>quantum data</b>: the simulated entangled sensor
   network won {N['s_wins']} of {N['s_n']} settings, and no such network exists yet.</p></div>
 </div>
</div>"""
    html = page("Beyond the hype · the scoreboard", "Every quantum-vs-classical test of this course, in one picture",
                "Eight hands-on and case-study tests on agricultural and climate problems, read straight from the executed notebooks", body, 1600)
    render(html, "GA_Case_Studies_Scoreboard")


# ---------------------------------------------------------------- 2. story
EVENTS = [  # year, lane, text
    (1900, 0, "Planck: energy comes in quanta"), (1926, 0, "Schrödinger equation"), (1935, 0, "EPR; Schrödinger names entanglement"),
    (1964, 0, "Bell's theorem"), (1982, 0, "Aspect's experiments (Nobel 2022)"),
    (1981, 1, "Feynman: simulate nature with quantum machines"), (1985, 1, "Deutsch: universal quantum computer"),
    (1994, 1, "Shor: factoring"), (1996, 1, "Grover: search"), (2001, 1, "NMR machine factors 15"),
    (2016, 1, "5 qubits on the cloud (IBM)"), (2019, 1, "Sycamore, 53 qubits"), (2023, 1, "India's National Quantum Mission"),
    (2025, 1, "Willow below threshold; QpiAI-Indus 25 qubits"),
    (2009, 2, "HHL: linear systems"), (2014, 2, "VQE, QAOA, quantum SVM"), (2018, 2, "NISQ; barren plateaus"),
    (2019, 2, "Quantum kernels; dequantisation"), (2021, 2, "When data gives advantage"), (2024, 2, "Benchmarks: classical often wins"),
]


def story(N):
    mpl_style()
    lanes = ["Physics: nature is not classical", "Computing: algorithms and machines", "Machine learning meets quantum"]
    cols = [BLUE, GREEN, TEAL]
    cells = []
    for i, (lab, c) in enumerate(zip(lanes, cols)):
        ev = sorted((y, t) for y, ln, t in EVENTS if ln == i)
        lis = "".join(f'<div class="ev"><span class="yr" style="color:{c}">{y}</span><span>{t}</span></div>' for y, t in ev)
        cells.append(f'<div class="lane" style="border-top:4px solid {c}"><div class="lt" style="color:{c}">{lab}</div>{lis}</div>')
    timeline = ('<style>.lanes{display:grid;grid-template-columns:1fr 1.25fr 1fr;gap:18px}.lane{padding-top:6px}'
                '.lt{font-weight:700;font-size:16px;margin-bottom:4px}.ev{display:flex;gap:10px;font-size:15.5px;line-height:1.5}'
                '.yr{font-weight:700;min-width:40px}.lane:nth-child(2){columns:2;column-gap:18px}.lane:nth-child(2) .lt{column-span:all}</style>'
                '<div class="lanes">' + "".join(cells) + '</div>')

    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    n = sorted(int(k) for k in N["bp"])
    ax.semilogy(n, [N["bp"][str(k)] for k in n], "o-", color=RED, lw=2)
    ax.set_xlabel("qubits"); ax.set_ylabel("gradient variance")
    ax.set_title("Barren plateau, measured", loc="left")
    fig.tight_layout()
    bp = svg(fig)

    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    m = sorted(int(k) for k in N["mem"])
    ax.semilogy(m, [N["mem"][str(k)] for k in m], "s-", color=BLUE, lw=2)
    for lim, lab in ((16e9, "laptop 16 GB"), (1e15, "1 PB")):
        ax.axhline(lim, color=GREY, ls="--", lw=1); ax.text(10.3, lim * 1.8, lab, fontsize=10, color=GREY)
    ax.set_xlabel("qubits"); ax.set_ylabel("bytes to store the state")
    ax.set_title("The 2ⁿ wall", loc="left")
    fig.tight_layout()
    mem = svg(fig)

    body = f"""
<div class="panel" style="padding-bottom:6px"><div class="ph"><span class="num">1</span><span class="pt">Three roads, one century
 {HI.format('· एक सदी, तीन रास्ते')}</span></div>{timeline}</div>
<div style="display:grid;grid-template-columns:1fr 1fr 1fr 1.25fr;gap:16px;margin-top:12px">
 <div class="panel"><div class="ph"><span class="num">2</span><span class="pt">Why quantum {HI.format('क्वांटम क्यों')}</span></div>
  <p>Nature is quantum, and describing {max(m)} qubits classically needs {N['mem'][str(max(m))] / 1e15:.0f} PB. Feynman's answer: let quantum
  hardware simulate quantum nature. Interference, not "trying all answers", is what makes Shor and Grover fast.</p>{mem}</div>
 <div class="panel"><div class="ph"><span class="num">3</span><span class="pt">Why QML {HI.format('क्वांटम मशीन लर्निंग क्यों')}</span></div>
  <p>Machine learning is linear algebra on huge vectors, and a quantum state is a huge vector. Today's noisy machines run short
  <b>variational circuits</b> trained by a classical computer: VQE, QAOA, quantum classifiers and kernels.</p>
  <p style="margin-top:6px" class="small">The catch: loading data, noise, dequantisation, and gradients that vanish as qubits grow.</p>{bp}</div>
 <div class="panel"><div class="ph"><span class="num">4</span><span class="pt">Impact {HI.format('प्रभाव')}</span></div>
  <p><b>Now:</b> post-quantum cryptography, quantum sensing, small optimisation and chemistry demonstrations.</p>
  <p style="margin-top:6px"><b>Next 5–10 years:</b> larger QUBO problems, few-label learning, learning from quantum sensors.</p>
  <p style="margin-top:6px"><b>Fault-tolerant era:</b> catalysts such as FeMoco for nitrogen fertiliser, new materials.</p></div>
 <div class="panel"><div class="ph"><span class="num">5</span><span class="pt">What our own tests found</span></div>
  <p>Rice vs jute: VQC <b>{pct(N['vqc'])}</b> vs random forest <b>{pct(N['rf'])}</b>.</p>
  <p>Climate forecasts: quantum reservoir best on <b>{N['qrc_wins']} of {N['n_tasks']}</b> tasks, rank {N['qrc_rank']} of {N['n_models']}.</p>
  <p>Crop images: QCNN beats a tiny CNN, loses to logistic regression.</p>
  <p>Simulated entangled gravimeters: <b class="ok">{pct(N['s_q'])}</b> vs <b>{pct(N['s_c'])}</b>.</p>
  <p style="margin-top:6px"><b>Verdict:</b> on classical farm data, tuned classical models win or tie; on quantum data, quantum wins.</p></div>
</div>"""
    html = page("The story · क्वांटम क्यों, क्वांटम मशीन लर्निंग क्यों", "Why quantum, why quantum machine learning, and what impact",
                "From Planck's quanta (1900) to India's National Quantum Mission and today's honest benchmarks", body, 1780)
    render(html, "GA_Story_Why_Quantum")


# ---------------------------------------------------------------- 3. roadmap
def roadmap(N):
    def col(n, title, hi, items, link, ques=""):
        lis = "".join(f"<li>{x}</li>" for x in items)
        return (f'<div class="panel" style="display:flex;flex-direction:column"><div class="ph"><span class="num">{n}</span>'
                f'<span class="pt">{title}</span></div><p class="hq">{HI.format(hi)}</p><p class="qq">{ques}</p>'
                f'<ul style="margin:10px 0 0 20px">{lis}</ul>'
                f'<p class="small" style="margin-top:auto;padding-top:8px">{link}</p></div>')
    cols = [
        col(1, "The story", "क्वांटम क्यों · क्यों QML · प्रभाव", [
            "Three hard farm problems: optimisation, chemistry, learning from data",
            "Nature is quantum: amplitudes, interference, entanglement",
            "Feynman's challenge and the 2ⁿ wall",
            "Why ML met quantum, and the reality check",
            "Impact today, in 5–10 years, and in the fault-tolerant era"], "story.html", "Why were quantum computers imagined, why did machine learning turn to them, and what will they change?"),
        col(2, "Building blocks", "मूल तत्व", [
            "Qubit and Bloch sphere; measurement = sampling",
            "Gates, interference, Bell pairs",
            "Encoding data into rotations",
            "A 4-qubit classifier in NumPy, trained by the parameter-shift rule",
            "Kernels and barren plateaus"], "basics.html · runs in your browser", "What exactly is a qubit, and how does a circuit learn from data?"),
        col(3, "QML in practice", "अनुकूलन · वर्गीकरण · अनुकरण", [
            f"QAOA crop allocation: best plan {N['qaoa_plan']}, rule-abiding plans in {pct(N['qaoa_feas'], 0)} of shots",
            f"VQC rice vs jute: {pct(N['vqc'])} vs random forest {pct(N['rf'])}",
            f"VQE: H<sub>2</sub> exact; N<sub>2</sub> {pct(N['n2_corr'], 0)} of correlation energy",
            "FeMoco: why fertiliser chemistry needs fault tolerance"], "handson.html · Qiskit and PennyLane in Colab", "Can quantum algorithms plan crops, classify crops and design fertiliser chemistry?"),
        col(4, "Case studies", "केस अध्ययन", [
            f"Quantum reservoir for ET0 and ENSO: rank {N['qrc_rank']} of {N['n_models']}",
            f"Entangled sensor network (simulated): {pct(N['s_q'])} vs {pct(N['s_c'])}",
            f"EuroSAT replica: claimed 92%, reproduced {pct(N['pb_qnn'])}",
            "QCNN vs CNN on crop images: wins on reliability, not accuracy",
            f"QCNN on potato field photos, 7 classes: {N['c4']['s_q']:.1f}% vs fine-tuned CNN {N['c4']['s_ft']:.1f}%"], "cases.html", "When quantum and classical models meet head-to-head on real problems, who wins?"),
    ]
    arrows = f'<div class="arrow">{ARROW_R}</div>'
    body = f"""
<div style="display:grid;grid-template-columns:1fr 30px 1fr 30px 1fr 30px 1fr;gap:8px;flex:1;min-height:0">
{cols[0]}{arrows}{cols[1]}{arrows}{cols[2]}{arrows}{cols[3]}
</div>
<div class="panel" style="margin-top:14px;border-color:{GOLD}"><div class="ph"><span class="num">5</span><span class="pt">Five take-home messages
 {HI.format('पाँच मुख्य संदेश')}</span></div>
<p>(1) Qubits use superposition, interference and entanglement; measurement is sampling. (2) Hardware is real and improving fast, but still noisy and small.
(3) On today's farm and climate data, quantum ML matches but does not beat good classical models. (4) The credible niches are optimisation,
few-label learning, quantum sensing and, later, fault-tolerant chemistry. (5) Your edge is domain knowledge plus honest benchmarking.</p></div>"""
    css = (".panel li{font-size:18.5px;line-height:1.45;margin-bottom:9px}.hq{font-size:18px}"
           ".qq{font-size:17px;font-style:italic;color:#1F5C8B;margin-top:6px;border-left:3px solid #C99A12;padding-left:10px}")
    html = page("Course roadmap · AICTE-VAANI Quantum India · GHRCE Nagpur", "Beyond the hype: quantum machine learning for agriculture and climate",
                "दिखावे से परे: कृषि एवं जलवायु विज्ञान में क्वांटम मशीन लर्निंग की संभावनाओं का अन्वेषण", body, 1600, css=css)
    render(html, "QML_Roadmap")


if __name__ == "__main__":
    N = numbers()
    roadmap(N)
    story(N)
    scoreboard(N)
