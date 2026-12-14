"""Session 1 page (docs/basics.html): theory (Part A), session plan, Part C explorers, references.

Numbers on the page come from the executed notebooks (results/s1_nb1_keys.json, s1_nb2_keys.json; build them first with
python common/nbbuild.py s1), from the speaker's results (lecture_results.json, handsonB_results.json, cached in
results/s1_speaker_numbers.json), or from scripts/s1_make_data.py, which runs on import and writes docs/assets/s1_data.js.
Then: python common/sitebuild.py s1.
"""
import html
import json
import math
import re
import shutil
from pathlib import Path

import s1_make_data

ROOT = Path(__file__).resolve().parents[1]
DATA = s1_make_data.build()                  # also writes docs/assets/s1_data.js
K = DATA["k"]
K["map_temp"], K["map_ph"] = DATA["map"].get("temp_med", "…"), DATA["map"].get("ph_med", "…")
LEC = DATA["lecture"]
HBS = DATA["hb"]

# the speaker's Bloch-sphere animation (L1 deck), copied once for Part A
_GIF_SRC = ROOT.parent / "L1_Lecture_QML_Agri_Climate" / "gifs" / "L_bloch_ry.gif"
_GIF = ROOT / "docs" / "assets" / "fig" / "s1_bloch_ry.gif"
if _GIF_SRC.exists() and not _GIF.exists():
    _GIF.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(_GIF_SRC, _GIF)

META = {"ho": "s1", "label": "Session 1", "id": "s1", "title": "Quantum building blocks and a quantum classifier from scratch",
        "short": "Building blocks", "page": "basics.html",
        "lead": "What a qubit really is, why a measurement is a sample, how interference and entanglement work, why big quantum "
                "computers cannot be simulated, what today's noisy hardware can do, and how a variational quantum classifier is "
                "built and trained. Then you write a quantum simulator in 30 lines of NumPy, build a rice-or-jute quantum "
                "classifier from scratch, and test it honestly against classical models. Everything runs in your browser."}


def k(name):
    return html.escape(str(K.get(name, "…")))


def f3(x):
    return f"{x:.3f}"


SPK_SD = {int(n): v for n, v in LEC["shots_sd_observed"].items()}
SPK_TH = {int(n): v for n, v in LEC["shots_sd_theory"].items()}
SPK_BP = {int(n): v for n, v in LEC["barren_plateau_var"].items()}
SPK_C3 = LEC["three_circuits_1000_shots"]
BP_FACTOR_SPK = math.exp(-LEC["barren_fit_slope_per_qubit"])
SE120 = math.sqrt(0.9 * 0.1 / 120)
FID = DATA["fid"]
MEM = {int(n): v for n, v in LEC["statevector_bytes"].items()}
HB_KM = json.loads((ROOT / "results" / "s1_speaker_numbers.json").read_text())["hb"]["kernel_block_means"]


def human(b):
    for unit in ["B", "KB", "MB", "GB", "TB", "PB"]:
        if b < 1000:
            return f"{b:.1f} {unit}"
        b /= 1000
    return f"{b:.1f} EB"


def T(s):
    """Fill [[key]] from the notebook keys and turn ⟪…⟫ into a Hindi span."""
    s = re.sub(r"\[\[(\w+)\]\]", lambda m: k(m.group(1)), s)
    return re.sub(r"⟪(.*?)⟫", r'<span class="hi" lang="hi">\1</span>', s)


def F(name, caption):
    return f'<div class="flow-widget" data-flow="{name}" data-caption="{caption}"></div>'


def myth(wrong, right):
    return (f'<div class="box warn"><div class="box-title">Common misconception <span class="hi" lang="hi">(भ्रम)</span></div>'
            f'<b>&ldquo;{wrong}&rdquo;</b> {right}</div>')


def lenses(plain, maths, see):
    return (f'<div class="lenses"><div class="box key"><div class="box-title">In plain words</div>{plain}</div>'
            f'<div class="box stat"><div class="box-title">The maths</div>{maths}</div>'
            f'<div class="box try"><div class="box-title">See it</div>{see}</div></div>')


THEORY_TOC = [
    ("t-qubit", "A1 · Bit and qubit"), ("t-measure", "A2 · Measurement is sampling"), ("t-gates", "A3 · Gates are matrices"),
    ("t-interf", "A4 · Interference"), ("t-entangle", "A5 · Entanglement"), ("t-hardware", "A6 · Memory, hardware, noise"),
    ("t-qml", "A7 · What QML means; encoding"), ("t-vqc", "A8 · The variational classifier"),
    ("t-kernel", "A9 · Quantum kernels"), ("t-hype", "A10 · Barren plateaus and a hype check"),
]

STYLE = r'''<style>
.hi{font-family:"Kohinoor Devanagari","Noto Sans Devanagari","Nirmala UI","Mangal",sans-serif;color:#5a3d8a}
.s1 .lenses{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px;margin:10px 0}
.s1 .lenses .box{margin:0}
@media (max-width:1100px){.s1 .lenses{grid-template-columns:1fr}}
.s1 .formula{overflow-x:auto}
.s1 .formula small{display:block;color:#5D6D75;font-size:12.5px;margin-top:3px}
.s1 table.plain td,.s1 table.plain th{vertical-align:top}
.s1 table.gates td{vertical-align:middle}
.s1 table.num td,.s1 table.num th{text-align:right}
.s1 table.num td:first-child,.s1 table.num th:first-child{text-align:left}
.s1 figure.gif{margin:6px 0 10px;text-align:center}.s1 figure.gif img{max-width:420px;width:100%;border:1px solid #DDE3D6;border-radius:6px}
.s1 figure.gif figcaption{font-size:13px;color:#5D6D75}
.hero .hi-sub{font-size:20px;margin:4px 0 0;color:#d9cdf0}
.hero .hi-sub .hi{color:#d9cdf0}
.s1 .bloch-wrap{display:grid;grid-template-columns:340px 1fr;gap:16px;align-items:start}
@media (max-width:1000px){.s1 .bloch-wrap{grid-template-columns:1fr}}
.s1 #bl-svg{width:100%;max-width:340px;border:1px solid #DDE3D6;border-radius:7px;background:#fff}
.s1 .readout{font:15px "SF Mono",Menlo,Consolas,monospace;line-height:1.6;margin:6px 0}
.s1 .cb-grid{display:grid;grid-template-columns:repeat(6,minmax(120px,1fr));gap:8px;margin:8px 0}
@media (max-width:1000px){.s1 .cb-grid{grid-template-columns:repeat(2,1fr)}}
.s1 .cb-slot{border:1px solid #DDE3D6;border-radius:6px;padding:6px 8px;font-size:13.5px}
.s1 .cb-slot select{width:100%;margin:3px 0}.s1 .cb-slot input[type=range]{width:100%}
.s1 #cb-svg{width:100%;border:1px solid #DDE3D6;border-radius:7px;background:#fff;max-height:170px}
.s1 table.amps td,.s1 table.amps th{font-family:"SF Mono",Menlo,Consolas,monospace;font-size:13.5px;text-align:right;padding:4px 10px}
.s1 .controls button.btn{background:#0F1D26;color:#fff}
.s1 .small{font-size:13.5px}
.s1 .katex{font-size:1.06em}
</style>'''

KATEX = ('<link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.css">'
         '<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/katex.min.js"></script>'
         '<script defer src="https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/contrib/auto-render.min.js"></script>')

THEORY = STYLE + KATEX + T(r'''
<div id="s1-hisub" hidden><span class="hi" lang="hi">मूल तत्व: क्यूबिट से क्वांटम वर्गीकारक तक</span></div>
<div class="s1">
<section id="t-qubit">
<h2>A1 · Bit and qubit <span class="hi" lang="hi">बिट बनाम क्यूबिट</span></h2>
<p>A farmer in Vidarbha decides each season between cotton and tur. Written down, the decision is a <b>bit</b> ⟪(बिट)⟫: 0 or 1,
cotton or tur. Every classical computer, from a phone to a weather supercomputer, stores and moves such bits. A quantum
computer stores <b>qubits</b> ⟪(क्यूबिट)⟫. A qubit is not a faster bit and not a bit that is &ldquo;both at once&rdquo;. It is a
small set of numbers, the <b>amplitudes</b> ⟪(आयाम)⟫, that decide how likely each answer is when you look, and that can
<i>cancel each other</i>, which no probability can do. This whole session builds on that one idea.</p>
''' + lenses(
    "A bit is a switch. A qubit is like a coin spinning in the air: until it lands (we <b>measure</b> it) it is described by "
    "two numbers that set the odds of heads and tails. Unlike a coin's odds, these numbers can be negative or complex, and that is "
    "where quantum effects come from.",
    r"\(|\psi\rangle = \alpha|0\rangle + \beta|1\rangle,\; |\alpha|^2 + |\beta|^2 = 1\)<br>"
    r"\(P(0) = |\alpha|^2,\; P(1) = |\beta|^2\)<br>Bloch sphere: tilt \(\theta\) from the north pole gives "
    r"\(P(1) = \sin^2(\theta/2)\); the gate \(R_Y(\theta)\) does exactly this tilt.",
    "The animation below (from the lecture) tilts the state from |0⟩ at the north pole to |1⟩ at the south. Explorer "
    "<a href=\"#c-bloch\">C1</a> lets you move it yourself and sample shots. Notebook 1, sections 1–2, builds it in NumPy.") + r'''
<div class="grid2">
<div>
<figure class="gif"><img src="assets/fig/s1_bloch_ry.gif" alt="Bloch sphere: the state vector rotates from |0> to |1> under RY(theta)" loading="lazy">
<figcaption>The speaker's animation (L1 lecture): \(R_Y(\theta)\) rotates the state from \(|0\rangle\) to \(|1\rangle\); \(P(1)=\sin^2(\theta/2)\).</figcaption></figure>
</div>
<div>
<table class="plain wide num"><thead><tr><th>State</th><th>\(\alpha\)</th><th>\(\beta\)</th><th>P(1)</th></tr></thead><tbody>
<tr><td>\(|0\rangle\) (north pole)</td><td>1</td><td>0</td><td>0</td></tr>
<tr><td>\(R_Y(66.4^\circ)|0\rangle\)</td><td>\(\sqrt{0.7}\)</td><td>\(\sqrt{0.3}\)</td><td>0.3</td></tr>
<tr><td>\(H|0\rangle\) (equator)</td><td>\(1/\sqrt2\)</td><td>\(1/\sqrt2\)</td><td>0.5</td></tr>
<tr><td>\(H|1\rangle\) (equator, opposite side)</td><td>\(1/\sqrt2\)</td><td>\(-1/\sqrt2\)</td><td>0.5</td></tr>
<tr><td>\(|1\rangle\) (south pole)</td><td>0</td><td>1</td><td>1</td></tr>
</tbody></table>
<p class="small">The last two equator states give the same odds and differ only in a sign (the <b>phase</b>, the longitude on the
sphere). A single measurement cannot tell them apart; interference can (A4). Notebook 1 checks the formula: simulated P(1) and
\(\sin^2(\theta/2)\) agree to [[ry_max_diff]], and \(\theta = \) [[theta_p03_deg]]° gives P(1) = 0.3.</p>
</div></div>
<div class="grid2">
''' + myth("A qubit stores infinitely many bits because α and β can be any numbers.",
           "One measurement gives one bit and destroys the superposition. Holevo's bound says n qubits can deliver at most n classical bits of readable information.") + \
    myth("A qubit is just a coin nobody has looked at yet.",
         "A covered coin has unknown but fixed odds. Amplitudes can be negative or complex and can cancel (A4); no hidden coin does that.") + r'''
</div>
</section>

<section id="t-measure">
<h2>A2 · Measurement is sampling <span class="hi" lang="hi">मापन = प्रतिचयन</span></h2>
<p>A monsoon forecaster who says &ldquo;30 % chance of rain&rdquo; is not wrong when it rains; one day cannot test a
probability. The same holds for a qubit. Each run of a circuit that ends with a <b>measurement</b> ⟪(मापन)⟫ is one <b>shot</b>
⟪(शॉट)⟫ and gives one random 0 or 1. To learn the probability you repeat the circuit many times and count: this is
<b>sampling</b> ⟪(प्रतिचयन)⟫, exactly like a crop survey estimating the share of farms that grow tur.</p>
''' + lenses(
    "Shots are your sample size. A quantum result is never a single exact number from hardware: it is an estimate with an error bar. "
    "Quadruple the shots to halve the error. On real machines shots cost time and money, so every paper must report them.",
    r"Each shot is a Bernoulli trial with success probability \(p\). After \(n\) shots with \(k\) ones, "
    r"\(\hat p = k/n\) and \(\mathrm{SE}(\hat p) = \sqrt{p(1-p)/n}\). Many models read "
    r"\(\langle Z\rangle = P(0) - P(1) = 1 - 2p\), estimated the same way.",
    r"The chart shows the spread of 40 repeated estimates of \(p = 0.3\) at each shot budget: the speaker's Qiskit run, our NumPy "
    "simulator from Notebook 1 and the formula. Explorer <a href=\"#c-bloch\">C1</a> lets you draw shots yourself.") + r'''
<div class="grid2">
<div id="th-shots" class="plot short"></div>
<div>
<table class="plain wide num"><thead><tr><th>shots n</th><th>SD, speaker (Qiskit)</th><th>SD, ours (NumPy)</th><th>\(\sqrt{p(1-p)/n}\)</th></tr></thead><tbody>
''' + "".join(f"<tr><td>{n:,}</td><td>{SPK_SD[n]:.4f}</td><td>{r['sd_ours']:.4f}</td><td>{SPK_TH[n]:.4f}</td></tr>"
              for r in DATA["shots"] for n in [int(r["shots"])] if n in (10, 100, 1000, 10000)) + r'''
</tbody></table>
<div class="box stat"><div class="box-title">Real numbers</div>The speaker set \(R_Y\) so that \(p = 0.30\); after 2000 shots the
estimate was <b>''' + f"{LEC['anim_shots_final_estimate']:.4f}" + r'''</b>, about half a standard error (''' + f"{math.sqrt(0.21 / 2000):.3f}" + r''') from the truth: exactly what
sampling predicts. For an SE of 0.01 at \(p \approx 0.5\) you need \(0.25/0.01^2 = 2500\) shots.</div>
</div></div>
<div class="grid2">
''' + myth("Measuring a qubit just reads off a value it already had.",
           "Before measurement there is no hidden 0 or 1, only amplitudes. The outcome is random, and the measurement destroys the superposition: to sample again, prepare and run the circuit again.") + \
    myth("A quantum computer gives one exact answer.",
         "It gives samples. Every reported quantum result is an estimate whose error depends on the number of shots, plus hardware noise.") + r'''
</div>
''' + F("shot", "The life of one shot: prepare, apply gates, measure, count, estimate") + r'''
</section>

<section id="t-gates">
<h2>A3 · Gates are matrices <span class="hi" lang="hi">क्वांटम गेट / परिपथ</span></h2>
<p>A <b>quantum gate</b> changes the amplitudes; a <b>circuit</b> ⟪(परिपथ)⟫ is a fixed sequence of gates. Mathematically a gate is a
small matrix that keeps the total probability equal to 1 (a <i>unitary</i>, \(U^\dagger U = I\)), and running a circuit is
multiplying matrices. On the Bloch sphere every one-qubit gate is a rotation. That is the whole machinery: Notebook 1 builds it
in 30 lines.</p>
<table class="plain wide gates"><thead><tr><th>Gate</th><th>Matrix</th><th>What it does</th></tr></thead><tbody>
<tr><td><b>X</b> (NOT)</td><td>\(\begin{pmatrix}0&1\\1&0\end{pmatrix}\)</td><td>swaps the amplitudes of 0 and 1: \(X|0\rangle = |1\rangle\)</td></tr>
<tr><td><b>H</b> (Hadamard)</td><td>\(\tfrac{1}{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix}\)</td><td>\(|0\rangle \to (|0\rangle+|1\rangle)/\sqrt2\), \(|1\rangle \to (|0\rangle-|1\rangle)/\sqrt2\): an equal superposition ⟪(अध्यारोपण)⟫</td></tr>
<tr><td><b>R<sub>Y</sub>(θ)</b></td><td>\(\begin{pmatrix}\cos\frac\theta2&-\sin\frac\theta2\\ \sin\frac\theta2&\cos\frac\theta2\end{pmatrix}\)</td><td>tilts the state by θ towards |1⟩: \(P(1)=\sin^2(\theta/2)\). Used to <b>encode</b> data and as a trainable gate</td></tr>
<tr><td><b>R<sub>Z</sub>(φ)</b></td><td>\(\begin{pmatrix}e^{-i\varphi/2}&0\\0&e^{i\varphi/2}\end{pmatrix}\)</td><td>turns the state about the vertical axis: changes the phase, not the probabilities</td></tr>
<tr><td><b>CNOT</b></td><td>\(\begin{pmatrix}1&0&0&0\\0&1&0&0\\0&0&0&1\\0&0&1&0\end{pmatrix}\)</td><td>two qubits: flips the second (target) when the first (control) is 1: \(|10\rangle \leftrightarrow |11\rangle\)</td></tr>
</tbody></table>
<div class="grid2">
<div class="box key"><div class="box-title">Two qubits: the Kronecker product</div>Two qubits have four amplitudes (00, 01, 10, 11).
Two separate qubits combine by the Kronecker product, \(|a\rangle \otimes |b\rangle\) (<code>np.kron(a, b)</code>), and a gate on the first
qubit alone is \(U \otimes I\). In this course qubit 0 is the <b>left</b> bit; Qiskit numbers qubits from the right, so its bit
strings read the other way round.</div>
''' + myth("RZ does nothing because the probabilities do not change.",
           r"It changes the phase. In Notebook 1, \(R_Z(\pi)\) leaves the 50:50 odds of \(H|0\rangle\) untouched, but after a second H the qubit reads 1 with probability [[phase_p1]] instead of 0.") + r'''
</div>
<p>Try it: explorer <a href="#c-circuit">C2</a> is a two-qubit circuit builder that shows every amplitude and probability exactly.</p>
</section>

<section id="t-interf">
<h2>A4 · Interference is the real engine <span class="hi" lang="hi">व्यतिकरण</span></h2>
<p>Noise-cancelling headphones play a second sound wave that is the mirror image of the noise, and the two cancel. Amplitudes
can do the same, because they can be negative. Probabilities cannot: they are never negative, so they only add.</p>
''' + lenses(
    "Apply H twice to |0⟩. If H were a coin toss you would expect 50:50. You get 0 every time: the two routes to 1 cancel. "
    "Quantum algorithms are designed so that routes to wrong answers cancel and routes to right answers reinforce.",
    r"\(HH|0\rangle = H\tfrac{1}{\sqrt2}(|0\rangle+|1\rangle) = \tfrac12\big[(|0\rangle+|1\rangle)+(|0\rangle-|1\rangle)\big] = |0\rangle\)"
    r"<br>The routes to \(|1\rangle\) carry \(+\tfrac12\) and \(-\tfrac12\). As matrices: \(HH = I\).",
    "Notebook 1, section 4: the two routes carry [[route0]] and [[route1]], and <b>[[hh0]] of 1000 shots</b> read 0 (the speaker's "
    "Qiskit run: " + str(SPK_C3["H-H"].get("0", 0)) + " of 1000). With one H only: [[h0]] zeros and [[h1]] ones.") + r'''
<div class="grid2">
''' + myth("A quantum computer tries all the answers in parallel and picks the best one.",
           "Measurement returns <b>one</b> random outcome, so a superposition of all answers is useless by itself. An algorithm helps only if it arranges interference so that wrong answers cancel before you measure. Few problems allow such a design, which is why only some problems get a speed-up (Aaronson 2015).") + r'''
<div class="box key"><div class="box-title">Fact <span class="hi" lang="hi">(तथ्य)</span></div>Interference needs the phase (A1,
A3). That is also why noise is so damaging: the environment scrambles phases first, and with them the cancellations an
algorithm depends on (A6).</div>
</div>
</section>

<section id="t-entangle">
<h2>A5 · Entanglement and the Bell state <span class="hi" lang="hi">क्वांटम उलझाव</span></h2>
<p>Put H on the first qubit of |00⟩ and then a CNOT. The pair ends in the <b>Bell state</b>. Each qubit alone behaves like a
fair coin, yet the two always agree. Einstein, Podolsky and Rosen (1935) used such correlations to argue that quantum theory
was incomplete; Bell (1964) showed they cannot be explained by hidden local values, and experiments from Aspect (1982) onward
confirmed it (Nobel Prize in Physics 2022 to Aspect, Clauser and Zeilinger).</p>
''' + lenses(
    "Entangled qubits share one state: you cannot describe qubit A on its own and qubit B on its own. Their outcomes are linked "
    "although each looks random alone.",
    r"\((H\otimes I)|00\rangle = \tfrac{1}{\sqrt2}(|00\rangle+|10\rangle) \xrightarrow{\text{CNOT}} \tfrac{1}{\sqrt2}(|00\rangle+|11\rangle)\)"
    r"<br>Test: write the 4 amplitudes as a 2 × 2 table. A product state \(|a\rangle\otimes|b\rangle\) has one non-zero singular value; "
    r"the Bell state has two, both \(1/\sqrt2\).",
    "Notebook 1, section 5: 1000 shots gave <b>[[bell00]] × 00 and [[bell11]] × 11</b>, never 01 or 10 (speaker's Qiskit run: "
    + str(SPK_C3["Bell"].get("00", 0)) + " and " + str(SPK_C3["Bell"].get("11", 0)) + "). Singular values: [[bell_schmidt]].") + r'''
<div class="grid2">
''' + myth("Entanglement sends signals faster than light.",
           "Each side alone sees a random 0 or 1. The agreement appears only when the two lists are compared, and comparing needs ordinary communication.") + \
    myth("Entanglement is what makes every quantum model powerful.",
         "It is necessary for a quantum computer to be hard to simulate, but not sufficient, and not always useful. In Notebook 2, adding the CNOTs to our classifier changed its mean accuracy by [[ent_diff]] ([[noent_mean]] without, [[vqc_mean]] with).") + r'''
</div>
</section>

<section id="t-hardware">
<h2>A6 · Memory, hardware and noise <span class="hi" lang="hi">आज का क्वांटम हार्डवेयर</span></h2>
<p>Why not just simulate quantum computers on ordinary ones, as we do in this course? Because a state of n qubits needs
\(2^n\) complex amplitudes, 16 bytes each, and every qubit <b>doubles</b> the memory.</p>
<div class="grid2">
<div>
<table class="plain wide num"><thead><tr><th>qubits</th><th>memory for the state vector (\(16 \times 2^n\) bytes)</th></tr></thead><tbody>
''' + "".join(f"<tr><td>{n}</td><td>{human(MEM[n])}{note}</td></tr>" for n, note in
              [(10, ""), (20, ""), (30, " (a workstation)"), (40, " (a supercomputer)"), (50, " (beyond any machine)")]) + r'''
</tbody></table>
<p class="small">Notebook 1 measured NumPy state vectors up to 20 qubits: exactly \(16 \times 2^n\) bytes. Our hands-on circuits have
4 and 6 qubits, so a laptop or a browser simulates them exactly. Some larger circuits with special structure can still be simulated
with tensor networks, which is why claims of quantum advantage are often challenged by better classical simulations.</p>
</div>
<div>
<table class="plain wide"><thead><tr><th>Technology</th><th>The qubit is …</th><th>Notes</th></tr></thead><tbody>
<tr><td>Superconducting</td><td>a tiny circuit at about 10 mK</td><td>fast gates; IBM, Google, QpiAI-Indus (India, 25 qubits, 2025)</td></tr>
<tr><td>Trapped ions</td><td>single charged atoms held by fields</td><td>very accurate gates; slower</td></tr>
<tr><td>Neutral atoms</td><td>atoms held by laser &ldquo;tweezers&rdquo;</td><td>large arrays; rapid progress</td></tr>
<tr><td>Photonic</td><td>particles of light</td><td>room-temperature parts; a platform named in India's National Quantum Mission</td></tr>
<tr><td>Quantum annealers</td><td>special-purpose Ising machines</td><td>optimisation (QUBO) only; not universal</td></tr>
</tbody></table>
</div></div>
<div class="grid2">
<div class="box stat"><div class="box-title">NISQ: noisy, intermediate-scale <span class="hi" lang="hi">रव-युक्त युग</span></div>
Every machine available today is <b>NISQ</b> (Preskill 2018): tens to a few thousand qubits without full error correction.
<b>Noise</b> ⟪(रव)⟫ and <b>decoherence</b> ⟪(विसंबद्धता)⟫ leak the quantum information away within microseconds to milliseconds.
QpiAI-Indus was reported in April 2025 with \(T_1 \approx 30\,\mu\)s, \(T_2 \approx 25\,\mu\)s and two-qubit gate fidelity about 96 %.
A back-of-envelope estimate with independent errors: 50 two-qubit gates leave \(0.96^{50} \approx\) <b>''' + f"{FID['0.96']:.2f}" + r'''</b> of the
signal; at 99 % fidelity ''' + f"{FID['0.99']:.2f}" + r''', at 99.9 % ''' + f"{FID['0.999']:.2f}" + r'''. Each extra &ldquo;9&rdquo; of fidelity changes
which circuits are possible.</div>
<div class="box key"><div class="box-title">Error correction crosses the threshold <span class="hi" lang="hi">त्रुटि सुधार</span></div>
Error correction spreads one <b>logical</b> qubit over many physical qubits and keeps checking parities. It helps only below a
threshold error rate. Google's Willow chip (Nature 2025) showed it: each step up in surface-code size cut the logical error by
about 2.1×, reaching 0.143 % per cycle with 101 qubits. Useful chemistry or code-breaking still needs hundreds to thousands of
logical qubits, far more physical qubits than exist today.</div>
</div>
''' + myth("More qubits means a more powerful computer.", "Only if the qubits are good enough. 1000 noisy qubits that lose their state before a deep circuit finishes can do less than 50 excellent ones. Quality (fidelity, coherence, connectivity) matters as much as the count.") + r'''
</section>

<section id="t-qml">
<h2>A7 · What &ldquo;quantum machine learning&rdquo; means, and getting data in <span class="hi" lang="hi">विशेषता कूटन</span></h2>
<p>Two questions define four meanings: is the <b>data</b> classical or quantum, and is the <b>algorithm</b> classical or quantum?</p>
<table class="plain wide"><thead><tr><th></th><th>classical algorithm</th><th>quantum algorithm</th></tr></thead><tbody>
<tr><th>classical data</th><td><b>CC</b>: ordinary machine learning (a random forest on weather data)</td><td><b>CQ</b>: our data (weather, soil, images) processed by a quantum circuit. What almost every agriculture and climate QML paper does, and what Notebook 2 does</td></tr>
<tr><th>quantum data</th><td><b>QC</b>: classical ML used to calibrate and control quantum hardware</td><td><b>QQ</b>: learning directly from quantum sensors or experiments. The strongest theoretical case for advantage, because the data never has to be loaded in</td></tr>
</tbody></table>
<p>For CQ, step 1 of every model is <b>feature encoding</b> ⟪(विशेषता कूटन)⟫: turning numbers into rotations.</p>
<table class="plain wide"><thead><tr><th>Encoding</th><th>How</th><th>Qubits for d features</th><th>Catch</th></tr></thead><tbody>
<tr><td><b>Angle</b></td><td>scale feature \(x_k\) to \([0, \pi]\); apply \(R_Y(x_k)\) to qubit k. Then \(\langle Z_k\rangle = \cos x_k\)</td><td>d</td><td>simple; one qubit per feature (Notebook 2)</td></tr>
<tr><td><b>Amplitude</b></td><td>the d values (normalised) become the \(2^n\) amplitudes</td><td>\(\log_2 d\)</td><td>preparing the state generally needs about d gates, which can cancel any speed-up</td></tr>
<tr><td><b>IQP / ZZ map</b></td><td>angles plus phases from products \(x_j x_k\)</td><td>d</td><td>richer; used in quantum kernels (A9)</td></tr>
</tbody></table>
<div class="grid2">
<div class="box warn"><div class="box-title">The data-loading bottleneck</div>Many headline quantum speed-ups assume the data already
sits in a quantum memory (QRAM), which does not exist at scale. For real farm and climate data, <b>loading it in and reading results
out</b> can cost as much as the whole classical computation (Aaronson 2015; Tennie et al. 2023). Scale the features on the
training rows only, or test information leaks into training.</div>
<div class="box key"><div class="box-title">Numbers to remember</div>1024 features: 1024 qubits with angle encoding, 10 qubits with
amplitude encoding (\(2^{10} = 1024\)), but then about 1024 gates just to load one sample.</div>
</div>
</section>

<section id="t-vqc">
<h2>A8 · The variational classifier and the parameter-shift rule <span class="hi" lang="hi">परिवर्तनशील परिपथ</span></h2>
<p>A soil-and-weather record of a field goes in; &ldquo;rice&rdquo; or &ldquo;jute&rdquo; comes out. A <b>variational quantum
classifier</b> (VQC) ⟪(वर्गीकारक)⟫ does this with a circuit whose rotation angles are learned, like the weights of a neural network.
It is <b>hybrid</b> ⟪(संकर क्वांटम-शास्त्रीय)⟫: the quantum chip only prepares and measures states; an ordinary computer computes the
loss and updates the angles.</p>
''' + lenses(
    "Encode the four field numbers as four tilts, apply layers of adjustable rotations and CNOTs, measure, and read the average "
    "⟨Z⟩ as a score between −1 (jute) and +1 (rice). Adjust the angles a little at a time to reduce the error, like tuning a radio.",
    r"\[\hat y(x) = \tfrac14\sum_{k=1}^{4}\langle Z_k\rangle + b\]"
    r"with \(\langle Z_k\rangle\) measured on \(U(\theta)\,S(x)|0000\rangle\); loss \(L = \mathrm{mean}\,(\hat y - y)^2\)."
    r"<br><b>Parameter shift:</b>\[\frac{\partial \hat y}{\partial\theta_j} = \frac{\hat y(\theta_j + \frac{\pi}{2}) - \hat y(\theta_j - \frac{\pi}{2})}{2}\]"
    r"Check with \(f = \cos\theta\): \([\cos(\theta+\frac\pi2) - \cos(\theta-\frac\pi2)]/2 = -\sin\theta\). Exact, and it needs only circuit runs.",
    r"Notebook 2 builds this with 2 layers of \(R_Z\), \(R_Y\) and a CNOT ring: 16 angles + 1 bias = <b>[[n_params]] parameters</b> "
    "(Hands-on B's PennyLane circuit: 25). Parameter shift = finite difference to [[ps_fd_diff]]; one gradient for one field costs "
    "[[n_runs]] circuit runs.") + r'''
''' + F("hybrid", "The hybrid training loop of a variational quantum classifier") + r'''
<div class="grid2">
<div id="th-compare" class="plot short"></div>
<div>
<div class="box stat"><div class="box-title">Real numbers: rice or jute, 5 splits, mean ± SD <span class="hi" lang="hi">धान या पटसन?</span></div>
Same 200 rows, same 5 splits (80 train / 120 test), same 4 features. <b>Hands-on B (PennyLane):</b> random forest ''' +
    f"{HBS['Random forest']['mean']:.3f}, RBF-SVM {HBS['SVM (RBF kernel)']['mean']:.3f}, VQC {HBS['VQC (4 qubits, 2 layers)']['mean']:.3f} ± "
    f"{HBS['VQC (4 qubits, 2 layers)']['sd']:.3f}, VQC without entanglement {HBS['VQC without entanglement']['mean']:.3f}, quantum-kernel SVM "
    f"{HBS['Quantum-kernel SVM']['mean']:.3f}." + r''' <b>This page's NumPy VQC (Notebook 2):</b> [[vqc_mean]] ± [[vqc_sd]], without
CNOTs [[noent_mean]] ± [[noent_sd]]; the classical baselines reproduce Hands-on B exactly. The classical models lead; removing
entanglement changes little.</div>
''' + myth("A quantum neural network learns faster or better because it is quantum.",
           "Our VQC is a smooth function of sines and cosines of the inputs with [[n_params]] parameters. On this task it trails a random forest by [[gap_rf]] accuracy points. Being quantum is not an advantage by itself; it has to be shown against tuned classical baselines.") + r'''
</div></div>
</section>

<section id="t-kernel">
<h2>A9 · Quantum kernels: qubits as a similarity meter <span class="hi" lang="hi">कर्नेल</span></h2>
<p>An agronomist comparing two fields asks: how alike are they? A support vector machine needs nothing else: only a similarity
number for every pair of samples, the <b>kernel</b> ⟪(कर्नेल)⟫. A quantum kernel uses the circuit only to measure that similarity,
and an ordinary SVM does the rest.</p>
''' + lenses(
    "Encode field x, then run the encoding of field x′ backwards, and count how often all qubits read 0. Identical fields give 1; "
    "very different fields give nearly 0.",
    r"\(k(x, x') = |\langle\phi(x')|\phi(x)\rangle|^2 = P(0000 \text{ after } U^\dagger(x')\,U(x))\)"
    r"<br>The kernel matrix is symmetric with 1 on the diagonal; 80 training fields need \(80 \times 79/2 = 3160\) circuits.",
    "Hands-on B's 80 × 80 IQP kernel: mean similarity rice–rice " + f"{HB_KM['rice_rice']:.2f}, jute–jute {HB_KM['jute_jute']:.2f}, "
    f"rice–jute {HB_KM['rice_jute']:.2f}" + ". Fields of the same crop look more alike; the SVM on this kernel reached "
    + f"{HBS['Quantum-kernel SVM']['mean']:.3f} ± {HBS['Quantum-kernel SVM']['sd']:.3f}" + " over 5 splits, below the classical RBF-SVM.") + r'''
''' + F("qkernel", "The quantum-kernel SVM pipeline") + r'''
<div class="grid2">
<div class="box key"><div class="box-title">Theory</div>Supervised quantum models are kernel methods in disguise (Schuld 2021).
Havlíček et al. (2019) proposed that an advantage needs a feature map that is both hard to simulate classically and well suited to
the data; the second condition is rarely shown.</div>
''' + myth("A kernel from a quantum computer must be better than a classical one.",
           "It is just another similarity measure. If it does not match how the classes differ, a classical RBF kernel wins, as on rice and jute. And for large data the number of circuits grows with the square of the number of samples.") + r'''
</div>
</section>

<section id="t-hype">
<h2>A10 · Barren plateaus, and a hype check <span class="hi" lang="hi">बंजर पठार · प्रचार बनाम वास्तविकता</span></h2>
<p>Training rolls a ball downhill on the loss landscape. A <b>barren plateau</b> ⟪(बंजर पठार)⟫ is a vast, almost flat plain: the
slope is tiny almost everywhere, so the optimiser has no direction. McClean et al. (2018) proved that this happens for large random
circuits: the variance of the gradient shrinks exponentially with the number of qubits.</p>
<div class="grid2">
<div>
<table class="plain wide num"><thead><tr><th>qubits</th><th>gradient variance, speaker (PennyLane)</th><th>ours (NumPy, Notebook 2)</th></tr></thead><tbody>
''' + "".join(f"<tr><td>{int(r['qubits'])}</td><td>{SPK_BP[int(r['qubits'])]:.2g}</td><td>{r['variance (ours, NumPy)']:.2g}</td></tr>"
              for r in DATA["bp"]) + r'''
</tbody></table>
<p class="small">Random circuits: \(R_Y(\pi/4)\) on every qubit, then 10 layers of a random \(R_X\), \(R_Y\) or \(R_Z\) per qubit and
a CZ ladder; global cost \(\langle Z\otimes\cdots\otimes Z\rangle\); 100 random circuits per size. The variance shrinks about
<b>''' + f"{BP_FACTOR_SPK:.1f}" + r'''× per extra qubit</b> in the speaker's run ([[bp_factor]]× in ours). At 10 qubits the gradient's
SD is about \(\sqrt{0.00025} \approx 0.016\); shot noise is \(\approx 1/\sqrt{\text{shots}}\), so thousands of shots are needed per
gradient, and at 50 qubits it is hopeless. Explorer <a href="#c-barren">C4</a> extends the trend.</p>
</div>
<div>
<div class="box warn"><div class="box-title">Five reasons for caution <span class="hi" lang="hi">पाँच सावधानियाँ</span></div><ol>
<li><b>Data loading</b> can erase the speed-up (A7).</li>
<li><b>Barren plateaus</b>: large random circuits cannot be trained.</li>
<li><b>Trainable often means simulable</b>: the structure that avoids barren plateaus often lets a classical computer simulate the circuit (Cerezo et al. 2025).</li>
<li><b>Dequantisation</b>: a celebrated quantum speed-up for recommendation systems was matched by a classical algorithm (Tang 2019).</li>
<li><b>Benchmarks</b>: on many datasets, out-of-the-box classical models beat popular quantum classifiers, and removing entanglement often did not hurt (Bowles, Ahmed &amp; Schuld 2024).</li></ol></div>
</div></div>
<div class="grid2">
<div class="box key"><div class="box-title">A checklist for your next QML paper <span class="hi" lang="hi">शोध-पत्र जाँच-सूची</span></div><ol>
<li>Tuned classical baselines on the same features ⟪(आधार-रेखा)⟫.</li>
<li>Several splits or seeds; mean ± SD.</li>
<li>A statistical test (McNemar's test, paired tests over folds).</li>
<li>Shot budget; exact simulation, noisy simulation or hardware?</li>
<li>Ablations: no entanglement, fewer layers, a classical model of the same size.</li>
<li>Parameters and wall-clock time.</li>
<li>Code and data released.</li></ol>
Notebook 2 does points 1, 2, 4 and 5, and Exercises 3 and 4 do points 3 and 5.</div>
<div class="box stat"><div class="box-title">A statistician's rule</div>120 test fields at 90 % accuracy have
\(\mathrm{SE} = \sqrt{0.9 \times 0.1/120} \approx ''' + f"{SE120:.3f}" + r'''\). A &ldquo;2-point improvement&rdquo; on one split is inside the noise;
repeat the splits and test the difference. <b>Quantum advantage</b> ⟪(क्वांटम लाभ)⟫ is a claim about a whole problem class,
not a lucky split.</div>
</div>
''' + myth("QML is useless.", "That is the opposite overclaim. The credible near-term niches are optimisation (QUBO, Hands-on A), learning from quantum data (QQ, case study 2), few-label problems, and preparing for fault-tolerant chemistry (Hands-on C). The honest position: promising in places, not shown on ordinary tabular farm data.") + r'''
</section>
</div>
''')

PLAN = T(r'''
<div class="grid2">
<table class="plain plan"><thead><tr><th>Minutes</th><th>Activity</th></tr></thead><tbody>
<tr><td colspan="2"><b>Theory (Part A) · 45 min</b></td></tr>
<tr><td>6</td><td>A1 bit and qubit, amplitudes, Bloch sphere; C1 explorer: move θ, watch P(1) = sin²(θ/2)</td></tr>
<tr><td>6</td><td>A2 measurement is sampling; shot-life flowchart (Play); the SE table; C1 shot sampler</td></tr>
<tr><td>4</td><td>A3 gates as matrices; C2 circuit builder: superposition preset</td></tr>
<tr><td>5</td><td>A4 interference, H·H = I on the board; the &ldquo;all answers in parallel&rdquo; myth; C2 interference and phase presets</td></tr>
<tr><td>4</td><td>A5 entanglement, Bell state; C2 Bell preset</td></tr>
<tr><td>5</td><td>A6 memory 16·2ⁿ, hardware, NISQ, 0.96⁵⁰, error correction</td></tr>
<tr><td>4</td><td>A7 four meanings of QML; angle, amplitude and IQP encoding; data-loading bottleneck</td></tr>
<tr><td>6</td><td>A8 the VQC and the parameter-shift rule; hybrid-loop flowchart</td></tr>
<tr><td>2</td><td>A9 quantum kernels; kernel flowchart</td></tr>
<tr><td>3</td><td>A10 barren plateaus (C4), five reasons for caution, the checklist</td></tr>
<tr><td colspan="2"><b>Practical (Part B) · 65 min</b></td></tr>
<tr><td>3</td><td>Start Python in the browser (or open Colab)</td></tr>
<tr><td>25</td><td>Notebook 1: kets, gates, measurement, H·H, Bell state (Exercises 1–2), shot noise (Exercise 3), memory</td></tr>
<tr><td>12</td><td>Notebook 2, sections 1–6: data, splits, the batched simulator, the VQC, parameter shift vs finite difference, training</td></tr>
<tr><td>10</td><td>Notebook 2, sections 7–9: five splits against three classical baselines, ablation without CNOTs, decision map (C3)</td></tr>
<tr><td>10</td><td>Notebook 2, section 10 and Exercises 1–3: barren plateau, shots, restarts, McNemar's test</td></tr>
<tr><td>5</td><td>Decision and limitations; quiz</td></tr>
<tr><td colspan="2"><b>Total · 110 min</b> (Notebook 2's Exercise 4 and Notebook 1's Exercise 4 are home reading)</td></tr>
</tbody></table>
<div>
<div class="box key"><div class="box-title">Learning outcomes</div><ol class="outcomes">
<li>Describe a qubit by its amplitudes, place simple states on the Bloch sphere, and compute P(1) = sin²(θ/2) for R<sub>Y</sub>(θ).</li>
<li>Treat measurement as sampling: estimate a probability from shots and give its standard error √(p(1−p)/n).</li>
<li>Write X, H, R<sub>Y</sub>, R<sub>Z</sub> and CNOT as matrices, apply them with NumPy, and combine qubits with the Kronecker product.</li>
<li>Explain interference (H·H = I) and entanglement (the Bell state) from the amplitudes, and correct the &ldquo;all answers in parallel&rdquo; myth.</li>
<li>Explain why memory grows as 16·2ⁿ bytes and what NISQ noise means for circuit depth.</li>
<li>Build angle encoding, a variational classifier and the parameter-shift rule from scratch, and train it with a hybrid loop.</li>
<li>Benchmark a quantum model honestly (baselines, repeated splits, mean ± SD, ablation) and state its limitations.</li></ol></div>
<div class="box teach"><div class="box-title">🎓 How to run this session</div>
Project the page. In Part A press <b>Play</b> on each flowchart while you talk, and use the Part C explorers where the plan says
(they need no Python). During A8 ask participants to press <b>Start Python now</b> so Python is ready for the practical, or to open the
notebooks in Colab. Run Notebook 1 cell by cell with the room; before the H·H cell, ask everyone to predict the counts. In Notebook 2,
stop before the five-split table and ask for a vote: will the quantum model beat the random forest? If time is short, skip the barren-plateau
section (the C4 explorer shows it) and the exercises marked as home reading.</div>
<div class="box stat"><div class="box-title">Before the class</div>Open the page once on the projector computer with internet: Python
(Pyodide) and KaTeX load from a CDN and the browser caches them. In the browser, Notebook 2 trains 10 classifiers and runs the
barren-plateau experiment in well under a minute; starting Python takes another 20–60 s the first time.</div>
</div></div>
''')

EXTRA_TITLE = "Interactive explorers"
EXTRA_TOC = [("c-bloch", "C1 · Bloch sphere and shots"), ("c-circuit", "C2 · Two-qubit circuit builder"),
             ("c-map", "C3 · What the VQC learned"), ("c-barren", "C4 · Barren plateau")]
EXTRA = T(r'''
<section class="part s1" id="explorer"><div class="part-head"><span class="tag">Part C</span><h1>Interactive explorers</h1></div>
<p class="part-sub">These run in your browser without Python. C1 and C2 compute the quantum states exactly in JavaScript (the page
test checks them against NumPy). C3 and C4 show results computed in Python by the executed Notebook 2 and the speaker's runs.</p>

<h2 id="c-bloch">C1 · The Bloch sphere, R<sub>Y</sub>(θ), R<sub>Z</sub>(φ) and shots</h2>
<p>Move θ to tilt the state from |0⟩ (north pole) to |1⟩ (south pole) and φ to turn it about the vertical axis. The readout gives the
amplitudes and P(1) = sin²(θ/2); φ changes the amplitudes' phase but never the probabilities. Then draw shots: every press samples
n new shots, adds the estimate to the chart, and the band shows p ± 1.96·√(p(1−p)/n).</p>
<div class="bloch-wrap">
<div><svg id="bl-svg" viewBox="0 0 340 340" role="img" aria-label="Bloch sphere"></svg></div>
<div>
<div class="controls"><label class="grow">θ <input id="bl-theta" type="range" min="0" max="180" step="0.5" value="66.4"> <span id="bl-theta-v"></span>°</label>
<label class="grow">φ <input id="bl-phi" type="range" min="0" max="360" step="1" value="0"> <span id="bl-phi-v"></span>°</label></div>
<div class="readout" id="bl-read"></div>
<div class="controls"><label>shots per press <select id="bl-n"><option>10</option><option>30</option><option selected>100</option><option>1000</option><option>10000</option></select></label>
<button class="btn" id="bl-sample" type="button">Draw shots</button><button class="btn ghost" id="bl-clear" type="button">Clear</button></div>
<p class="stats" id="bl-stats"></p>
</div></div>
<div class="grid2"><div id="c1a" class="plot short"></div><div id="c1b" class="plot short"></div></div>

<h2 id="c-circuit">C2 · Two-qubit circuit builder</h2>
<p>Choose up to six gates (qubit 0 is the <b>top</b> wire and the <b>left</b> bit of every label). The amplitudes and probabilities are
computed exactly. Try the presets: superposition, interference (H·H), a hidden phase (H, R<sub>Z</sub>(π), H), the Bell state, and the
other Bell state. Then draw 1000 shots.</p>
<div class="controls"><span>presets:</span>
<button class="btn ghost" type="button" data-preset="super">H</button><button class="btn ghost" type="button" data-preset="interf">H · H</button>
<button class="btn ghost" type="button" data-preset="phase">H · R<sub>Z</sub>(π) · H</button><button class="btn ghost" type="button" data-preset="bell">Bell: H · CNOT</button>
<button class="btn ghost" type="button" data-preset="bell2">H · X · CNOT</button><button class="btn ghost" type="button" data-preset="clear">clear</button></div>
<div class="cb-grid" id="cb-slots"></div>
<svg id="cb-svg" viewBox="0 0 900 150" role="img" aria-label="circuit diagram"></svg>
<div class="grid2">
<div><table class="plain amps" id="cb-amps"></table><p class="stats" id="cb-stats"></p>
<div class="controls"><button class="btn" id="cb-shots" type="button">Draw 1000 shots</button></div><p class="stats" id="cb-counts"></p></div>
<div id="c2" class="plot short"></div>
</div>

<h2 id="c-map">C3 · What the quantum classifier learned: a decision map</h2>
<p>The split-0 models of Notebook 2 over rainfall and humidity, with temperature fixed at [[map_temp]] °C and pH at [[map_ph]] (the
training medians). Colour is the model's output: positive (blue) = rice, negative (rust) = jute; the black line is the decision
boundary. Dots are the 120 test fields of split 0 (their own temperature and pH, so a few dots sit on the &ldquo;wrong&rdquo; side
for that reason). Switch the model to compare the smooth quantum boundary with the forest's steps.</p>
<div class="controls"><label>model <select id="map-model"><option value="vqc">VQC (NumPy, 4 qubits, split 0)</option><option value="rf">random forest: 2·P(rice) − 1</option></select></label>
<label><input type="checkbox" id="map-pts" checked> show test fields</label></div>
<div class="grid2"><div id="c3a" class="plot"></div><div id="c3b" class="plot"></div></div>
<p class="small">Right: test accuracy per split for every model (Notebook 2, section 7). The VQC's weak split shows how much a variational
circuit depends on where training starts (Exercise 2 of Notebook 2 tries restarts chosen by training loss).</p>

<h2 id="c-barren">C4 · Barren plateau: how fast the gradient vanishes</h2>
<p>Measured gradient variances (speaker: PennyLane; ours: the NumPy simulator of Notebook 2) and a straight-line fit on the log scale,
extended to more qubits. The second number is a rough shot budget: the shots needed for shot noise (about 1/√shots) to fall to the
gradient's typical size (its SD), that is about 1/variance.</p>
<div class="controls"><label class="grow">extend to n qubits <input id="bp-n" type="range" min="10" max="60" step="1" value="30"> <span id="bp-n-v"></span></label></div>
<p class="stats" id="bp-stats"></p>
<div id="c4" class="plot short"></div>
</section>
''')

DATA_FILES = ["Crop_recommendation.csv"]
PACKAGES = ["numpy", "pandas", "scikit-learn", "matplotlib"]
MICROPIP = []
SCRIPTS = ["s1_data.js", "s1_flows.js", "s1_explorer.js"]
GA = None
FILES_TABLE = [
    ("Crop_recommendation.csv", "Crop Recommendation dataset (Ingle 2020, Kaggle; public teaching data compiled from Indian agricultural "
                                "sources; 2200 rows, 22 crops × 100): N, P, K, temperature, humidity, ph, rainfall, label. Notebook 2 uses the "
                                "100 rice and 100 jute rows and four features, as Hands-on B. Not plot-level field data: do not use it for "
                                "agronomic recommendations."),
]
REFERENCES = '''
<li>Nielsen M.A., Chuang I.L. (2010) <em>Quantum Computation and Quantum Information</em>, 10th anniversary edition. Cambridge University Press.</li>
<li>Einstein A., Podolsky B., Rosen N. (1935) Can quantum-mechanical description of physical reality be considered complete? <em>Physical Review</em> 47: 777-780. Bell J.S. (1964) On the Einstein Podolsky Rosen paradox. <em>Physics</em> 1: 195-200.</li>
<li>Aaronson S. (2015) Read the fine print. <em>Nature Physics</em> 11: 291-293.</li>
<li>Preskill J. (2018) Quantum computing in the NISQ era and beyond. <em>Quantum</em> 2: 79.</li>
<li>Google Quantum AI and collaborators (2025) Quantum error correction below the surface code threshold. <em>Nature</em> 638: 920-926.</li>
<li>QpiAI (2025) QpiAI announces dawn of quantum era in India with 25 qubit quantum computer. Business Wire, 15 April 2025 (specifications as reported in April 2025 press coverage).</li>
<li>Biamonte J., Wittek P., Pancotti N., Rebentrost P., Wiebe N., Lloyd S. (2017) Quantum machine learning. <em>Nature</em> 549: 195-202.</li>
<li>Schuld M., Petruccione F. (2021) <em>Machine Learning with Quantum Computers</em>. Springer.</li>
<li>Cerezo M. et al. (2021) Variational quantum algorithms. <em>Nature Reviews Physics</em> 3: 625-644.</li>
<li>Mitarai K., Negoro M., Kitagawa M., Fujii K. (2018) Quantum circuit learning. <em>Physical Review A</em> 98: 032309.</li>
<li>Schuld M., Bergholm V., Gogolin C., Izaac J., Killoran N. (2019) Evaluating analytic gradients on quantum hardware. <em>Physical Review A</em> 99: 032331.</li>
<li>Havlíček V. et al. (2019) Supervised learning with quantum-enhanced feature spaces. <em>Nature</em> 567: 209-212.</li>
<li>Schuld M., Killoran N. (2019) Quantum machine learning in feature Hilbert spaces. <em>Physical Review Letters</em> 122: 040504. Schuld M. (2021) Supervised quantum machine learning models are kernel methods. arXiv:2101.11020.</li>
<li>McClean J.R., Boixo S., Smelyanskiy V.N., Babbush R., Neven H. (2018) Barren plateaus in quantum neural network training landscapes. <em>Nature Communications</em> 9: 4812.</li>
<li>Cerezo M. et al. (2025) Does provable absence of barren plateaus imply classical simulability? <em>Nature Communications</em> 16: 7907.</li>
<li>Tang E. (2019) A quantum-inspired classical algorithm for recommendation systems. <em>Proc. STOC 2019</em>, 217-228.</li>
<li>Bowles J., Ahmed S., Schuld M. (2024) Better than classical? The subtle art of benchmarking quantum machine learning models. arXiv:2403.07059.</li>
<li>Tennie F., Laizet S., Lloyd S., Magri L. (2023) Quantum computers for weather and climate prediction: the good, the bad, and the noisy. <em>Bulletin of the American Meteorological Society</em>.</li>
<li>Ingle A. (2020) Crop Recommendation Dataset. Kaggle (mirror: github.com/Gladiator07/Harvestify).</li>
<li>Speaker's material: L1 lecture deck and <code>lecture_results.json</code> (shot experiment, three circuits, barren-plateau variances, memory); Hands-on B <code>handsonB_results.json</code> (PennyLane VQC, quantum kernel, baselines).</li>
<li>Tools: NumPy, pandas, scikit-learn (Pedregosa F. et al. 2011, <em>Journal of Machine Learning Research</em> 12: 2825-2830), matplotlib; Qiskit (open source since 2017) for the check in Notebook 1; Pyodide (Python in the browser); Plotly.js; KaTeX.</li>
'''


def glance(keys):
    a, b = keys.get("1", {}), keys.get("2", {})
    if not a or not b:
        return ""
    return f'''<div class="glance">
 <div class="stat-tile"><div class="num">{b["vqc_mean"]} ± {b["vqc_sd"]}</div><div class="lbl">test accuracy of our 17-parameter NumPy quantum classifier, rice vs jute, 5 splits; random forest on the same splits: {b["rf_mean"]} ± {b["rf_sd"]}</div></div>
 <div class="stat-tile"><div class="num">{b["ent_diff"]}</div><div class="lbl">change in mean accuracy from adding the CNOTs (entanglement): {b["noent_mean"]} without, {b["vqc_mean"]} with</div></div>
 <div class="stat-tile"><div class="num">{b["ps_fd_diff"]}</div><div class="lbl">largest difference between parameter-shift and finite-difference gradients: the rule is exact</div></div>
 <div class="stat-tile"><div class="num">{a["hh0"]} / 1000</div><div class="lbl">shots of H·H that read 0 (interference); the Bell state gave {a["bell00"]} × 00 and {a["bell11"]} × 11, never 01 or 10</div></div>
 <div class="stat-tile"><div class="num">{b["bp_factor"]}× per qubit</div><div class="lbl">shrinking of the gradient variance in random circuits (barren plateau), our NumPy run; the speaker's PennyLane run: {BP_FACTOR_SPK:.1f}×</div></div>
 <div class="stat-tile"><div class="num">{a["mem50"]}</div><div class="lbl">memory to store the state of 50 qubits (16 · 2<sup>50</sup> bytes); 4 qubits need {16 * 2 ** 4} bytes</div></div>
</div>'''

