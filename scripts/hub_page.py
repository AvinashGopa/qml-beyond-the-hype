"""Landing page docs/index.html (built by: python common/sitebuild.py hub)."""
import html
import importlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "common"))
import shared as S  # noqa: E402
from sitebuild import COLAB, DOCS, PARTNER_LOGOS, ga_figure, page_shell  # noqa: E402

HI = '<span class="hi" lang="hi">{}</span>'

PAGES = [
    ("story", "story.html", "Start here", "The story: why quantum, why quantum machine learning, and what impact",
     "क्वांटम क्यों, क्वांटम मशीन लर्निंग क्यों, और इसका प्रभाव",
     "From Planck's quanta and Feynman's challenge to Shor, Grover and today's noisy machines; why machine learning met quantum "
     "computing; the reality check; and where the impact is real for chemistry, optimisation, sensing, security, agriculture "
     "and climate. It ends with an honest scoreboard of everything we tested. Three views throughout: <b>in plain words</b>, "
     "<b>the maths</b> and <b>see it</b>."),
    ("s1", "basics.html", "Session 1", "Building blocks: from qubits to a quantum classifier, from scratch",
     "मूल तत्व: क्यूबिट से क्वांटम वर्गीकारक तक",
     "Amplitudes, the Bloch sphere, measurement as sampling, gates, interference, entanglement, data encoding, variational "
     "circuits, the parameter-shift rule, quantum kernels and barren plateaus. You write a small quantum simulator and a "
     "4-qubit classifier in NumPy. All code runs in your browser."),
    ("s2", "handson.html", "Session 2", "Quantum ML in practice: optimise, classify, simulate",
     "व्यवहार में क्वांटम मशीन लर्निंग",
     "Three hands-ons in Google Colab: crop-to-plot allocation with QAOA (Qiskit, 6 qubits), a rice-vs-jute variational "
     "classifier and quantum kernel (PennyLane, 4 qubits), and the quantum chemistry of nitrogen fertiliser with VQE "
     "(H<sub>2</sub>, the N≡N bond, and why FeMoco must wait for fault tolerance)."),
    ("s3", "cases.html", "Case studies", "Beyond the hype, tested: four honest head-to-heads",
     "केस अध्ययन: प्रचार की कसौटी",
     "Quantum reservoir computing against ten models for Vidarbha evapotranspiration and ENSO; where quantum ML does win "
     "(an entangled quantum-sensor network, simulated) and a published satellite-image claim that did not reproduce; and a "
     "quantum convolutional network (QCNN) on crop and bean-disease images, which partly wins: it beats an equally small CNN on 5 of 6 tasks "
     "because it always trains, but loses to logistic regression and an ordinary CNN; and the same QCNN on potato field photos (Mendeley), "
     "with the same honest result. Plus theory notes on the hybrid loop, QUBO, QAOA, VQE and VQC."),
]

PLAN = [
    ("14:00–14:20", "The story", "Why quantum, why quantum machine learning, what impact (क्वांटम क्यों)", "story.html"),
    ("14:20–14:40", "Session 1 · Building blocks", "Qubit, measurement as sampling, interference, entanglement, encoding, variational circuits", "basics.html"),
    ("14:40–15:00", "Session 2 · QML in practice", "QAOA crop allocation, VQC rice vs jute, VQE fertiliser chemistry: what each found", "handson.html"),
    ("15:00–15:20", "Case studies", "Reservoir computing for ET0 and ENSO; where QML wins; QCNN on crop and potato-disease images", "cases.html"),
    ("15:20–15:30", "Take-home and quiz", "Five messages, research questions, questions from the floor", "quiz.html"),
]

GLOSSARY = [
    ("Quantum computing", "क्वांटम कंप्यूटिंग (क्वांटम संगणन)", "computing with qubits, whose states follow quantum rules"),
    ("Qubit", "क्यूबिट", "a two-level quantum system: the quantum bit"),
    ("Amplitude", "आयाम", "the complex weight of each outcome; its squared size is a probability"),
    ("Probability", "प्रायिकता", "how often an outcome appears over many shots"),
    ("Superposition", "अध्यारोपण", "a qubit holds a weighted mix of 0 and 1 until measured"),
    ("Measurement", "मापन", "reading a qubit gives 0 or 1 at random; it is a sample"),
    ("Sampling", "प्रतिचयन", "repeating a circuit many times (shots) to estimate probabilities"),
    ("Interference", "व्यतिकरण", "amplitudes add or cancel, steering towards good answers"),
    ("Entanglement", "क्वांटम उलझाव", "qubits whose outcomes are linked; not explainable bit by bit"),
    ("Quantum gate / circuit", "क्वांटम गेट / परिपथ", "rotations applied to qubits, in a fixed order"),
    ("Noise", "रव (शोर)", "small random errors added by every gate and by the environment"),
    ("Decoherence", "विसंबद्धता", "the environment slowly destroys quantum information"),
    ("Error correction", "त्रुटि सुधार", "protecting one logical qubit with many physical qubits"),
    ("Optimisation", "अनुकूलन", "finding the best choice among many"),
    ("Penalty", "दंड", "a cost added for breaking a rule, e.g. two crops on one plot"),
    ("Hamiltonian", "हैमिल्टनी", "the energy function whose lowest state is the answer"),
    ("Hybrid quantum-classical", "संकर क्वांटम-शास्त्रीय", "a quantum circuit evaluates, a normal computer trains"),
    ("Feature encoding", "विशेषता कूटन", "turning data values into qubit rotations"),
    ("Variational circuit", "परिवर्तनशील परिपथ", "a circuit with trainable angles: a quantum neural network"),
    ("Kernel", "कर्नेल", "a similarity measure between two data points"),
    ("Classifier", "वर्गीकारक", "a model that assigns a label (e.g. rice / jute)"),
    ("Baseline", "आधार-रेखा", "the tuned classical model any new method must beat"),
    ("Barren plateau", "बंजर पठार", "a flat training landscape where gradients vanish"),
    ("Quantum advantage", "क्वांटम लाभ", "a task a quantum computer does better than any classical method"),
    ("Remote sensing", "सुदूर संवेदन", "observing crops and land from satellites or drones"),
    ("Crop / yield / irrigation", "फसल / उपज / सिंचाई", "the farm words behind every example on this site"),
]

GAS = [
    ("QML_Roadmap.png", "Course roadmap: why quantum, why quantum machine learning, what we tested, and what the evidence says."),
    ("GA_Story_Why_Quantum.png", "The story: from Planck's quanta to quantum machine learning, and where the impact is real."),
    ("GA_Case_Studies_Scoreboard.png", "The scoreboard: every quantum-vs-classical test of this course in one picture."),
]

CSS = """<style>
.hi{font-family:"Kohinoor Devanagari","Noto Sans Devanagari","Nirmala UI","Mangal",sans-serif;color:#5a3d8a}
.hero .hi{color:#E9DDFB}
.hindi-title{font-size:21px;margin:-4px 0 10px;font-weight:600}
table.gloss td:nth-child(2){font-size:16px;white-space:nowrap}
</style>"""


def build():
    cards, rows = [], []
    for key, page, kicker, title, hindi, desc in PAGES:
        nbs = {}
        try:
            nbs = importlib.import_module(f"{key}_content").NOTEBOOKS
        except Exception:
            pass
        if not nbs:
            for f in sorted((ROOT / "notebooks").glob("*_STUDENT.ipynb")):
                stem = f.name[:-len("_STUDENT.ipynb")]
                if (key == "s2" and stem[:3] in ("HA_", "HB_", "HC_")) or (key == "s3" and (stem.startswith("CS") or stem.startswith("Notes_"))):
                    nbs[stem] = {"title": stem.replace("_", " "), "file": stem}
        n_nb = len(nbs)
        cards.append(f'''<div class="card"><div class="kicker" style="color:#C0632B">{kicker}</div><h3>{html.escape(title)}</h3>
<p>{HI.format(hindi)}</p><p>{desc}</p><p style="flex:0"><a class="btn" href="{page}">Open →</a></p>
<p style="flex:0;font-size:13px">{f"{n_nb} notebook{'s' if n_nb != 1 else ''} · Open in Colab" if n_nb else "interactive page · no code needed"}</p></div>''')
        for k, s in nbs.items():
            rows.append(f'<tr><td>{kicker}</td><td>{html.escape(s["title"])}</td>'
                        f'<td><a href="{COLAB}{s["file"]}_STUDENT.ipynb" target="_blank" rel="noopener">participant</a> · '
                        f'<a href="{COLAB}{s["file"]}_INSTRUCTOR.ipynb" target="_blank" rel="noopener">with solutions</a></td></tr>')
    nq = 0
    for key in ("story", "s1", "s2", "s3"):
        f = ROOT / "results" / f"{key}_quiz.json"
        nq += len(json.loads(f.read_text())) if f.exists() else 0
    cards.append(f'''<div class="card"><div class="kicker" style="color:#C0632B">Close</div><h3>Quiz</h3>
<p>{HI.format("प्रश्नोत्तरी")}</p><p>{nq} simple-to-medium multiple-choice questions on the story, both sessions and the case studies.
Each answer is marked at once and explained.</p><p style="flex:0"><a class="btn" href="quiz.html">Take the quiz →</a></p>
<p style="flex:0;font-size:13px">nothing is sent anywhere</p></div>''')
    plan = "".join(
        f'<tr><td style="white-space:nowrap"><b>{t}</b></td><td>{p}</td><td>{f"<a href={chr(34)}{link}{chr(34)}>{html.escape(d)}</a>" if link else html.escape(d)}</td></tr>'
        for t, p, d, link in PLAN)
    gloss = "".join(f'<tr><td><b>{e}</b></td><td>{HI.format(h)}</td><td>{m}</td></tr>' for e, h, m in GLOSSARY)
    gas = [g for g in GAS if (DOCS / "assets" / "ga" / g[0]).exists()]
    ga_html = ""
    if gas:
        first, rest = gas[0], gas[1:]
        ga_html = (f'<section class="part" id="ga"><div class="part-head"><span class="tag">Graphics</span><h1>Graphical abstracts</h1></div>'
                   '<p>The whole course on one page, then the story and the scoreboard. Every number in them comes from the '
                   'executed notebooks and results files. Click an image for the full-size PNG (16:9, ready for slides or print).</p>'
                   + ga_figure(*first) + ('<div class="ga-grid">' + "".join(ga_figure(*g, "ga-s") for g in rest) + "</div>" if rest else "")
                   + "</section>")
    side = (f'<nav id="side"><a class="brand" href="index.html"><img src="assets/avyagraha_logo_white.png" alt="Avyagraha">'
            f'<b>Quantum ML<br><span>Beyond the hype · GHRCE 2026</span></b></a>'
            '<a class="nbh" href="#top">Overview</a><a href="#paths">Three ways in</a><a href="#plan">The session plan</a>'
            '<a href="#pages">Pages and quiz</a>' + ('<a href="#ga">Graphical abstracts</a>' if gas else "")
            + '<a href="#colab">All notebooks in Colab</a><a href="#glossary">Glossary (English–हिन्दी)</a>'
            '<a href="#how">How the pages work</a><a href="#data">About the data</a>'
            '<a href="#about">About Avyagraha</a><div class="grp">Pages</div>'
            + "".join(f'<a href="{p}">{k} · {html.escape(t.split(":")[0])}</a>' for _, p, k, t, _, _ in PAGES)
            + '<a href="quiz.html">📝 Quiz</a>'
            f'<div class="grp">More</div><a href="{S.SITE}" target="_blank" rel="noopener">www.aviqlabs.com</a></nav>')
    body = f'''{CSS}<header class="hero" id="top"><div class="wrap">
 <div class="hero-top"><a href="{S.SITE}" target="_blank" rel="noopener"><img src="assets/avyagraha_logo_white.png" alt="Avyagraha" class="hero-logo"></a>
 <div><div class="kicker">{S.PROGRAMME}</div>
 <h1>{html.escape(S.TOPIC)}</h1><div class="hindi-title">{HI.format(S.TOPIC_HI)}</div></div>{PARTNER_LOGOS}</div>
 <p class="lead">A cotton farmer in Vidarbha has three hard questions: which crop on which plot when canal water is rationed, how
 nitrogen fertiliser could be made more cheaply, and whether the monsoon will fail. Each of them maps onto a problem that classical
 computers find hard: optimisation, chemistry and learning from data. This session tells the story of why quantum computers were
 imagined, why machine learning met them, and what their impact is. It then tests that story honestly on agricultural and climate
 problems, with interactive visuals, code that runs in your browser or in Google Colab, four case studies, theory notes and a quiz.</p>
 <div class="person">{S.AUTHOR}<small>Founder &amp; CEO, {S.FIRM} · <a href="{S.SITE}" target="_blank" rel="noopener">www.aviqlabs.com</a></small></div>
 <div class="cta"><a class="btn" href="story.html">Start with the story</a><a class="btn" href="basics.html">Session 1 · Building blocks</a>
 <a class="btn" href="handson.html">Session 2 · QML in practice</a><a class="btn ghost" href="cases.html">Case studies</a>
 <a class="btn ghost" href="quiz.html">📝 Quiz</a></div>
</div></header>
<div class="wrap">
<section class="part" id="paths"><div class="part-head"><span class="tag">Start</span><h1>Three ways in</h1></div>
<p>The same ideas are offered three ways. Pick the one that suits you; you can switch at any time.</p>
<table class="plain wide"><thead><tr><th>If you are…</th><th>Start with</th><th>Then</th></tr></thead><tbody>
<tr><td><b>New to the subject</b>: you want the idea, not the formulas</td><td><a href="story.html">The story</a>, reading the <i>In plain words</i> view in each chapter</td><td>The plain-language sections of the two sessions, then the case-study stories and their verdicts</td></tr>
<tr><td><b>Technical</b>: engineering, physics, statistics or programming background</td><td><a href="basics.html#theory">Session 1 theory</a> and <i>The maths</i> view in each story chapter</td><td>The in-browser notebooks (a simulator and a classifier in NumPy), then the Qiskit and PennyLane hands-ons in Colab</td></tr>
<tr><td><b>Visual</b>: you understand best by seeing and playing</td><td>The <i>See it</i> widgets of <a href="story.html">the story</a></td><td>The interactive flowcharts and explorers on each session page; the graphical abstracts below</td></tr>
</tbody></table></section>
<section class="part" id="plan"><div class="part-head"><span class="tag">Plan</span><h1>Session X · Saturday 19 December 2026 · 14:00–15:30</h1></div>
<table class="plain wide"><thead><tr><th>Time</th><th>Part</th><th>Contents</th></tr></thead><tbody>{plan}</tbody></table>
<p class="small">In 90 minutes the session follows the story and shows the results; the notebooks and case studies are there to work through
in full afterwards.</p>
<div class="box key"><div class="box-title">The thread that runs through the session</div>
Every part asks the same question: <b>what can a quantum computer do for this farm or climate problem today that a good classical
method cannot?</b> The story explains why the question is worth asking. The sessions show how the methods work. The case studies answer
it with tuned classical baselines, repeated runs and honest statistics, including the cases where quantum did win and why.</div></section>
<section class="part" id="pages"><div class="part-head"><span class="tag">Pages</span><h1>Pages and quiz</h1></div>
<div class="cards">{"".join(cards)}</div></section>
{ga_html}
<section class="part" id="colab"><div class="part-head"><span class="tag">Colab</span><h1>All notebooks in Google Colab</h1></div>
<table class="plain wide"><thead><tr><th>Part</th><th>Notebook</th><th>Open in Colab</th></tr></thead><tbody>{"".join(rows)}</tbody></table>
<p>The participant copy has the exercises blank; the copy with solutions has them filled in and its outputs saved. The notebooks read
their data from public sources or from this course's GitHub repository, so nothing needs uploading. Notebooks that use Qiskit or
PennyLane install them in their first cell (about a minute in Colab). Everything runs on the free Colab CPU runtime, except the large reference networks of Case study 4, which want a GPU runtime (Runtime → Change runtime type).</p>
<div class="box key"><div class="box-title">Theory notes · सिद्धांत नोट्स</div><b>The hybrid loop of a variational quantum model: QUBO, QAOA, VQE and VQC</b> (16 pages): one loop of five boxes, the maths of each method, the hands-on numbers, and how every case study maps onto the loop. <a href="assets/notes_Variational_Quantum_Models.pdf">PDF</a> · <a href="assets/notes_Variational_Quantum_Models.docx">Word</a> · <a href="cases.html#loop">summary on the case-studies page</a>. Its companion notebook is the <i>Notes Hybrid Loop</i> row above.</div></section>
<section class="part" id="glossary"><div class="part-head"><span class="tag">VAANI</span><h1>Glossary · शब्दावली</h1></div>
<p>The key words of the session in English and Hindi, as used on the slides and throughout this site.</p>
<table class="plain wide gloss"><thead><tr><th>English</th><th>{HI.format("हिन्दी")}</th><th>One-line meaning</th></tr></thead><tbody>{gloss}</tbody></table></section>
<section class="part" id="how"><div class="part-head"><span class="tag">Guide</span><h1>How the pages work</h1></div>
<div class="grid3">
<div class="box key"><div class="box-title">Theory with flowcharts</div>Each method is explained in plain words, then with its formula, then with an interactive flowchart: click a box to read about it, or press Next ▶ / Play to walk through it step by step.</div>
<div class="box stat"><div class="box-title">Run code in the browser</div>Press ▶ on a code cell in Session 1 and Python (NumPy, pandas, scikit-learn) runs inside your browser through Pyodide. Edit the code and run it again. Cells that need Qiskit or PennyLane are marked <i>Runs in Colab</i>; their saved output is shown.</div>
<div class="box try"><div class="box-title">Or use Google Colab</div>Every notebook opens in Colab with one click: the participant copy with exercises, or the copy with solutions.</div>
</div></section>
<section class="part" id="data"><div class="part-head"><span class="tag">Data</span><h1>About the data</h1></div>
<table class="plain wide"><thead><tr><th>Data</th><th>What it is</th><th>Used in</th></tr></thead><tbody>
<tr><td><b>Crop Recommendation dataset</b></td><td>Public Kaggle dataset (Ingle 2020): soil nutrients, temperature, humidity, pH and rainfall with the recommended crop. We use 100 rice and 100 jute rows and four weather and soil features.</td><td>Session 1, Hands-on B</td></tr>
<tr><td><b>Crop allocation numbers</b></td><td>Profits and water needs of soybean, cotton and tur on two plots. <b>Illustrative</b> teaching numbers, not survey data.</td><td>Hands-on A</td></tr>
<tr><td><b>Molecules</b></td><td>H<sub>2</sub> and N<sub>2</sub> built with PennyLane's quantum-chemistry module; FeMoco resource figures from Reiher et al. (2017).</td><td>Hands-on C</td></tr>
<tr><td><b>Weather and climate</b></td><td>Daily NASA POWER weather for Vidarbha (to compute reference evapotranspiration) and the NOAA Niño-3.4 index.</td><td>Case study 1</td></tr>
<tr><td><b>Quantum sensor data</b></td><td><b>Simulated</b>: an entangled network of quantum gravimeters over a field with a hidden aquifer. No such network exists yet.</td><td>Case study 2, Part A</td></tr>
<tr><td><b>Images</b></td><td>EuroSAT Sentinel-2 land-cover patches (Helber et al. 2019) and the Makerere beans leaf-disease images.</td><td>Case studies 2 (Part B) and 3</td></tr>
<tr><td><b>Potato field photos</b></td><td>Public Mendeley Data set of potato leaf photos taken in farmers' fields in Indonesia, seven classes (Shabrina et al. 2024). We removed 12 copies filed under two different labels and 49 same-class copies before any split.</td><td>Case study 4</td></tr>
</tbody></table></section>
<section class="part" id="about"><div class="part-head"><span class="tag">Avyagraha</span><h1>About Avyagraha</h1></div>
<div class="grid2"><div>
<p><strong>{S.FIRM}</strong> builds data-driven solutions for agriculture and research: AI/ML models, statistical analysis,
dashboards, decision-support systems and AI assistants, and runs hands-on training programmes for universities and research institutes.</p>
<p><a class="btn" href="{S.SITE}" target="_blank" rel="noopener">Visit www.aviqlabs.com</a></p></div>
<div class="box key"><div class="box-title">Contact</div><strong>{S.AUTHOR}</strong><br>Founder &amp; CEO<br>{S.FIRM}<br>
🌐 <a href="{S.SITE}" target="_blank" rel="noopener">www.aviqlabs.com</a><br>✉ avinashstat@aviqlabs.com</div></div>
</section>
</div>'''
    out = page_shell("Beyond the Hype: Quantum Machine Learning for Agriculture and Climate Science · GHRCE VAANI · Avyagraha",
                     "Why quantum, why quantum machine learning, and what impact: a story-led course with interactive visuals, in-browser notebooks, Colab hands-ons, four honest case studies, theory notes and a quiz.",
                     side, body)
    (DOCS / "index.html").write_text(out, encoding="utf-8")
    print(f"docs/index.html written ({len(gas)} graphical abstracts, {len(rows)} notebooks)")
