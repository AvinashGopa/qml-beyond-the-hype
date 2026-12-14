"""Session 2 page docs/handson.html: "Quantum machine learning in practice: optimise, classify, simulate".

    python scripts/s2_assets.py                          figures, GIFs and guide decks -> docs/assets/fig/s2_*
    "$Q/.venv/bin/python" scripts/s2_export.py           numbers for the explorers -> docs/assets/s2_data.js (needs qiskit)
    python scripts/s2_notebooks.py                       Colab copies -> notebooks/H{A,B,C}_*_{STUDENT,INSTRUCTOR}.ipynb
    python scripts/s2_quiz.py                            -> results/s2_quiz.json
    python common/sitebuild.py s2                        -> docs/handson.html (calls build())

The page presents the speaker's three finished hands-ons (Qiskit / PennyLane, so they run in Colab, not in the browser).
Every number is read from the speaker's results JSONs ($Q/H*/results/*.json) or from docs/assets/s2_data.js.
"""
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT.parent
sys.path.insert(0, str(ROOT / "common"))
import shared as S  # noqa: E402
from sitebuild import COLAB, DOCS, flow_block, md, page_shell, render_code, render_md  # noqa: E402

e = html.escape
META = {"key": "s2", "page": "handson.html", "label": "Session 2",
        "title": "Quantum machine learning in practice: optimise, classify, simulate",
        "title_hi": "व्यवहार में क्वांटम मशीन लर्निंग: अनुकूलन, वर्गीकरण, अनुकरण",
        "short": "QML in practice: three hands-ons"}

HO = {
    "ha": dict(key="A", name="HA_QAOA_Crop_Allocation", folder="HA_QAOA_Crop_Allocation", title="Crop allocation with QAOA",
               title_hi="क्वांटम अनुकूलन (QAOA) से फसल-आवंटन", tool="Qiskit · 6 qubits", guide="s2_HA_QAOA_Crop_Allocation_Guide.pdf", slides=20),
    "hb": dict(key="B", name="HB_VQC_Crop_Classifier", folder="HB_VQC_Crop_Classifier", title="Rice or jute with a variational quantum classifier",
               title_hi="फसल डेटा पर परिवर्तनशील क्वांटम वर्गीकारक", tool="PennyLane · 4 qubits", guide="s2_HB_VQC_Crop_Classifier_Guide.pdf", slides=18),
    "hc": dict(key="C", name="HC_VQE_Fertiliser_Chemistry", folder="HC_VQE_Fertiliser_Chemistry", title="Fertiliser chemistry with VQE",
               title_hi="नाइट्रोजन उर्वरक का क्वांटम रसायन", tool="PennyLane qchem · 4 and 12 qubits", guide="s2_HC_VQE_Fertiliser_Chemistry_Guide.pdf", slides=15),
}


def load():
    A = json.loads((Q / "HA_QAOA_Crop_Allocation/results/handsonA_results.json").read_text())
    B = json.loads((Q / "HB_VQC_Crop_Classifier/results/handsonB_results.json").read_text())
    C = json.loads((Q / "HC_VQE_Fertiliser_Chemistry/results/handsonC_results.json").read_text())
    js = (DOCS / "assets" / "s2_data.js").read_text(encoding="utf-8")
    D = json.loads(js.split("=", 1)[1].strip().rstrip(";"))
    return A, B, C, D


A, B, C, D = load()
DEP = {d["p"]: d for d in A["qaoa_by_depth"]}
SM = B["summary"]
H2, N2 = C["h2_eq"], C["n2"]


def hi(t):
    return f'<span class="hi" lang="hi">{t}</span>'


def T(en, h):
    """English term with its Hindi term."""
    return f'{en} ({hi(h)})'


def f(x, n=3):
    return f"{x:.{n}f}"


def sci(x):
    m, ex = f"{x:.1e}".split("e")
    return f"{m} × 10<sup>{int(ex)}</sup>"


def fig(src, caption, cls="s2fig", width=None):
    w = f' style="max-width:{width}px"' if width else ""
    return (f'<figure class="{cls}"><a href="assets/fig/{src}" target="_blank" rel="noopener"><img src="assets/fig/{src}" alt="{e(re.sub("<[^>]+>", "", caption))}" loading="lazy"{w}></a>'
            f'<figcaption>{caption}</figcaption></figure>')


def F(name, caption):
    return flow_block(name, caption)


CSS = """<style>
.hi{font-family:"Kohinoor Devanagari","Noto Sans Devanagari","Nirmala UI","Mangal",sans-serif;color:#5a3d8a}
header.hero .hi{color:#d9c8f2}
.hero-hi{font-size:19px;margin:.1em 0 .3em;color:#d9c8f2}
.s2 figure.s2fig{margin:16px 0 18px}
.s2 figure.s2fig img{max-width:100%;border:1px solid var(--line);border-radius:4px;background:#fff}
.s2 figure.s2fig figcaption{font-size:13.5px;color:var(--grey);text-align:left;margin-top:6px;line-height:1.45}
.s2 figure.s2fig.narrow img{max-width:520px}
.s2 .formula{font-family:inherit;text-align:left;font-size:15px;padding:10px 16px;overflow-x:auto}
.s2 .formula .katex-display{margin:.4em 0}
.s2 .formula small{display:block;color:var(--grey);font-size:13px;margin-top:2px}
.s2 h3.lens{color:var(--navy);font-size:15px;text-transform:uppercase;letter-spacing:.06em;margin:1.4em 0 .3em;border-bottom:1px solid var(--line);padding-bottom:3px}
.s2 table.plain td,.s2 table.plain th{vertical-align:top}
.s2 table.num td.n,.s2 table.num th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.s2 tr.hl td{background:#FFF4E8;font-weight:600}
.s2 .tablewrap{overflow-x:auto}
.s2 .ho-head{border-bottom:3px solid var(--navy);margin-top:56px;padding-bottom:6px}
.s2 .ho-head .tag{background:var(--teal);color:#fff;font-weight:700;font-size:12px;letter-spacing:.06em;padding:3px 9px;border-radius:3px}
.s2 .ho-head h1{margin:.3em 0 .1em;font-size:28px;color:var(--navy)}
.s2 .ho-head .sub{color:var(--grey);font-size:15px}
.s2 .nbwrap{border:1px solid var(--line);border-radius:8px;padding:4px 18px 10px;margin:14px 0;background:#fcfdfb}
.s2 .nbwrap h2{font-size:19px}
.s2 .steps-nav{font-size:13.5px;line-height:1.9;margin:6px 0 10px}
.s2 .steps-nav a{margin-right:10px;white-space:nowrap}
.s2 .ex-row{display:flex;gap:16px;align-items:center;flex-wrap:wrap;font-size:14.5px;margin:10px 0}
.s2 .ex-row input[type=range]{width:260px}
.s2 .ex-row select{font:inherit;font-size:14px;padding:3px 6px}
.s2 .plot.wide{height:470px}
.s2 .src-note{font-size:13px;color:var(--grey)}
.s2 ul.compact li{margin:.2em 0}
.s2 .nb-actions .btn{font-size:13.5px}
.s2 details.nbfold>summary{cursor:pointer;font-weight:700;color:var(--navy);font-size:16px;padding:8px 0}
@media (max-width:980px){.s2 .ex-row input[type=range]{width:100%}.s2 .plot.wide{height:420px}}
</style>"""


# ------------------------------------------------------------------------------------------------ hero, glance, plan
def hero():
    return f'''<header class="hero" id="top"><div class="wrap">
 <div class="hero-top"><a href="{S.SITE}" target="_blank" rel="noopener"><img src="assets/avyagraha_logo_white.png" alt="Avyagraha" class="hero-logo"></a>
 <div><div class="kicker">{S.PROGRAMME}</div>
 <h1>{META["label"]} · {e(META["title"])}</h1>
 <div class="hero-hi">{hi(META["title_hi"])}</div></div></div>
 <p class="lead">Three finished hands-ons, one workflow. A Vidarbha farmer's crop plan becomes an energy that a <b>QAOA</b> circuit lowers (Qiskit, 6 qubits);
 a rice-or-jute decision from four field conditions becomes a <b>variational quantum classifier</b> (PennyLane, 4 qubits); and the chemistry behind
 nitrogen fertiliser becomes a <b>VQE</b> energy, from H₂ to the N≡N triple bond to the scale of nitrogenase. Every result is from a classical
 simulator and is set beside a classical baseline.</p>
 <p class="lead" style="font-size:14.5px">Part of the talk <i>{e(S.TOPIC)}</i> · {hi(S.TOPIC_HI)}</p>
 <div class="person">{S.AUTHOR}<small>{S.ROLE}, {S.FIRM} · <a href="{S.SITE}" target="_blank" rel="noopener">www.aviqlabs.com</a></small></div>
 <div class="cta"><a class="btn" href="#plan">Session plan</a><a class="btn" href="#theory">Theory</a><a class="btn" href="#ha">Hands-on A · QAOA</a>
 <a class="btn" href="#hb">Hands-on B · VQC</a><a class="btn" href="#hc">Hands-on C · VQE</a><a class="btn ghost" href="#explorer">Explorers</a>
 <a class="btn ghost" href="#downloads">Notebooks &amp; decks</a><a class="btn ghost" href="quiz.html">Quiz</a></div>
</div></header>'''


def glance():
    tiles = [
        (f'{f(DEP[1]["P_feasible"], 2)} → {f(DEP[2]["P_feasible"], 2)} → {f(DEP[3]["P_feasible"], 2)}',
         f'Hands-on A: chance that a QAOA sample is a legal crop plan at depth p = 1, 2, 3 (random guess {6 / 64:.2f}). The best plan, '
         f'{A["optimum"]["plan"]} (Rs {A["optimum"]["profit"]:.0f}k), was found every time; brute force finds it instantly.'),
        (f'{f(SM["VQC (4 qubits, 2 layers)"]["mean"])} vs {f(SM["Random forest"]["mean"])}',
         f'Hands-on B: test accuracy of the 4-qubit VQC vs a random forest, mean of 5 random splits. Without entanglement the VQC scores '
         f'{f(SM["VQC without entanglement"]["mean"])}: classical models win on this tabular data.'),
        (f'{100 * N2["corr_recovered"]:.1f} %',
         f'Hands-on C: share of the N₂ correlation energy recovered by VQE on {N2["qubits"]} qubits (H₂: exact to {H2["vqe_error"]:.0e} Ha). '
         'Modelling nitrogenase (FeMoco) needs about 111 logical qubits (Reiher et al. 2017).'),
    ]
    return ('<div class="glance">' + "".join(f'<div class="stat-tile"><div class="num">{a}</div><div class="lbl">{b}</div></div>' for a, b in tiles)
            + '</div><p class="src-note">All three hands-ons run on a classical simulator (laptop or free Colab CPU). No quantum hardware was used; the '
              'profit and water numbers of Hands-on A are illustrative.</p>')


def plan():
    return f'''<section class="part" id="plan"><div class="part-head"><span class="tag">Plan</span><h1>Session plan and learning outcomes</h1></div>
<p>The live session walks through the three hands-ons with the saved outputs and the explorers on this page; participants run the notebooks in
Google Colab. Each hands-on is also a complete lab of about 2 hours on its own: its guide deck has a step-by-step timetable
(A: {HO["ha"]["slides"]} slides, B: {HO["hb"]["slides"]}, C: {HO["hc"]["slides"]}).</p>
<table class="plain plan wide"><thead><tr><th>Minutes</th><th>Activity</th></tr></thead><tbody>
<tr><td>0–10</td><td>A1: one workflow for three problems (play the flowchart): farm problem → mathematical form → circuit → measurement → classical loop</td></tr>
<tr><td>10–35</td><td><b>Hands-on A · QAOA.</b> Farm rules → QUBO → Hamiltonian (A2); open the notebook in Colab, run Steps 0–3 together; show Steps 4–9 from the
saved outputs; explorer C1: move the depth p and watch the legal plans gain probability</td></tr>
<tr><td>35–60</td><td><b>Hands-on B · VQC.</b> Encoding, variational circuit, parameter shift (A3); run Steps 0–7 (training takes about 25 s); explorer C2: the 5-split
comparison and the shot-noise curve</td></tr>
<tr><td>60–80</td><td><b>Hands-on C · VQE.</b> Molecule → Pauli strings → variational principle (A4); run Steps 1–4 for H₂; explorer C3: stretch the H–H bond;
N₂ on 12 qubits; why FeMoco needs fault tolerance</td></tr>
<tr><td>80–90</td><td>A5: what the three hands-ons did and did not show; questions; quiz</td></tr>
</tbody></table>
<div class="box key"><div class="box-title">Learning outcomes</div><ol class="outcomes">
<li>Write a small farm decision as a QUBO with penalties, convert it to an Ising Hamiltonian with x = (1 − z)/2, and explain why the penalty size matters.</li>
<li>Describe a QAOA layer (cost + mixer), the hybrid optimisation loop and the "keep the best sampled plan" rule.</li>
<li>Build a variational quantum classifier (angle encoding + StronglyEntanglingLayers), train it, and explain the parameter-shift rule and shot noise.</li>
<li>Explain a quantum kernel k(x, x′) = |⟨φ(x′)|φ(x)⟩|² and use it with an ordinary SVM.</li>
<li>Map a molecule to qubits, run VQE, and separate the Hartree–Fock energy from the correlation energy.</li>
<li>Judge a QML result honestly: classical baseline, several splits, simulator vs hardware, and what fault tolerance would add.</li></ol></div>
<div class="box teach"><div class="box-title">How to run this session</div>
Participants click <b>Open in Colab (participant copy)</b> under each hands-on (a Google account is enough; nothing to install, no file to upload) and run
the first code cell: it installs Qiskit (A) or PennyLane (B, C) if Colab lacks it, which takes about 30–60 s. Then they run the cells from top to bottom
with Shift + Enter and fill the cells marked with a pencil (<code>___</code> blanks; the answer is in each cell's last comment). Anyone stuck opens the
copy <b>with solutions</b>. Run times on the free CPU, from the speaker's notes: A about 1 minute, B about 3 minutes, C about 1–2 minutes.
Everything is a classical simulation; the last cell of A shows how to send the circuit to real IBM hardware with a free account (optional; never paste
an API key into a shared notebook). Without internet in the lab, a local Jupyter with <code>pip install qiskit pylatexenc pennylane scikit-learn</code>
runs the same notebooks; Hands-on B then needs <code>Crop_recommendation.csv</code> next to the notebook.</div>
</section>'''


# ------------------------------------------------------------------------------------------------ Part A theory
def theory():
    Hc_min = A["optimum"]["energy"] / 100 - A["ising_offset"]
    q = D["qaoa"]
    prof = q["profit"]
    return f'''<section class="part s2" id="theory"><div class="part-head"><span class="tag">Part A</span><h1>Theory common to the three hands-ons</h1></div>
<p class="part-sub">Story first, then the maths. Each section ends with an interactive flowchart: click a box to read about it, or press Next ▶ / Play.</p>

<section id="t-loop">
<h2>A1 · From a farm problem to a circuit and back</h2>
<p>It is June near Nagpur. A farmer has an irrigated plot and a rainfed plot, three kharif crops to choose from (soybean, cotton and tur) and only ten units
of canal water for the season. An extension officer in the same district must decide, from four numbers about a field, whether it suits rice or jute.
And far away, a fertiliser plant heats nitrogen and hydrogen to 400–500 °C at 150–300 atmospheres to make ammonia, because the N≡N triple bond is so
hard to break, while soil bacteria do the same job at room temperature with an enzyme.</p>
<p>The three hands-ons treat these three questions with one recipe. Only stages 3 and 4 involve a quantum device (here, a simulator of one); everything else is classical, and every answer is checked against a classical baseline.</p>
<div class="tablewrap"><table class="plain wide"><thead><tr><th>Stage</th><th>Hands-on A · {T("optimisation", "अनुकूलन")}</th><th>Hands-on B · {T("classifier", "वर्गीकारक")}</th><th>Hands-on C · {T("quantum chemistry", "क्वांटम रसायन")}</th></tr></thead><tbody>
<tr><td><b>1 · Farm problem</b></td><td>Which crop on which plot, within the water budget?</td><td>Is this field rice ({hi("धान")}) or jute ({hi("पटसन")})?</td><td>How strongly do electrons hold N≡N and H–H together?</td></tr>
<tr><td><b>2 · Mathematical form</b></td><td>QUBO energy E(x) with {T("penalties", "दंड")}</td><td>Loss on labelled data</td><td>Lowest {T("eigenvalue", "आइगेन-मान")} of the molecular Hamiltonian</td></tr>
<tr><td><b>3 · Circuit</b></td><td>6 {T("qubits", "क्यूबिट")}; cost + mixer layers</td><td>{T("Feature encoding", "विशेषता कूटन")} + {T("variational circuit", "परिवर्तनशील परिपथ")}</td><td>Hartree–Fock state + excitation gates</td></tr>
<tr><td><b>4 · Measurement</b></td><td>4096 shots, each one plan ({hi("मापन")})</td><td>⟨Z⟩ = a score between −1 and +1</td><td>Energy E(θ) = ⟨ψ(θ)|Ĥ|ψ(θ)⟩</td></tr>
<tr><td><b>5 · Classical loop</b></td><td>COBYLA tunes γ, β; keep the best sampled plan</td><td>Adam on the 25 parameters</td><td>Gradient descent on θ</td></tr>
<tr><td><b>Baseline</b> ({hi("आधार-रेखा")})</td><td>Brute force over 64 plans</td><td>Logistic regression, RBF-SVM, random forest</td><td>Exact diagonalisation</td></tr>
</tbody></table></div>
<h3 class="lens">In plain words</h3>
<p>A quantum computer in these hands-ons is a tunable machine that produces random answers. Its knobs are rotation angles. A classical computer reads
the answers, scores them and turns the knobs. This is the {T("hybrid quantum–classical loop", "संकर क्वांटम-शास्त्रीय")} behind QAOA, VQC and VQE alike.</p>
<h3 class="lens">The maths</h3>
<div class="formula">\\[\\boldsymbol\\theta^{{\\ast}} = \\arg\\min_{{\\boldsymbol\\theta}}\\; C(\\boldsymbol\\theta),\\qquad C(\\boldsymbol\\theta)=\\langle\\psi(\\boldsymbol\\theta)|\\,\\hat O\\,|\\psi(\\boldsymbol\\theta)\\rangle \\approx \\frac{{1}}{{N_{{\\text{{shots}}}}}}\\sum_{{s=1}}^{{N_{{\\text{{shots}}}}}} o_s\\]
<small>|ψ(θ)⟩ = U(θ)|0…0⟩ is the state made by the circuit; Ô is the operator to minimise (the Hamiltonian H<sub>C</sub> in A, a Z read-out in B, the molecular
Hamiltonian Ĥ in C). On hardware the expectation is estimated from N<sub>shots</sub> measured values o<sub>s</sub>, with standard error ∝ 1/√N<sub>shots</sub>.</small></div>
<h3 class="lens">See it</h3>
{F("s2_hybrid", "The hybrid quantum–classical loop shared by QAOA, VQC and VQE")}
<div class="box warn"><div class="box-title">Common misconception</div>"The quantum computer solves the problem." In all three hands-ons the circuit only
<i>evaluates</i> a cost for given angles; a classical optimiser does the searching, and a classical baseline decides whether the answer is any good.
Here the whole quantum part is itself simulated on a laptop.</div>
</section>

<section id="t-qaoa">
<h2>A2 · QAOA: rules become energy, energy becomes a circuit</h2>
<h3 class="lens">In plain words</h3>
<p>Write every way of breaking a rule as a cost, add the lost profit, and you have a single number to make small: an energy. A plan with low energy is a good,
legal plan. QAOA prepares all 64 plans at once, a {T("superposition", "अध्यारोपण")}, gives each a phase that depends on its energy, and then lets the plans
{T("interfere", "व्यतिकरण")} so that low-energy plans become more likely when measured.</p>
<h3 class="lens">The maths</h3>
<p>Variables x<sub>i</sub> ∈ {{0, 1}} with i = 3p + c mean "crop c on plot p" (S1 C1 T1 S2 C2 T2). Profits (Rs thousand per plot, illustrative):
Plot-1 soybean {prof[0][0]:.0f}, cotton {prof[0][1]:.0f}, tur {prof[0][2]:.0f}; Plot-2 {prof[1][0]:.0f}, {prof[1][1]:.0f}, {prof[1][2]:.0f}; water per plot
{q["water"][0]:.0f}, {q["water"][1]:.0f}, {q["water"][2]:.0f} units, budget {q["budget"]:.0f}.</p>
<div class="formula">\\[E(x) = -\\sum_i \\text{{profit}}_i\\,x_i \\;+\\; A\\sum_{{p}}\\Big(\\sum_c x_{{pc}}-1\\Big)^2 \\;+\\; B\\!\\!\\sum_{{\\text{{thirsty pairs}}}}\\!\\! x_{{1c}}\\,x_{{2c'}} \\;=\\; x^{{\\mathsf T}} Q\\, x + \\text{{const}}\\]
<small>Because x² = x for 0/1 variables, A(Σx − 1)² = A(−Σ<sub>c</sub> x<sub>c</sub> + 2Σ<sub>c&lt;c′</sub> x<sub>c</sub>x<sub>c′</sub> + 1). A "thirsty pair" is a crop pair
needing more than {q["budget"]:.0f} water units. With A = B = 100 the lowest energy is {A["optimum"]["energy"]:.0f}: {A["optimum"]["plan"]}, x = {A["optimum"]["x"]}.</small></div>
<div class="formula">\\[x_i = \\frac{{1-z_i}}{{2}},\\; z_i=\\pm1 \\quad\\Longrightarrow\\quad H_C=\\sum_i h_i Z_i + \\sum_{{i&lt;j}} J_{{ij}} Z_i Z_j \\; (+\\,\\text{{offset}})\\]
<small>Measuring |0⟩ gives z = +1 (x = 0) and |1⟩ gives z = −1 (x = 1). Divided by 100: h = (−0.54, −0.70, −0.31, −0.58, −0.75, −0.32);
J = 0.5 for the 6 same-plot pairs (one crop per plot) and 0.25 for the 3 water-rule pairs; offset {A["ising_offset"]}. Fifteen Pauli terms, checked on all
64 plans (largest difference {A["ising_vs_qubo_max_abs_diff"]:.1e}). The best plan has H<sub>C</sub> = −0.96 − {A["ising_offset"]} = {Hc_min:.2f}.</small></div>
<div class="formula">\\[|\\boldsymbol\\gamma,\\boldsymbol\\beta\\rangle = \\prod_{{\\ell=1}}^{{p}} e^{{-i\\beta_\\ell \\sum_j X_j}}\\, e^{{-i\\gamma_\\ell H_C}}\\;|+\\rangle^{{\\otimes 6}},
\\qquad \\min_{{\\boldsymbol\\gamma,\\boldsymbol\\beta}}\\; \\langle\\boldsymbol\\gamma,\\boldsymbol\\beta|H_C|\\boldsymbol\\gamma,\\boldsymbol\\beta\\rangle\\]
<small>Cost layer e<sup>−iγH<sub>C</sub></sup> = RZ(2γh<sub>i</sub>) on each qubit and RZZ(2γJ<sub>ij</sub>) on each coupled pair; mixer e<sup>−iβΣX</sup> = RX(2β) on each qubit.
One layer at p = 1 has circuit depth {A["circuit_p1"]["depth"]} with {A["circuit_p1"]["ops"]["rzz"]} RZZ, 6 H, 6 RZ and 6 RX gates (Farhi, Goldstone &amp; Gutmann 2014).</small></div>
<h3 class="lens">See it</h3>
{F("s2_qaoa", "QAOA step by step on the crop-allocation problem")}
<div class="box warn"><div class="box-title">Common misconception</div>"QAOA tries all 64 plans at once and reads off the best one." A measurement returns
one plan per shot, at random. QAOA only reshapes the probabilities: even at p = 3 the best plan comes out in {100 * DEP[3]["P_opt"]:.0f} % of shots.
That is why the practical rule is to check every sampled plan classically and keep the best.</div>
</section>

<section id="t-vqc">
<h2>A3 · VQC and quantum kernels: data become rotation angles</h2>
<h3 class="lens">In plain words</h3>
<p>A variational quantum classifier is a very small neural network made of qubit rotations. Each field measurement turns a qubit by an angle; trainable
rotations and CNOT gates mix the qubits; the average measured value is the score, rice if positive, jute if negative. A quantum kernel skips training
the circuit: it only measures how similar two fields look after encoding, and hands those similarities to an ordinary SVM.</p>
<h3 class="lens">The maths</h3>
<div class="formula">\\[R_Y(x)|0\\rangle=\\cos\\tfrac{{x}}{{2}}|0\\rangle+\\sin\\tfrac{{x}}{{2}}|1\\rangle\\;\\Rightarrow\\;\\langle Z\\rangle=\\cos x,\\quad P(1)=\\sin^2\\tfrac{{x}}{{2}},\\qquad x_k\\in[0,\\pi]\\]
<small>{T("Angle encoding", "विशेषता कूटन")}: temperature, humidity, pH and rainfall, each min–max scaled to [0, π] on the training rows, go to qubits 0–3.</small></div>
<div class="formula">\\[f(\\mathbf x;\\boldsymbol\\theta,b)=\\frac14\\sum_{{k=0}}^{{3}}\\langle 0|U^\\dagger_{{\\text{{enc}}}}(\\mathbf x)\\,W^\\dagger(\\boldsymbol\\theta)\\,Z_k\\,W(\\boldsymbol\\theta)\\,U_{{\\text{{enc}}}}(\\mathbf x)|0\\rangle + b,
\\qquad \\hat y=\\operatorname{{sign}} f,\\qquad L=\\frac1n\\sum_i\\big(f(\\mathbf x_i)-y_i\\big)^2\\]
<small>W(θ) = StronglyEntanglingLayers: per layer, three rotation angles on each qubit followed by a ring of CNOTs. 2 layers × 4 qubits × 3 angles = 24
weights, plus a bias b: {B["vqc_n_params"]} parameters. Labels y = +1 (rice), −1 (jute).</small></div>
<div class="formula">\\[\\frac{{\\partial f}}{{\\partial\\theta_j}}=\\frac{{1}}{{2}}\\Big[f\\big(\\theta_j+\\tfrac{{\\pi}}{{2}}\\big)-f\\big(\\theta_j-\\tfrac{{\\pi}}{{2}}\\big)\\Big]\\]
<small>Parameter-shift rule for rotation gates e<sup>−iθP/2</sup> (Mitarai et al. 2018; Schuld et al. 2019): the exact gradient from two more runs of the same circuit,
so a quantum chip can be trained without back-propagation. The notebook's simulator uses automatic differentiation, which gives the same gradient.</small></div>
<div class="formula">\\[k(\\mathbf x,\\mathbf x')=\\big|\\langle\\phi(\\mathbf x')|\\phi(\\mathbf x)\\rangle\\big|^2=\\big|\\langle 0|U^\\dagger(\\mathbf x')\\,U(\\mathbf x)|0\\rangle\\big|^2=P(\\texttt{{0000}})\\]
<small>{T("Quantum kernel", "कर्नेल")} (Havlíček et al. 2019; Schuld &amp; Killoran 2019): encode x with IQPEmbedding, un-encode x′, and read the probability of returning to
0000. The 80 × 80 training kernel and 120 × 80 test kernel go to an SVM with a precomputed kernel.</small></div>
<h3 class="lens">See it</h3>
{F("s2_vqc", "Training and testing a variational quantum classifier on crop data")}
<div class="box warn"><div class="box-title">Common misconception</div>"Entanglement makes a quantum classifier more powerful." On this data the VQC
without its CNOT rings scores {f(SM["VQC without entanglement"]["mean"])} ± {f(SM["VQC without entanglement"]["sd"])} against {f(SM["VQC (4 qubits, 2 layers)"]["mean"])} ±
{f(SM["VQC (4 qubits, 2 layers)"]["sd"])} with them, over 5 splits: no clear difference. Bowles, Ahmed &amp; Schuld (2024) report the same pattern across many benchmarks.</div>
</section>

<section id="t-vqe">
<h2>A4 · VQE: chemistry becomes Pauli strings</h2>
<h3 class="lens">In plain words</h3>
<p>The energy of a molecule decides how hard its bonds are to break, and a catalyst works by making that easier. Computing the energy exactly means
keeping track of how every electron dodges every other; the cheap shortcut, Hartree–Fock, lets each electron feel only the average of the others:
a {T("mean field", "माध्य-क्षेत्र")} method. VQE prepares a trial arrangement of electrons on qubits, measures its energy and adjusts it, knowing that no trial can
ever fall below the true energy.</p>
<h3 class="lens">The maths</h3>
<div class="formula">\\[\\hat H=\\sum_{{pq}} h_{{pq}}\\,a_p^\\dagger a_q+\\tfrac12\\sum_{{pqrs}} h_{{pqrs}}\\,a_p^\\dagger a_q^\\dagger a_r a_s + E_{{\\text{{nuc}}}}
\\;\\xrightarrow{{\\text{{Jordan–Wigner}}}}\\;\\hat H=\\sum_k c_k\\,P_k,\\quad P_k\\in\\{{I,X,Y,Z\\}}^{{\\otimes n}}\\]
<small>One qubit per spin orbital (1 = occupied). H₂ at {H2["R"]} Å in the STO-3G basis: {H2["qubits"]} qubits and {H2["pauli_terms"]} Pauli terms; N₂ with an
{T("active space", "सक्रिय समष्टि")} of 6 electrons in 6 orbitals: {N2["qubits"]} qubits and {N2["terms"]} terms.</small></div>
<div class="formula">\\[E(\\boldsymbol\\theta)=\\langle\\psi(\\boldsymbol\\theta)|\\hat H|\\psi(\\boldsymbol\\theta)\\rangle\\;\\ge\\;E_0,
\\qquad |\\psi(\\theta)\\rangle=\\cos\\tfrac{{\\theta}}{{2}}|1100\\rangle-\\sin\\tfrac{{\\theta}}{{2}}|0011\\rangle\\;\\;(\\text{{H}}_2)\\]
<small>The {T("variational principle", "परिवर्तनशील सिद्धांत")} (Peruzzo et al. 2014 for VQE): every trial energy is an upper bound on the ground-state energy E₀. For H₂ one
double-excitation gate starting from the Hartree–Fock state |1100⟩ is enough: θ = {f(H2["theta"], 3)} after {H2["steps"]} steps.</small></div>
<div class="formula">\\[E_{{\\text{{corr}}}} = E_{{\\text{{exact}}}}-E_{{\\text{{HF}}}}\\;&lt;\\;0,\\qquad \\text{{memory for an exact state}} = 16\\times 2^{{n}}\\ \\text{{bytes}}\\]
<small>{T("Correlation energy", "सहसंबंध ऊर्जा")}: what mean field misses. For H₂ at {H2["R"]} Å it is {1000 * H2["corr"]:.2f} mHa; at 2.5 Å it is
{1000 * C["h2_summary"]["corr_at_2p5"]:.1f} mHa. {T("Chemical accuracy", "रासायनिक परिशुद्धता")} is 1.6 mHa (about 1 kcal/mol). Each complex amplitude takes 16 bytes,
so 108 qubits would need about 5 × 10³³ bytes ({C["scaling"][-1]["memory_bytes"]:.2e}).</small></div>
<div class="box bio"><div class="box-title">Why FeMoco needs fault tolerance</div>The active centre of nitrogenase, the iron–molybdenum cofactor FeMoco, was
modelled by Reiher et al. (2017) with 54 electrons in 54 orbitals (108 spin orbitals). They estimated about <b>111 logical qubits</b>, on the order of
<b>a million physical qubits</b> with error correction, and run times from days to under a year. A logical qubit is many physical qubits working
together with {T("error correction", "त्रुटि सुधार")}; today's machines have tens to hundreds of noisy physical qubits and no logical qubits at this
scale ({T("noise", "रव")}, Preskill 2018). VQE on noisy hardware is not expected to reach FeMoco.</div>
<h3 class="lens">See it</h3>
{F("s2_vqe", "From a molecule to a VQE energy, and how far FeMoco is")}
<div class="box warn"><div class="box-title">Common misconception</div>"VQE will soon design a better fertiliser catalyst." Every number in Hands-on C
came from a classical simulator, and exact diagonalisation was faster. The method is the lesson; real catalyst design waits for fault-tolerant machines.</div>
</section>

<section id="t-honest">
<h2>A5 · Reading the three results honestly</h2>
<div class="tablewrap"><table class="plain wide"><thead><tr><th></th><th>What it showed</th><th>What it did not show</th></tr></thead><tbody>
<tr><td><b>A · QAOA</b></td><td>The best plan became the most likely outcome at every depth; P(legal plan) rose from {6 / 64:.2f} (random) to {f(DEP[3]["P_feasible"], 2)} at p = 3.</td>
<td>Any speed-up: 64 plans take microseconds on a laptop. Deeper circuits (depth {DEP[3]["depth"]} at p = 3) would suffer from noise on hardware. Quantum
advantage for optimisation is an open research question.</td></tr>
<tr><td><b>B · VQC</b></td><td>A 25-parameter circuit learns the task ({f(SM["VQC (4 qubits, 2 layers)"]["mean"])} ± {f(SM["VQC (4 qubits, 2 layers)"]["sd"])}) and is close to
logistic regression ({f(SM["Logistic regression"]["mean"])} ± {f(SM["Logistic regression"]["sd"])}).</td>
<td>Any gain over random forest ({f(SM["Random forest"]["mean"])}) or RBF-SVM ({f(SM["SVM (RBF kernel)"]["mean"])}); any benefit from entanglement; the cost of
shots on real hardware (120 predictions × 1000 shots = 120 000 circuit runs).</td></tr>
<tr><td><b>C · VQE</b></td><td>Exact H₂ energies along the whole bond-breaking curve; {100 * N2["corr_recovered"]:.1f} % of the N₂ correlation energy on 12 qubits.</td>
<td>Anything a laptop cannot do; stretched N₂ (the simple self-consistent-field step lands on a wrong solution beyond about 1.25 Å, so it is left as an
exercise); FeMoco.</td></tr>
</tbody></table></div>
<div class="box key"><div class="box-title">The take-home</div>QAOA, VQC and VQE are the same hybrid loop pointed at three agricultural questions.
Learn the workflow now, benchmark it honestly, and watch for problems where the data or the physics are quantum to begin with.</div>
</section>
</section>'''


# ------------------------------------------------------------------------------------------------ notebook rendering
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿⭐⬆↔-⇿‍️]")
MATH = re.compile(r"(\$\$.+?\$\$|\$[^$\n]+?\$)", re.S)


def nb_md(src, nbid, toc):
    """Render one markdown cell: emoji removed (page style), maths protected from the markdown parser for KaTeX."""
    src = EMOJI.sub("", src).replace(" **Instructor / solution version**", "**Instructor / solution version**")
    keep = []

    def stash(m):
        keep.append(m.group(0))
        return f"MATHPLACEHOLDER{len(keep) - 1}X"
    out = render_md(MATH.sub(stash, src), nbid, toc)
    return re.sub(r"MATHPLACEHOLDER(\d+)X", lambda m: html.escape(keep[int(m.group(1))]), out)


def render_nb(key):
    h = HO[key]
    data = json.loads((ROOT / "notebooks" / f"{h['name']}_INSTRUCTOR.ipynb").read_text(encoding="utf-8"))
    cells = data["cells"][1:-1]                       # drop the Avyagraha header and footer (shown by the page itself)
    toc, body, n_code = [], [], 0
    for i, c in enumerate(cells):
        src = "".join(c["source"])
        if c["cell_type"] == "markdown":
            if i == 0:                                # the notebook's own title cell: the page heading already shows the title
                src = "\n".join(ln for ln in src.splitlines() if not ln.startswith(("# ", "### ")))
            if "Instructor / solution version" in src:
                continue
            body.append(nb_md(src, key, toc))
        else:
            n_code += 1
            body.append(render_code(src, c.get("outputs", []), key, n_code, "heavy"))
    nav = " ".join(f'<a href="#{a}">{e(t.split("(")[0].strip())}</a>' for a, t in toc)
    return f'<div class="steps-nav"><b>Jump to:</b> {nav}</div><div class="nbwrap">{"".join(body)}</div>', n_code, toc


def actions(key):
    h = HO[key]
    n = h["name"]
    return (f'<div class="nb-actions">'
            f'<a class="btn colab" href="{COLAB}{n}_STUDENT.ipynb" target="_blank" rel="noopener">Open in Colab (participant copy)</a>'
            f'<a class="btn ghost" href="{COLAB}{n}_INSTRUCTOR.ipynb" target="_blank" rel="noopener">Open in Colab (with solutions)</a>'
            f'<a class="btn ghost" href="notebooks/{n}_STUDENT.ipynb" download>Download .ipynb</a>'
            f'<a class="btn ghost" href="assets/fig/{h["guide"]}" target="_blank" rel="noopener">Guide deck (PDF, {h["slides"]} slides)</a></div>')


def ho_head(key, intro):
    h = HO[key]
    return (f'<div class="ho-head" id="{key}"><span class="tag">Hands-on {h["key"]} · {e(h["tool"])}</span>'
            f'<h1>Hands-on {h["key"]} · {e(h["title"])}</h1><div class="sub">{hi(h["title_hi"])}</div></div>{intro}{actions(key)}')


def nb_section(key, n_code):
    return (f'<h2 id="{key}-notebook">The notebook, step by step</h2>'
            f'<p>The executed solution notebook as the speaker ran it ({n_code} code cells, 0 errors). Every code cell needs Qiskit or PennyLane, so it runs in '
            f'Colab or Jupyter, not in this page; the outputs shown were saved when the notebook was executed. The participant copy is the same '
            f'notebook with a few blanks to fill.</p>')


def hands_on_a():
    nbhtml, n_code, _ = render_nb("ha")
    q = D["qaoa"]
    prof, wat = q["profit"], q["water"]
    feas = "".join(f'<tr{" class=hl" if p["x"] == A["optimum"]["x"] else ""}><td><code>{p["x"]}</code></td><td>{e(p["plan"])}</td><td class="n">{p["profit"]:.0f}</td></tr>'
                   for p in A["feasible_plans"])
    dep = "".join(f'<tr><td class="n">{d["p"]}</td><td class="n">{d["depth"]}</td><td class="n">{d["energy"]:.3f}</td><td class="n">{d["P_opt"]:.3f}</td>'
                  f'<td class="n">{d["P_feasible"]:.3f}</td><td class="n">{d["opt_count"]}</td><td>{e(d["best_sampled_plan"])}</td></tr>' for d in A["qaoa_by_depth"])
    p3 = "".join(f'<tr{" class=hl" if pl == A["optimum"]["plan"] else ""}><td><code>{b}</code></td><td>{e(pl)}</td><td class="n">{c}</td><td>{"yes" if ok else "no"}</td></tr>'
                 for b, c, pl, ok in A["p3_top8_counts"])
    lm = D["qaoa"]["landscape"]["min"]
    intro = f'''<p class="part-sub">About 2 hours as a lab · 6 qubits · runs on free Colab in about a minute · Qiskit {e("2.6.2")} (tested by the speaker)</p>'''
    return f'''<section class="s2" id="s-ha">{ho_head("ha", intro)}
<h2 id="ha-story">The question</h2>
<p>A farmer near Nagpur has two plots, one irrigated and one rainfed, and three kharif crops of Vidarbha: soybean, cotton and tur (pigeonpea). Choose
<b>one crop per plot</b> to maximise profit, while the two plots together use at most <b>{q["budget"]:.0f} units</b> of irrigation water. The numbers are
illustrative teaching values; Exercise 3 replaces them with a participant's own district.</p>
<div class="tablewrap"><table class="plain num"><thead><tr><th>Profit (Rs '000 per plot)</th>{"".join(f'<th class="n">{c}</th>' for c in q["crops"])}</tr></thead><tbody>
<tr><td>{e(q["plots"][0])}</td>{"".join(f'<td class="n">{v:.0f}</td>' for v in prof[0])}</tr>
<tr><td>{e(q["plots"][1])}</td>{"".join(f'<td class="n">{v:.0f}</td>' for v in prof[1])}</tr>
<tr><td>Water units needed</td>{"".join(f'<td class="n">{v:.0f}</td>' for v in wat)}</tr></tbody></table></div>
<p>Six yes/no decisions, so six qubits and 2⁶ = 64 possible plans. Brute force checks all of them: only <b>{A["n_feasible"]} of 64</b> obey both rules, and the best
is <b>{A["optimum"]["plan"]}, Rs {A["optimum"]["profit"]:.0f}k</b>. Cotton on both plots would earn 110 but needs 14 water units.</p>
{fig("s2_A_bruteforce_energies.png", "All 64 bit strings sorted by QUBO energy (A = B = 100): the six legal plans (green) have the lowest energies, and the best plan (orange) is the very lowest. Speaker's figure.")}
<div class="grid2"><div><table class="plain num"><thead><tr><th>x</th><th>Plot-1 | Plot-2</th><th class="n">Rs k</th></tr></thead><tbody>{feas}</tbody></table></div>
<div><div class="box warn"><div class="box-title">Why the penalty size matters</div>With A = B = 10 the three lowest energies all break a rule, starting with
"{e(A["small_penalty_top3"][0]["plan"])}" at {A["small_penalty_top3"][0]["energy"]:.0f}. A penalty must cost more than breaking the rule earns; the biggest
single profit is 60, so 100 is safe.</div></div></div>

<h2 id="ha-circuit">The circuit</h2>
<p>H on every qubit makes the equal superposition of all 64 plans. The cost layer writes h<sub>i</sub> as RZ gates and J<sub>ij</sub> as RZZ gates: the six
same-plot couplings enforce one crop per plot, the three others the water rule. The RX mixer finishes the layer. At p = 1: depth
{A["circuit_p1"]["depth"]}, gates {", ".join(f"{k} {v}" for k, v in A["circuit_p1"]["ops"].items())}.</p>
{fig("s2_A_qaoa_circuit_p1.png", "The p = 1 QAOA circuit drawn by Qiskit: H layer, RZ(2γh<sub>i</sub>), nine RZZ couplings, RX(2β) mixer. Speaker's figure.")}

<h2 id="ha-results">Results</h2>
<p>COBYLA tuned the angles from 8 random starts at each depth, and the optimised circuit was sampled with 4096 shots. Probabilities below are exact
(state-vector) values; counts are from the 4096 shots.</p>
<div class="tablewrap"><table class="plain num wide"><thead><tr><th class="n">p</th><th class="n">depth</th><th class="n">⟨H<sub>C</sub>⟩</th><th class="n">P(best plan)</th>
<th class="n">P(legal plan)</th><th class="n">best-plan count / 4096</th><th>best sampled plan</th></tr></thead><tbody>{dep}
<tr><td colspan="3">random guessing</td><td class="n">{A["random_guess_P_opt"]:.3f}</td><td class="n">{6 / 64:.3f}</td><td></td><td></td></tr></tbody></table></div>
<div class="grid2"><div>{fig("s2_A_quality_vs_depth.png", "Probability of a legal plan and of the best plan against QAOA depth. Gains flatten after p = 3 (p = 4 gives 0.77). Speaker's figure.")}</div>
<div>{fig("s2_A_qaoa_training.gif", "One COBYLA run at p = 2: as ⟨H<sub>C</sub>⟩ falls from +0.68 to −1.66, probability drains from 'rule broken' (red) into legal plans. Speaker's animation.")}</div></div>
{fig("s2_A_plan_distribution.png", "Probability of each legal plan and of 'rule broken' at p = 1 and p = 3 (exact simulation): rule-breaking plans shrink from 0.65 to 0.22. Speaker's figure.")}
<div class="grid2"><div>{fig("s2_A_counts_p3.png", "The eight most frequent bit strings at p = 3 (4096 shots), as Qiskit prints them, qubit 5 on the left. 100010 reversed is 010001 = Cotton | Tur. Speaker's figure.")}</div>
<div><table class="plain num"><thead><tr><th>Qiskit string</th><th>plan</th><th class="n">count</th><th>legal</th></tr></thead><tbody>{p3}</tbody></table>
<p class="src-note">Qiskit puts qubit 0 on the right, so each string is reversed before decoding (Step 8: <code>b[::-1]</code>); plan names are from the results file.</p></div></div>
<div class="grid2"><div>{fig("s2_A_landscape_p1.png", "The p = 1 cost landscape on a 61 × 41 grid; white star = grid minimum, ⟨H<sub>C</sub>⟩ = −1.458. Speaker's figure (see the note on the axis labels).")}</div>
<div><div class="box warn"><div class="box-title">A note on the angle labels</div>Qiskit orders a circuit's parameters by name, so <code>beta[…]</code> comes before
<code>gamma[…]</code>. The notebook binds its angle values by position, so the first value goes to β and the second to γ. The optimisation and every
probability and count above are unaffected, but the printed "(gamma, beta) = [2.774 0.484]" are really β = 2.774 and γ = 0.484, and the axes of
this landscape are swapped: the horizontal axis is β, the vertical axis γ. Explorer C1 recomputes the same grid with the axes labelled by the parameter
actually bound (minimum at β = {lm["beta"]:.3f}, γ = {lm["gamma"]:.3f}). To bind by name, pass a dictionary:
<code>qc.assign_parameters(dict(zip(list(gamma) + list(beta), values)))</code>.</div></div></div>

<h2 id="ha-reading">How to read it</h2>
<div class="box interp"><div class="box-title">Interpretation</div>QAOA made {A["optimum"]["plan"]} the most likely single outcome at every depth and raised
the chance of a legal plan from {6 / 64:.2f} to {f(DEP[3]["P_feasible"], 2)}. At p = 1 the best plan was only tied for the most frequent count (254 and 254),
which is why the notebook checks every sampled plan and keeps the best. Each layer adds 7 to the circuit depth, so on noisy hardware deeper is not
automatically better.</div>
<div class="box warn"><div class="box-title">What it did not do</div>Beat a laptop: brute force over 64 plans is instant. Run on hardware: everything here is
an exact simulation. Show quantum advantage for optimisation, which remains an open research question. The session teaches the <b>workflow</b>:
problem → QUBO → Hamiltonian → circuit → hybrid optimisation → sampling, the same steps that scale to 100+ variables where brute force is impossible.</div>
{nb_section("ha", n_code)}{nbhtml}
</section>'''


def hands_on_b():
    nbhtml, n_code, _ = render_nb("hb")
    fm = B["feature_means"]
    rows = "".join(f'<tr><td>{n}</td><td class="n">{fm[k]["rice"]:.1f}</td><td class="n">{fm[k]["jute"]:.1f}</td></tr>'
                   for k, n in [("temperature", "temperature (°C)"), ("humidity", "humidity (%)"), ("ph", "soil pH"), ("rainfall", "rainfall (mm)")])
    s0 = B["repeated_splits"][0]
    order = sorted(SM, key=lambda m: -SM[m]["mean"])
    comp = "".join(f'<tr><td>{e(m)}</td><td class="n">{s0[m]:.3f}</td><td class="n">{SM[m]["mean"]:.3f} ± {SM[m]["sd"]:.3f}</td>'
                   f'<td class="n">{min(s[m] for s in B["repeated_splits"]):.3f}–{max(s[m] for s in B["repeated_splits"]):.3f}</td></tr>' for m in order)
    sh = B["shots_effect_seed0"]
    shots = "".join(f'<tr><td>{k}</td><td class="n">{v["mean"]:.3f}</td><td class="n">{v["sd"]:.3f}</td></tr>' for k, v in sh.items())
    kb = B["kernel_block_means"]
    intro = '<p class="part-sub">About 2 hours as a lab · 4 qubits · about 3 minutes on free Colab · PennyLane 0.45.1 (tested by the speaker)</p>'
    return f'''<section class="s2" id="s-hb">{ho_head("hb", intro)}
<h2 id="hb-story">The question</h2>
<p>From <b>temperature, humidity, soil pH and rainfall</b>, decide whether a field suits <b>rice</b> ({hi("धान")}) or <b>jute</b> ({hi("पटसन")}). Both are humid kharif
crops, so the task is not trivial. The data are the public Crop Recommendation dataset (2200 rows, 22 crops; a teaching dataset compiled from Indian
sources, not field-trial data), of which the notebook keeps {B["class_counts"]["rice"]} rice and {B["class_counts"]["jute"]} jute rows: 80 for training and 120 for testing.</p>
{fig("s2_B_data_view.png", "Rice and jute fields by rainfall and humidity (left) and their temperatures (right): rainfall helps, but the two clouds overlap. Speaker's figure.")}
<div class="grid2"><div><table class="plain num"><thead><tr><th>mean</th><th class="n">rice</th><th class="n">jute</th></tr></thead><tbody>{rows}</tbody></table></div>
<div><div class="box warn"><div class="box-title">{T("Data leakage", "डेटा रिसाव")}</div>Split first, then fit the scaler on the training rows only. Fitting it on all
200 rows lets the test set shape the model.</div></div></div>

<h2 id="hb-circuit">The circuit</h2>
<div class="grid2"><div>{fig("s2_B_vqc_circuit.png", "The 4-qubit VQC: RY angle encoding of the four features, two StronglyEntanglingLayers (trainable rotations + CNOT ring), read-out = mean ⟨Z⟩ over the four qubits. Speaker's figure.", "s2fig", 360)}</div>
<div><p>Four features, four qubits. AngleEmbedding turns each scaled feature into RY(x<sub>k</sub>), and the notebook checks that the circuit's ⟨Z⟩ equals cos x
exactly. Two StronglyEntanglingLayers add 2 × 4 × 3 = 24 trainable angles; with a bias that is <b>{B["vqc_n_params"]} parameters</b>. The prediction is the
average ⟨Z⟩ over the four qubits: above 0 is rice, below 0 is jute.</p>
<p>The read-out uses all four qubits on purpose: with a single-qubit read-out, the "no entanglement" model could see only one feature, and the ablation
in Step 10 would be unfair.</p>
<p>The quantum kernel in Step 9 uses IQPEmbedding instead and no trainable gates at all.</p></div></div>

<h2 id="hb-results">Results</h2>
<p>Seed 0 is the split in the notebook. The speaker repeated the whole comparison on five random splits (seeds 0–4) to see how much one split can mislead.</p>
<div class="tablewrap"><table class="plain num wide"><thead><tr><th>model</th><th class="n">seed 0</th><th class="n">mean ± SD, 5 splits</th><th class="n">range</th></tr></thead><tbody>{comp}</tbody></table></div>
<p class="src-note">Standard error of one accuracy on 120 test fields ≈ √(0.9 × 0.1 / 120) = 0.027.</p>
{fig("s2_B_model_comparison.png", "Test accuracy, mean ± SD over 5 random splits (80 train / 120 test). Grey: classical; violet, teal, orange: quantum models. Speaker's figure.")}
<div class="grid2"><div>{fig("s2_B_learning_curve.png", "VQC training, seed 0: loss and accuracy over 30 epochs. Test accuracy wobbles between 0.78 and 0.93 after epoch 3, because each mini-batch nudges all 25 parameters. Speaker's figure.")}</div>
<div>{fig("s2_B_vqc_training.gif", "The test fields by rainfall and humidity while the VQC trains; green = correct, red = wrong. Test accuracy 0.75 after epoch 1, 0.90 after epoch 30. Speaker's animation.")}</div></div>
<div class="grid2"><div><h3>Shots: hardware gives samples</h3>
<p>The same trained VQC, with each prediction estimated from a finite number of {T("shots", "शॉट")} (5 repeats, seed 0 split):</p>
<table class="plain num"><thead><tr><th>shots per prediction</th><th class="n">test accuracy</th><th class="n">SD</th></tr></thead><tbody>{shots}</tbody></table>
<p class="src-note">The notebook uses 3 repeats, so its numbers differ slightly. On a real chip, 120 predictions × 1000 shots = 120 000 circuit runs, and training needs many more.</p></div>
<div>{fig("s2_B_kernel_matrix.png", f"Quantum-kernel matrix of the training fields, sorted by crop. Mean similarity rice–rice {kb['rice_rice']:.2f}, jute–jute {kb['jute_jute']:.2f}, rice–jute {kb['rice_jute']:.2f}: same-crop pairs look more alike, but the contrast is modest. Speaker's figure.", "s2fig narrow")}</div></div>

<h2 id="hb-reading">How to read it</h2>
<div class="box interp"><div class="box-title">Interpretation</div>On this tabular data <b>classical models win</b>: random forest ({f(SM["Random forest"]["mean"])}) and
RBF-SVM ({f(SM["SVM (RBF kernel)"]["mean"])}) are about 5 points above the VQC ({f(SM["VQC (4 qubits, 2 layers)"]["mean"])}). The VQC is competitive with logistic
regression ({f(SM["Logistic regression"]["mean"])}) using only 25 parameters. Removing entanglement barely matters, and the quantum kernel is last
({f(SM["Quantum-kernel SVM"]["mean"])}). On seed 0 the VQC ties logistic regression at 0.900; on seed 3 it scores 0.858. Repeat, average, report the spread.</div>
<div class="box try"><div class="box-title">Where QML may still help</div>Very few labels, data that are quantum to begin with (from quantum sensors or
simulations), or as a research tool. Not yet as a replacement for random forests on tabular field data. Exercise 4 (train on only 20 fields) is where
quantum kernels are sometimes proposed.</div>
{nb_section("hb", n_code)}{nbhtml}
</section>'''


def hands_on_c():
    nbhtml, n_code, _ = render_nb("hc")
    cv = {round(d["R"], 1): d for d in C["h2_curve"]}
    corr = "".join(f'<tr><td class="n">{R:.1f}</td><td class="n">{cv[R]["hf"]:.4f}</td><td class="n">{cv[R]["exact"]:.4f}</td>'
                   f'<td class="n">{1000 * (cv[R]["exact"] - cv[R]["hf"]):.1f}</td></tr>' for R in (0.7, 1.1, 1.5, 1.9, 2.5))
    def mem(b):
        return f"{b:.0f} B" if b < 1e3 else (f"{b / 1e3:.0f} kB" if b < 1e6 else (f"{b / 1e6:.0f} MB" if b < 1e9 else sci(b) + " B"))
    scale = "".join(f'<tr><td>{e(s["system"])}</td><td class="n">{s["qubits"]}</td><td class="n">{"–" if s["terms"] is None else format(s["terms"], ",")}</td>'
                    f'<td class="n">{mem(s["memory_bytes"])}</td></tr>' for s in C["scaling"])
    intro = '<p class="part-sub">About 2 hours as a lab · 4 qubits (H₂) and 12 qubits (N₂) · under a minute on the speaker\'s laptop, allow 1–2 minutes on free Colab · PennyLane 0.45.1</p>'
    return f'''<section class="s2" id="s-hc">{ho_head("hc", intro)}
<h2 id="hc-story">The question</h2>
<p>Nitrogen {T("fertiliser", "उर्वरक")} starts as ammonia: N₂ + 3 H₂ → 2 NH₃. The Haber–Bosch process needs about 400–500 °C and 150–300 atm because the N≡N
triple bond is very strong. Soil bacteria do the same at room temperature with the enzyme nitrogenase, whose active centre is the iron–molybdenum
cluster FeMoco. A better {T("catalyst", "उत्प्रेरक")} breaks bonds cheaply, and designing one means computing energies as bonds stretch. The hands-on
computes molecular energies three ways, Hartree–Fock, VQE on a simulator, and exact diagonalisation, from H₂ to N₂, and ends with how large FeMoco really is.
No data file is needed: molecules are defined by their atom positions.</p>

<h2 id="hc-circuit">The circuit</h2>
<p>H₂ at {H2["R"]} Å becomes {H2["qubits"]} qubits and a Hamiltonian of {H2["pauli_terms"]} Pauli terms. Hartree–Fock fills the two lowest spin orbitals, |1100⟩,
with E<sub>HF</sub> = {H2["hf"]:.5f} Ha. One DoubleExcitation gate on wires [0, 1, 2, 3] moves both electrons up together; gradient descent reaches
<b>{H2["vqe"]:.5f} Ha</b> in {H2["steps"]} steps (θ = {H2["theta"]:.3f}), against the exact {H2["exact"]:.5f} Ha: an error of {H2["vqe_error"]:.1e} Ha, far below chemical
accuracy (1.6 mHa). The correlation energy missed by Hartree–Fock is {1000 * H2["corr"]:.2f} mHa.</p>
<div class="grid2"><div>{fig("s2_C_h2_vqe.png", "VQE on H₂ at 0.7414 Å: the energy falls from the Hartree–Fock value to the exact value in 16 gradient-descent steps. Speaker's figure.")}</div>
<div>{fig("s2_C_n2_vqe.png", f"N₂ at {N2['R']} Å on {N2['qubits']} qubits ({N2['doubles']} double + {N2['singles']} single excitations = {N2['vqe_params']} parameters): VQE converges in {N2['vqe_steps']} steps to within {N2['vqe_error_mHa']:.2f} mHa of exact. Speaker's figure.")}</div></div>

<h2 id="hc-results">Results</h2>
<h3>Breaking the H–H bond</h3>
{fig("s2_C_h2_curve.png", "Left: H₂ energy against H–H distance; grey dashes Hartree–Fock, orange exact, violet dots VQE with one parameter. Right: correlation energy, which grows as the bond stretches. Speaker's figure.")}
<div class="grid2"><div><table class="plain num"><thead><tr><th class="n">H–H (Å)</th><th class="n">E<sub>HF</sub> (Ha)</th><th class="n">E<sub>exact</sub> (Ha)</th><th class="n">correlation (mHa)</th></tr></thead><tbody>{corr}</tbody></table></div>
<div class="box key"><div class="box-title">Lesson</div>The mean field fails as the bond breaks; VQE stays exact along the whole curve (largest error
{C["h2_summary"]["max_vqe_error"]:.1e} Ha). Bond breaking is where quantum methods earn their keep.</div></div>
<h3>The N≡N triple bond on 12 qubits</h3>
<p>In this basis N₂ has 14 electrons in 10 orbitals (20 qubits). The active space keeps the 6 bonding electrons in 6 orbitals: {N2["qubits"]} qubits and
{N2["terms"]} Pauli terms. Hartree–Fock {N2["hf"]:.5f} Ha, exact {N2["exact"]:.5f} Ha, VQE <b>{N2["vqe"]:.5f} Ha</b>: error {N2["vqe_error_mHa"]:.2f} mHa,
<b>{100 * N2["corr_recovered"]:.1f} %</b> of the correlation energy ({1000 * N2["corr"]:.0f} mHa, about six times that of H₂).</p>
<div class="box warn"><div class="box-title">Why N₂ is shown only at its equilibrium length</div>PennyLane's built-in self-consistent-field step lands on a
wrong solution once N₂ is stretched beyond about 1.25 Å: in the speaker's run the Hartree–Fock energy jumps from −107.488 Ha at 1.2 Å to −106.936 Ha at
1.3 Å. A stretched-N₂ curve from this code would be wrong, so it is Exercise 3, a lesson on why stretched triple bonds are hard.</div>
<h3>From H₂ to FeMoco</h3>
<div class="grid2"><div><table class="plain num"><thead><tr><th>system (STO-3G)</th><th class="n">qubits</th><th class="n">Pauli terms</th><th class="n">memory, exact state</th></tr></thead><tbody>{scale}</tbody></table>
<p class="src-note">Memory = 16 × 2ⁿ bytes. Term counts from PennyLane 0.45 (Jordan–Wigner). FeMoco model from Reiher et al. (2017).</p></div>
<div class="box bio"><div class="box-title">Nitrogenase needs fault tolerance</div>Reiher et al. (2017) estimated about 111 logical qubits for FeMoco, on the
order of a million physical qubits with error correction, and run times from days to under a year. Today's machines have tens to hundreds of noisy
physical qubits.</div></div>

<h2 id="hc-reading">How to read it</h2>
<div class="box interp"><div class="box-title">Interpretation</div>VQE matches the exact H₂ energy and recovers {100 * N2["corr_recovered"]:.1f} % of the N₂ correlation
energy, but <b>so does a laptop</b>: every number here came from a classical simulator, and exact diagonalisation was faster than VQE at this size. On
real hardware, shot noise and gate noise would make VQE worse. The point is the method and the scaling, not a quantum speed-up or a new fertiliser.
STO-3G is the smallest basis set: absolute energies are far from experiment, but the differences between methods are what matter here.</div>
{nb_section("hc", n_code)}{nbhtml}
</section>'''


# ------------------------------------------------------------------------------------------------ Part C, Part D
def explorers():
    q = D["qaoa"]
    return f'''<section class="part s2" id="explorer"><div class="part-head"><span class="tag">Part C</span><h1>Interactive explorers</h1></div>
<p class="part-sub">These run in your browser without Python. Numbers come from the speaker's results files and from scripts/s2_export.py, which recomputed the
exact plan probabilities and the p = 1 landscape with the speaker's own functions and optimised angles (docs/assets/s2_data.js).</p>

<h2 id="c-qaoa">C1 · QAOA: depth, plan probabilities and the energy landscape</h2>
<p>Move the depth p. The bars are the exact probabilities of all 64 plans with the optimised angles for that depth, sorted from the lowest QUBO energy
(left) to the highest; teal = legal plan, orange = the best plan, grey = breaks a rule; the dashed line is random guessing (1/64).</p>
<div class="ex-row"><label>QAOA depth p <input id="c1-p" type="range" min="1" max="4" step="1" value="1"> <b id="c1-p-val"></b></label></div>
<div id="c1a" class="plot wide"></div>
<p class="stats" id="c1-stats"></p>
<div class="grid2"><div id="c1d" class="plot"></div><div id="c1c" class="plot"></div></div>
<p class="src-note">Right: the p = 1 landscape on the notebook's grid, with the axes labelled by the parameter actually bound (see the note in Hands-on A);
the star is the grid minimum, ⟨H<sub>C</sub>⟩ = {q["landscape"]["min"]["value"]:.3f}.</p>
<div id="c1b" class="plot"></div>

<h2 id="c-vqc">C2 · VQC: one split or five?</h2>
<p>Diamonds and bars: mean ± SD of each model over the five random splits. Small dots: single splits. Choose one split to see how its ranking differs.</p>
<div class="ex-row"><label>show <select id="c2-seed"></select></label></div>
<div id="c2a" class="plot"></div>
<p class="stats" id="c2-stats"></p>
<div class="grid2"><div id="c2b" class="plot"></div><div id="c2c" class="plot"></div></div>

<h2 id="c-vqe">C3 · VQE: stretch the H–H bond</h2>
<p>Move the bond length. The vertical bar on the left chart is the correlation energy at that distance, the part Hartree–Fock misses and VQE recovers.</p>
<div class="ex-row"><label>H–H distance <input id="c3-r" type="range" min="0" max="22" step="1" value="4"> <b id="c3-r-val"></b></label></div>
<div class="grid2"><div id="c3a" class="plot"></div><div id="c3b" class="plot"></div></div>
<p class="stats" id="c3-stats"></p>
<div class="grid2"><div id="c3c" class="plot"></div><div id="c3d" class="plot"></div></div>
</section>'''


REFERENCES = '''
<li>Farhi E., Goldstone J., Gutmann S. (2014) A quantum approximate optimization algorithm. arXiv:1411.4028.</li>
<li>Lucas A. (2014) Ising formulations of many NP problems. <em>Frontiers in Physics</em> 2: 5.</li>
<li>Peruzzo A. et al. (2014) A variational eigenvalue solver on a photonic quantum processor. <em>Nature Communications</em> 5: 4213.</li>
<li>Reiher M., Wiebe N., Svore K.M., Wecker D., Troyer M. (2017) Elucidating reaction mechanisms on quantum computers. <em>PNAS</em> 114: 7555–7560.</li>
<li>Mitarai K., Negoro M., Kitagawa M., Fujii K. (2018) Quantum circuit learning. <em>Physical Review A</em> 98: 032309.</li>
<li>Schuld M., Bergholm V., Gogolin C., Izaac J., Killoran N. (2019) Evaluating analytic gradients on quantum hardware. <em>Physical Review A</em> 99: 032331.</li>
<li>Havlíček V. et al. (2019) Supervised learning with quantum-enhanced feature spaces. <em>Nature</em> 567: 209–212.</li>
<li>Schuld M., Killoran N. (2019) Quantum machine learning in feature Hilbert spaces. <em>Physical Review Letters</em> 122: 040504.</li>
<li>Bowles J., Ahmed S., Schuld M. (2024) Better than classical? The subtle art of benchmarking quantum machine learning models. arXiv:2403.07059.</li>
<li>Biamonte J. et al. (2017) Quantum machine learning. <em>Nature</em> 549: 195–202.</li>
<li>Cerezo M. et al. (2021) Variational quantum algorithms. <em>Nature Reviews Physics</em> 3: 625–644.</li>
<li>McClean J.R. et al. (2018) Barren plateaus in quantum neural network training landscapes. <em>Nature Communications</em> 9: 4812.</li>
<li>Preskill J. (2018) Quantum computing in the NISQ era and beyond. <em>Quantum</em> 2: 79.</li>
<li>Data: Ingle A. (2020) Crop Recommendation Dataset, Kaggle (mirror used by the notebook: github.com/Gladiator07/Harvestify). Software: Qiskit 2.6.2 and
PennyLane 0.45.1 (versions tested by the speaker), SciPy (COBYLA), scikit-learn.</li>
'''


def downloads():
    rows = "".join(
        f'<tr><td>Hands-on {h["key"]} · {e(h["title"])}</td><td><a href="notebooks/{h["name"]}_STUDENT.ipynb" download>participant</a> · '
        f'<a href="notebooks/{h["name"]}_INSTRUCTOR.ipynb" download>with solutions</a></td>'
        f'<td><a href="{COLAB}{h["name"]}_STUDENT.ipynb" target="_blank" rel="noopener">participant</a> · '
        f'<a href="{COLAB}{h["name"]}_INSTRUCTOR.ipynb" target="_blank" rel="noopener">with solutions</a></td>'
        f'<td><a href="assets/fig/{h["guide"]}" target="_blank" rel="noopener">guide deck PDF</a> ({h["slides"]} slides)</td></tr>' for h in HO.values())
    return f'''<section class="part s2" id="downloads"><div class="part-head"><span class="tag">Part D</span><h1>Downloads and references</h1></div>
<h2>Notebooks and guide decks</h2>
<div class="tablewrap"><table class="plain wide"><thead><tr><th>Hands-on</th><th>Download .ipynb</th><th>Open in Colab</th><th>Slides</th></tr></thead><tbody>{rows}</tbody></table></div>
<p>The guide decks contain animations that play in Adobe Acrobat Reader; other PDF viewers show the last frame (the GIFs on this page show the same animations).
Data: Hands-on B reads <code>Crop_recommendation.csv</code> from the public mirror automatically; Hands-on A and C need no data file. The numbers behind the
explorers are in <a href="assets/s2_data.js">assets/s2_data.js</a>.</p>
<h2>Sources and further reading</h2><ul class="refs">{REFERENCES}</ul></section>'''


def side_nav(tocs):
    a = [f'<nav id="side"><a class="brand" href="index.html"><img src="assets/avyagraha_logo_white.png" alt="Avyagraha">'
         f'<b>{META["label"]}<br><span>{e(META["short"])}</span></b></a>',
         '<a class="nbh" href="#top">Overview</a><a href="#plan">Session plan</a>',
         '<div class="grp">Part A · Theory</div>',
         '<a href="#t-loop">A1 · Farm problem to circuit</a><a href="#t-qaoa">A2 · QAOA</a><a href="#t-vqc">A3 · VQC and quantum kernels</a>'
         '<a href="#t-vqe">A4 · VQE and FeMoco</a><a href="#t-honest">A5 · Reading the results honestly</a>',
         '<div class="grp">Part B · Hands-on</div>']
    for k, h in HO.items():
        a.append(f'<a class="nbh" href="#{k}">{h["key"]} · {e(h["title"])}</a>')
        a.append(f'<a href="#{k}-story">The question</a><a href="#{k}-circuit">The circuit</a><a href="#{k}-results">Results</a>'
                 f'<a href="#{k}-reading">How to read it</a><a href="#{k}-notebook">The notebook</a>')
    a += ['<div class="grp">Part C · Explorers</div>', '<a href="#c-qaoa">C1 · QAOA depth and landscape</a><a href="#c-vqc">C2 · VQC: one split or five?</a>'
          '<a href="#c-vqe">C3 · VQE: stretch the bond</a>',
          '<div class="grp">Part D</div><a href="#downloads">Downloads &amp; references</a>',
          '<div class="grp">More</div><a href="index.html">Course home</a><a href="story.html">The story</a>'
          '<a href="basics.html">Session 1 · Building blocks</a><a href="handson.html">Session 2 · QML in practice</a>'
          '<a href="cases.html">Case studies</a><a href="quiz.html">Quiz</a>'
          f'<a href="{S.SITE}" target="_blank" rel="noopener">Avyagraha · aviqlabs.com</a></nav>']
    return "".join(a)


KATEX = "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/"


def build():
    body = f'''{CSS}<link rel="stylesheet" href="{KATEX}katex.min.css">{hero()}<div class="wrap">
<div class="howto"><strong>How to use this page.</strong> <b>Part A</b> explains the ideas shared by the three hands-ons, in plain words, as maths and as
interactive flowcharts (click a box, or press <b>Next ▶</b> / <b>Play</b>). <b>Part B</b> presents each hands-on: the question, the circuit, the speaker's results
and figures, an honest reading, and the full executed notebook. The notebooks need Qiskit or PennyLane, so they run in <b>Google Colab</b> (button
<b>Open in Colab</b>), not in this page. <b>Part C</b> has three explorers that run here with the real numbers. Boxes headed "How to run this session" are for the trainer.</div>
{glance()}
{plan()}
{theory()}
<section class="part" id="handson"><div class="part-head"><span class="tag">Part B</span><h1>The three hands-ons</h1></div>
<p class="part-sub">Each hands-on: the question, the circuit, the results with the speaker's figures, how to read them, and the executed notebook.</p></section>
{hands_on_a()}
{hands_on_b()}
{hands_on_c()}
{explorers()}
{downloads()}
</div>'''
    scripts = ('<script src="assets/plotly.min.js"></script>\n<script src="assets/s2_data.js"></script>\n<script src="assets/s2_flows.js"></script>\n'
               '<script src="assets/flowchart.js"></script>\n<script src="assets/s2_explorer.js"></script>\n'
               f'<script defer src="{KATEX}katex.min.js"></script>\n<script defer src="{KATEX}contrib/auto-render.min.js"></script>\n'
               '<script>window.addEventListener("load",()=>{if(window.renderMathInElement)renderMathInElement(document.querySelector("main"),'
               '{delimiters:[{left:"$$",right:"$$",display:true},{left:"\\\\[",right:"\\\\]",display:true},{left:"\\\\(",right:"\\\\)",display:false},'
               '{left:"$",right:"$",display:false}],ignoredTags:["script","noscript","style","textarea","pre","code","option"],throwOnError:false});});</script>\n')
    out = page_shell(f"{META['label']} · {META['title']} · GHRCE VAANI · Avyagraha",
                     "Three hands-ons on quantum machine learning for agriculture: QAOA crop allocation (Qiskit), a variational quantum classifier for rice vs jute "
                     "(PennyLane) and VQE for fertiliser chemistry, with honest classical baselines.",
                     side_nav(None), body, "", scripts)
    (DOCS / META["page"]).write_text(out, encoding="utf-8")
    print(f"docs/{META['page']}: {len(out) / 1e6:.2f} MB")


if __name__ == "__main__":
    build()
