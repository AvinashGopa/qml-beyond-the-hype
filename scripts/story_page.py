"""The story page docs/story.html: "Why quantum, why quantum machine learning, and what impact".

    "$Q/.venv/bin/python" scripts/story_precompute.py     (numbers -> results/story_keys.json, docs/assets/story_data.js)
    "$Q/.venv/bin/python" common/sitebuild.py story       (calls build())

Every number in the text is read from results/story_keys.json. Widgets: docs/assets/story_widgets.js;
flowcharts: docs/assets/story_flows.js. Maths: KaTeX from cdnjs (auto-render).
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "common"))
import shared as S  # noqa: E402
from sitebuild import DOCS, page_shell  # noqa: E402

META = {"key": "story", "page": "story.html", "title": "Why quantum, why quantum machine learning, and what impact",
        "short": "Why quantum, why QML, what impact"}
K = {}
e = html.escape


def hi(t):
    return f'<span class="hi" lang="hi">{t}</span>'


def term(en, h):
    return f"{en} ({hi(h)})"


def f(x, d=3):
    return f"{float(x):.{d}f}"


def pc(x, d=1):
    return f"{100 * float(x):.{d}f} %"


def sci(x, d=1):
    """LaTeX scientific notation, e.g. 3.2\\times10^{-17}."""
    m, ex = f"{float(x):.{d}e}".split("e")
    return rf"{m}\times10^{{{int(ex)}}}"


def scih(x, d=1):
    """HTML scientific notation, e.g. 7.8 × 10<sup>−8</sup>."""
    m, ex = f"{float(x):.{d}e}".split("e")
    return f"{m} × 10<sup>{int(ex)}</sup>".replace("<sup>-", "<sup>−")


def inr(x):
    return f"{int(round(x)):,}"


def flow(name, caption):
    """Same markup as sitebuild.flow_block, without the emoji in the caption."""
    return (f'<div class="flow-block" id="flow-{name}"><div class="flow-cap">Interactive flowchart · {e(caption)}</div>'
            f'<div class="flow-widget" data-flow="{name}"></div></div>')


def misc(text):
    return f'<div class="box warn"><div class="box-title">Common misconception · {hi("भ्रम")}</div>{text}</div>'


def chapter(no, cid, years, title, title_hi, scene, plain, maths, see, after=""):
    return f'''<article class="chap lensed" id="{cid}">
<div class="chap-no">Chapter {no} · {years}</div><h2>{title}<span class="chap-hi">{hi(title_hi)}</span></h2>
<p class="scene">{scene}</p>
<div class="lens-tabs" role="tablist"><button type="button" class="on" data-lens="plain" aria-selected="true">In plain words</button>
<button type="button" data-lens="maths" aria-selected="false">The maths</button><button type="button" data-lens="see" aria-selected="false">See it</button></div>
<div class="lens" data-lens="plain">{plain}</div><div class="lens" data-lens="maths" hidden>{maths}</div><div class="lens" data-lens="see" hidden>{see}</div>
{after}</article>'''


def part_head(pid, tag, title, title_hi, sub):
    return (f'<div class="part-head" id="{pid}"><span class="tag">{tag}</span><h1>{title} <span class="part-hi">{hi(title_hi)}</span></h1></div>'
            f'<p class="part-sub">{sub}</p>')


def img(src, cap, cls="ill"):
    return f'<figure class="{cls}"><img src="assets/fig/{src}" alt="{e(cap)}" loading="lazy"><figcaption>{cap}</figcaption></figure>'


# ------------------------------------------------------------------------------------------ prologue figure (static SVG)
def fig_three():
    cols = [("Which crop, which plot?", "Cotton, soybean or tur on two plots, within this season's canal-water quota?",
             "Optimisation", "अनुकूलन", "2 plots × 3 crops = 64 plans; 50 yes/no choices ≈ 10¹⁵ plans",
             "Hands-on A: QAOA", "#B8860B"),
            ("Cheaper nitrogen?", "Why does making nitrogen fertiliser need so much energy, when soil bacteria do it at field temperature?",
             "Chemistry", "रसायन — उर्वरक", "exact simulation of the enzyme's electrons grows exponentially",
             "Hands-on C: VQE", "#6A4C93"),
            ("Will the monsoon fail?", "How much water will the crop need next week, and is an El Niño year coming?",
             "Learning from data", "डेटा से सीखना", "can quantum models find patterns that classical ML misses?",
             "Hands-on B · Case studies 1–3", "#1F7A6E")]
    s = ['<defs><marker id="ar3" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#5D6D75"/></marker></defs>']
    for i, (q, ql, fam, famhi, why, where, col) in enumerate(cols):
        x = 12 + i * 322
        s.append(f'<rect x="{x}" y="8" width="300" height="104" rx="8" fill="#FBF7F2" stroke="#C0632B" stroke-width="1.4"/>')
        s.append(f'<text x="{x + 150}" y="34" text-anchor="middle" font-size="16" font-weight="700" fill="#0F1D26">“{e(q)}”</text>')
        words, line, lines = ql.split(), "", []
        for w in words:
            if len(line + " " + w) > 40:
                lines.append(line)
                line = w
            else:
                line = (line + " " + w).strip()
        lines.append(line)
        for j, l in enumerate(lines[:3]):
            s.append(f'<text x="{x + 150}" y="{58 + j * 17}" text-anchor="middle" font-size="12.5" fill="#5D6D75">{e(l)}</text>')
        s.append(f'<line x1="{x + 150}" y1="114" x2="{x + 150}" y2="142" stroke="#5D6D75" stroke-width="1.6" marker-end="url(#ar3)"/>')
        s.append(f'<rect x="{x}" y="146" width="300" height="74" rx="8" fill="#fff" stroke="{col}" stroke-width="2.2"/>')
        s.append(f'<text x="{x + 150}" y="174" text-anchor="middle" font-size="17" font-weight="700" fill="{col}">{fam}</text>')
        s.append(f'<text x="{x + 150}" y="198" text-anchor="middle" font-size="15" class="hi-svg" fill="#5a3d8a">{famhi}</text>')
        wl, line2 = [], ""
        for w in why.split():
            if len(line2 + " " + w) > 42:
                wl.append(line2)
                line2 = w
            else:
                line2 = (line2 + " " + w).strip()
        wl.append(line2)
        for j, l in enumerate(wl[:2]):
            s.append(f'<text x="{x + 150}" y="{244 + j * 17}" text-anchor="middle" font-size="12.5" fill="#0F1D26">{e(l)}</text>')
        s.append(f'<text x="{x + 150}" y="292" text-anchor="middle" font-size="12.5" font-weight="600" fill="#1F5C8B">on this site: {e(where)}</text>')
    return ('<figure class="ill"><svg viewBox="0 0 980 302" role="img" aria-label="three farm questions and three hard problem families">'
            + "".join(s) + '</svg><figcaption>Figure 1. The farmer\'s three questions are three families of hard problems for any computer '
            '(after the lecture slide “Three hard problems on the farm”, खेत की तीन कठिन समस्याएँ). The rest of this page asks where quantum computers could help with each, and where they cannot.</figcaption></figure>')


def prologue():
    return f'''<section class="part" id="prologue">
{part_head("prologue-h", "Prologue", "A farmer's three hard questions", "किसान के तीन कठिन प्रश्न", "Where the story starts: a field in Vidarbha, not a physics laboratory.")}
<p class="scene">June, a village near Wardha in Vidarbha. Sunita has two plots and a canal-water quota for the season. Before the first rain she must decide
whether to sow cotton, soybean or tur on each plot. At the input shop the price of nitrogen fertiliser has gone up again. On the radio the forecaster
talks about El Niño and a possibly weak monsoon. (Sunita is an illustrative farmer; her questions are the ones in the workshop's hands-on sessions.)</p>
<p>Her three questions look like three separate worries. To a computer scientist they are three of the hardest kinds of problems there are:
choosing the best combination among a huge number of possible plans, understanding how electrons behave inside a molecule, and finding a reliable pattern in
noisy data about weather and crops.</p>
{fig_three()}
<p>This page tells the story of an idea that promised to help with all three: a computer that works by the rules of quantum physics. It has three parts,
each answering one question:</p>
<table class="plain wide qtab"><tbody>
<tr><td><a href="#part1"><b>Part I · Why quantum?</b></a> {hi("क्वांटम क्यों?")}</td><td>Why physicists in the 1980s concluded that ordinary computers would never simulate nature well, and how the quantum computer went from an idea to real machines (Chapters 1–4).</td></tr>
<tr><td><a href="#part2"><b>Part II · Why quantum machine learning?</b></a> {hi("क्वांटम मशीन लर्निंग क्यों?")}</td><td>Why machine learning and quantum computing met around 2009–2019, and what the hard evidence of 2018–2025 says (Chapters 5–6).</td></tr>
<tr><td><a href="#part3"><b>Part III · Impact</b></a> {hi("प्रभाव")}</td><td>Where it matters for farms, climate, security and India, today and later, and what happened when we tried it ourselves (Chapters 7–8).</td></tr>
</tbody></table>
<p>Every chapter opens with a short scene and can then be read three ways: <b>In plain words</b>, <b>The maths</b> (formulas, for the technical reader) or <b>See it</b>
(an interactive picture). Use the switch below to change all chapters at once.</p>
<div class="lens-all">Show in every chapter: <button type="button" class="on" data-all-lens="plain">In plain words</button><button type="button" data-all-lens="maths">The maths</button>
<button type="button" data-all-lens="see">See it</button><button type="button" data-all-lens="all">All three</button></div>
</section>'''


# ------------------------------------------------------------------------------------------ Part I
def ch1():
    k = K
    tc = k["three_circuits"]
    sd_o, sd_t = k["shots_sd_obs"], k["shots_sd_th"]
    sdrows = "".join(f"<tr><td>{inr(int(n))}</td><td>{f(sd_o[n], 4)}</td><td>{f(sd_t[n], 4)}</td></tr>" for n in ("100", "1000", "10000"))
    plain = f'''
<p>In 1900 Max Planck could explain the colour of light from a hot body only by assuming that energy is exchanged in small packets, <b>quanta</b>. In 1905 Albert Einstein
went further: light itself comes in packets (the photoelectric effect). Over the next twenty years it became clear that this was not a patch on old physics but a
new rulebook. Werner Heisenberg (1925) and Erwin Schrödinger (1926) wrote it down.</p>
<p>The new rules say three strange things, and each one is now an ingredient of a quantum computer:</p>
<ul>
<li><b>{term("Superposition", "अध्यारोपण")}.</b> A system can be in a weighted mix of possibilities. A {term("qubit", "क्यूबिट")} is like a coin spinning in the air: not yet heads, not yet tails.
The weights are called {term("amplitudes", "आयाम")}.</li>
<li><b>{term("Measurement", "मापन")} is {term("sampling", "प्रतिचयन")}.</b> Looking at the qubit makes it land on 0 or 1 at random, with
{term("probabilities", "प्रायिकता")} set by the amplitudes. One run (a <b>shot</b>) gives one random answer; many shots give an estimate, exactly like a sample survey.</li>
<li><b>{term("Entanglement", "क्वांटम उलझाव")}.</b> In 1935 Einstein, Podolsky and Rosen (EPR) pointed out that two particles can be linked so that measuring one
fixes what the other will show, however far apart they are. Schrödinger named it <i>entanglement</i> the same year. Einstein suspected that the particles simply carry
hidden instructions. In 1964 John Bell showed that this suspicion can be tested; from 1982 Alain Aspect's experiments (and later many others) showed that nature
violates Bell's limit. The 2022 Nobel Prize in Physics went to Aspect, John Clauser and Anton Zeilinger for such experiments.</li></ul>
<p>So by the 1980s the situation was clear: nature is not classical. The question became whether this was only a curiosity or something a machine could use.</p>'''
    maths = rf'''
<p>A qubit's state is a pair of complex amplitudes:</p>
<div class="formula">\[ |\psi\rangle = \alpha|0\rangle + \beta|1\rangle, \qquad |\alpha|^2 + |\beta|^2 = 1, \qquad P(0) = |\alpha|^2,\; P(1) = |\beta|^2 . \]</div>
<p>A rotation \(R_Y(\theta)\) turns \(|0\rangle\) into \(\cos(\theta/2)|0\rangle + \sin(\theta/2)|1\rangle\), so \(P(1)=\sin^2(\theta/2)\). The lecture set \(\theta\) so that
\(p = P(1) = {k['shots_true_p']}\) and read the qubit 2000 times: the estimate was <b>{k['anim_shots_est']}</b>.</p>
<p>Each shot is a Bernoulli trial, so \(n\) shots give \(\hat p = k/n\) with the survey statistician's standard error</p>
<div class="formula">\[ \mathrm{{SE}}(\hat p) = \sqrt{{\frac{{p(1-p)}}{{n}}}} . \]</div>
<table class="plain mtab"><thead><tr><th>shots \(n\)</th><th>SD observed (40 repeats, Qiskit)</th><th>\(\sqrt{{p(1-p)/n}}\)</th></tr></thead><tbody>{sdrows}</tbody></table>
<p>To halve the error you need four times the shots. Two qubits in the Bell state \(\tfrac{{1}}{{\sqrt2}}(|00\rangle + |11\rangle)\) give only 00 or 11; in the lecture's 1000 shots,
<b>{tc['Bell'].get('00', 0)}</b> × 00 and <b>{tc['Bell'].get('11', 0)}</b> × 11, never 01 or 10. Bell's test in its usual (CHSH) form combines four correlations into a number \(S\):
any “hidden instructions” model obeys \(|S|\le 2\), while entangled qubits reach \(2\sqrt2\).</p>'''
    see = f'''
<p><b>One qubit, real shots.</b> Turn the qubit with \\(R_Y(\\theta)\\) and choose how many shots to take. The black lines are the exact probabilities; the bars are what a
Qiskit sampler actually returned (exact simulator, fixed seed, {len(k['ry'])} angles precomputed).</p>
<div class="sw-box" id="w-qubit">
<div class="controls"><label>angle θ <input type="range" id="q-th" min="0" max="{len(k['ry']) - 1}" step="1" value="4"> <b id="q-th-lab"></b></label>
<span class="seg">shots: <button type="button" data-shots="10">10</button><button type="button" class="on" data-shots="100">100</button><button type="button" data-shots="1000">1000</button></span></div>
<div id="q-svg" class="sw"></div><p class="note" id="q-out"></p></div>
<div class="grid2 figs">{img("story_L_bloch_ry.gif", "The Bloch sphere: |0⟩ at the north pole, |1⟩ at the south. Rotating by R<sub>Y</sub>(θ) gives P(1) = sin²(θ/2). Animation from the L1 lecture.")}
{img("story_L_shots.gif", "Measurement is sampling: with p = 0.30 the estimate settles down as shots accumulate (L1 lecture animation; final estimate 0.3055).")}</div>
{img("story_L_three_circuits.png", f"Figure 2. Three one-line circuits, 1000 shots each (Qiskit StatevectorSampler, L1 lecture): superposition (H: {tc['H'].get('0', 0)} zeros, {tc['H'].get('1', 0)} ones), interference (H then H: {tc['H-H'].get('0', 0)} zeros), entanglement (Bell pair: only 00 and 11).")}'''
    return chapter(1, "ch1", "1900–1982", "Nature is not classical", "प्रकृति शास्त्रीय नहीं है",
                   "Berlin, 1900. Max Planck is trying to explain why a heated iron bar glows red, then orange, then white. The classical formulas give nonsense; "
                   "a formula that works needs an assumption he himself called an act of desperation: energy comes in packets.",
                   plain, maths, see,
                   misc("“A qubit is secretly 0 or 1, and we just do not know which.” No: an unknown bit cannot <i>interfere</i> with itself (Chapter 3), and Bell tests "
                        "rule out hidden instructions. What is true is that one measurement gives only one bit."))


def ch2():
    k = K
    sv = k["sv_bytes"]
    lab = {"10": "16 KB", "20": "17 MB", "30": "17 GB (a workstation)", "40": "18 TB (a supercomputer)", "50": "18 PB (beyond any machine)"}
    rows = "".join(f"<tr><td>{n}</td><td>{inr(sv[n])}</td><td>{lab[n]}</td></tr>" for n in ("10", "20", "30", "40", "50"))
    plain = f'''
<p>In 1980 Paul Benioff described a computer that runs by the rules of quantum mechanics. In a 1981 talk, published in 1982 as “Simulating physics with computers”,
Richard Feynman turned it into a challenge. Simulating a molecule exactly means tracking every possible arrangement of its electrons at once, and the number of
arrangements doubles with every particle you add. He summed it up: <i>“Nature isn't classical … and if you want to make a simulation of nature, you'd better make it
quantum mechanical.”</i> In other words: {term("simulate nature", "प्रकृति का अनुकरण")} with nature.</p>
<p>This doubling is the <b>2<sup>n</sup> wall</b>. To store the exact state of <i>n</i> qubits an ordinary computer needs 2<sup>n</sup> numbers. Ten qubits need 16 KB; thirty need a workstation; fifty need more memory than any machine on Earth (table in <i>The maths</i>). The hands-on problems of this
workshop use 4 to 12 qubits, so a laptop simulates them exactly. The fertiliser enzyme FeMoco, in the model used in Hands-on C, would need {k['femoco_qubits']} qubits.</p>
<p>The same wall has two faces. It is why quantum computers are interesting (they carry this huge state for free), and why their results are hard to check.
But a huge state is not the same as a huge amount of usable information: reading it out still gives one string of <i>n</i> bits per shot. Clever classical methods
(for example tensor networks) can also simulate some larger circuits when entanglement stays low. Feynman's point holds where entanglement is high, as in strongly
correlated molecules.</p>'''
    maths = rf'''
<p>An \(n\)-qubit state is a vector of \(2^n\) complex amplitudes, one per bit string:</p>
<div class="formula">\[ |\psi\rangle = \sum_{{x\in\{{0,1\}}^n}} c_x\,|x\rangle, \qquad \sum_x |c_x|^2 = 1, \qquad \text{{memory}} = 16 \times 2^{{n}} \text{{ bytes (complex128)}} . \]</div>
<table class="plain mtab"><thead><tr><th>qubits \(n\)</th><th>bytes \(=16\cdot2^n\)</th><th>in words (lecture)</th></tr></thead><tbody>{rows}</tbody></table>
<p>A gate on this register is a \(2^n\times2^n\) unitary matrix; a classical simulation must multiply it into the vector, so time grows like memory. Measurement,
however, returns one bit string \(x\) with probability \(|c_x|^2\): \(n\) bits per shot. Getting all \(2^n\) amplitudes out would need exponentially many shots.
This is why a quantum algorithm must make the useful answer <i>likely</i> before it measures (Chapter 3).</p>'''
    see = f'''
<p><b>The 2<sup>n</sup> wall.</b> Slide the number of qubits. The purple line is the memory needed to store the full state; black dots are the lecture's table;
diamonds mark the machines and problems on this site. Every step right doubles the memory.</p>
<div class="sw-box" id="w-wall"><div class="controls"><label>qubits n <input type="range" id="wall-n" min="1" max="60" step="1" value="30"> <b id="wall-n-lab"></b></label></div>
<div class="plot" id="wall-plot"></div><p class="note" id="wall-out"></p></div>'''
    return chapter(2, "ch2", "1980–1982", "Feynman's challenge: simulate nature with nature", "फाइनमैन की चुनौती: प्रकृति का अनुकरण",
                   "A fertiliser chemist wants to know exactly how the bacterial enzyme nitrogenase splits the nitrogen molecule at field temperature, while "
                   "the factory needs a furnace. She opens a chemistry program and asks for the exact answer. The program asks for more memory than exists.",
                   plain, maths, see,
                   misc("“A 50-qubit computer computes 2<sup>50</sup> answers at once.” It holds 2<sup>50</sup> amplitudes, but each measurement returns one "
                        "50-bit answer, chosen at random. Useful algorithms are rare precisely because they must arrange for the right answer to be the likely one."))


def ch3():
    k = K
    tc = k["three_circuits"]
    plain = f'''
<p>For a decade the quantum computer was a thought experiment. Then came algorithms showing what it could do better.</p>
<ul>
<li><b>1985, David Deutsch</b> described a universal quantum computer, the quantum version of Turing's machine. In 1992 Deutsch and Richard Jozsa gave the first problem
where a quantum computer answers with one query what any exact classical method needs many queries for. A toy problem, but a proof of principle.</li>
<li><b>1994, Peter Shor</b> showed that a large quantum computer could factor big numbers quickly. The security of RSA and elliptic-curve cryptography, which protects
banking, online payments and government data, rests on factoring (and a related problem) being slow. That one result turned a physics curiosity into a national-security
question, and in August 2024 the US standards body NIST published the first <b>post-quantum cryptography</b> standards (FIPS 203, 204 and 205) for
{term("cybersecurity", "साइबर सुरक्षा")} that resists quantum attack.</li>
<li><b>1996, Lov Grover</b> found a quantum {term("search", "खोज")}: finding one marked item among {inr(k['grover_N'])} unsorted items takes about
{inr(k['grover_N'] // 2)} checks on average classically, and about {k['grover_steps']} quantum steps. A square-root (quadratic) speed-up, and only for unstructured search.</li></ul>
<p>The engine behind all of them is {term("interference", "व्यतिकरण")}. Amplitudes are like waves: two routes to the same answer can add up or cancel. A good
algorithm choreographs the routes so that wrong answers cancel and right answers reinforce, and only then measures. In the lecture, one H gate on a qubit gave
{tc['H'].get('0', 0)} zeros and {tc['H'].get('1', 0)} ones in 1000 shots; two H gates in a row gave <b>{tc['H-H'].get('0', 0)} zeros</b>: the two routes to 1 cancelled exactly.</p>
<p>This is also why only some problems get a speed-up: you need a problem with enough structure for such a choreography to exist.</p>'''
    maths = rf'''
<p><b>H then H.</b> With \(H|0\rangle = \tfrac{{1}}{{\sqrt2}}(|0\rangle+|1\rangle)\) and \(H|1\rangle = \tfrac{{1}}{{\sqrt2}}(|0\rangle-|1\rangle)\),</p>
<div class="formula">\[ HH|0\rangle = \tfrac12\big[(|0\rangle+|1\rangle) + (|0\rangle-|1\rangle)\big] = |0\rangle . \]</div>
<p>The two routes to \(|1\rangle\) carry \(+\tfrac12\) and \(-\tfrac12\) and cancel. Insert a phase gate \(P(\varphi)=\mathrm{{diag}}(1,e^{{i\varphi}})\) between the two H gates:</p>
<div class="formula">\[ H\,P(\varphi)\,H|0\rangle = \frac{{1+e^{{i\varphi}}}}{{2}}|0\rangle + \frac{{1-e^{{i\varphi}}}}{{2}}|1\rangle, \qquad P(0)=\cos^2(\varphi/2) . \]</div>
<p>The phase steers probability between the outcomes: this is the knob every quantum algorithm turns.</p>
<p><b>Grover.</b> For \(N\) items, about \(\tfrac{{\pi}}{{4}}\sqrt N\) rounds of “mark, then reflect about the average” concentrate the amplitude on the marked item:
\(N = 10^6\) needs about {k['grover_steps']} rounds. <b>Shor.</b> Factoring an \(L\)-digit number takes time polynomial in \(L\) on a fault-tolerant quantum computer,
while the best known classical methods take super-polynomial time. The core step is a quantum Fourier transform, which makes the period of a function appear by interference.</p>'''
    see = f'''
<p><b>Two routes, one phase knob.</b> The circuit is H, then a phase φ, then H, measured 1000 times in Qiskit (exact simulator) at every 15°. The arrows show the two
routes to each outcome: grey is the route via |0⟩, coloured the route via |1⟩. When the arrows point the same way the probability is high; when they point in opposite
directions they cancel.</p>
<div class="sw-box" id="w-interf"><div class="controls"><label>phase φ <input type="range" id="if-phi" min="0" max="{len(k['interf']) - 1}" step="1" value="0"> <b id="if-phi-lab"></b></label></div>
<div id="if-svg" class="sw"></div><div class="plot" id="if-plot"></div><p class="note" id="if-out"></p></div>'''
    after = f'''<div class="grid2 mf"><div class="box warn"><div class="box-title">Myth · {hi("भ्रम")}</div>“A quantum computer tries all answers in parallel and picks the best one.”</div>
<div class="box key"><div class="box-title">Fact · {hi("तथ्य")}</div>Measurement returns <b>one</b> random outcome. An algorithm is useful only if it arranges interference so that wrong
answers cancel and right answers reinforce. That is hard to design, and it is why only some problems get a speed-up (Aaronson 2015).</div></div>'''
    return chapter(3, "ch3", "1985–1996", "The first algorithms: interference is the engine", "पहले एल्गोरिदम: व्यतिकरण ही इंजन है",
                   "A bank in Nagpur encrypts every payment with numbers so large that factoring them would take ordinary computers impractically long. "
                   "In 1994 a mathematician showed that a big enough quantum computer could do it before lunch. Nobody had such a computer, but everybody paid attention.",
                   plain, maths, see, after)


def ch4():
    k = K
    plain = f'''
<p>Ideas needed hardware. In 1995 Ignacio Cirac and Peter Zoller proposed a quantum computer made of single charged atoms (ions) held in electric fields and
steered with lasers. The same year Peter Shor showed that quantum information can be protected by {term("error correction", "त्रुटि सुधार")}: spread one logical qubit
over several physical ones and keep checking for errors. Without that, Shor's own algorithm would have stayed a dream, because qubits are fragile: the
environment slowly destroys their state ({term("decoherence", "विसंबद्धता")}), and every gate adds a little {term("noise", "रव")}.</p>
<p>The machines grew step by step. In 2001 a team led by Lieven Vandersypen ran Shor's algorithm on a liquid NMR machine and factored 15 = 3 × 5.
In 2011 D-Wave sold the D-Wave One, a quantum <i>annealer</i>: a special-purpose machine for {term("optimisation", "अनुकूलन")} problems, not a universal computer.
In 2016 IBM put a 5-qubit processor on the cloud for anyone to use; in 2017 the open-source Qiskit library followed (Days 1–2 of this workshop used it).</p>
<p>In 2018 John Preskill named the era we still live in: <b>NISQ</b>, noisy intermediate-scale quantum. Tens to a few thousand qubits, without full error correction.
In 2019 Google's 53-qubit Sycamore processor ran a random-circuit sampling task that its team estimated would take classical supercomputers far longer; better
classical simulation methods later narrowed that gap, a reminder that “quantum advantage” on a useless task is a moving target. The milestone that matters more
came next: Google's Willow chip (announced December 2024, Nature 2025) showed error correction working <b>below threshold</b>: making the code bigger made the logical
qubit better, not worse. The 2025 Nobel Prize in Physics went to John Clarke, Michel Devoret and John Martinis for showing, in the 1980s, quantum tunnelling and
quantised energy in an electric circuit: the physics of today's superconducting qubits.</p>
<p><b>India.</b> The Union Cabinet approved the <b>National Quantum Mission</b> on 19 April 2023: Rs 6003.65 crore for 2023–24 to 2030–31, aiming at intermediate-scale
quantum computers with 50–1000 physical qubits, with four thematic hubs (computing at IISc Bengaluru, communication, sensing &amp; metrology, materials &amp; devices).
In April 2025 the Bengaluru start-up QpiAI unveiled QpiAI-Indus, a 25-qubit superconducting system. The United Nations declared 2025 the International Year of Quantum
Science and Technology, a century after Heisenberg's 1925 paper.</p>'''
    maths = rf'''
<p><b>Why noise limits depth.</b> If each two-qubit gate succeeds with fidelity \(f\), a circuit of \(N\) such gates keeps roughly</p>
<div class="formula">\[ F \approx f^{{N}}, \qquad 0.96^{{50}} \approx {f(k['fid_50'], 3)} \;(\approx 13\,\%) . \]</div>
<p>QpiAI-Indus was reported (April 2025 press coverage, quoted in the lecture) at about 99.7 % one-qubit and 96 % two-qubit gate fidelity, with coherence times
\(T_1\approx30\,\mu s\), \(T_2\approx25\,\mu s\). Fifty two-qubit gates already lose most of the signal.</p>
<p><b>Why error correction can win.</b> In a surface code of distance \(d\), as long as the physical error rate \(p\) is below a threshold \(p_{{th}}\), the logical error rate
falls roughly as</p>
<div class="formula">\[ \varepsilon_L \propto \left(\frac{{p}}{{p_{{th}}}}\right)^{{(d+1)/2}} . \]</div>
<p>Willow: going from \(d=3\) to 5 to 7 cut the logical error by about 2.1× at each step; the distance-7 code used 101 qubits, reached 0.143 % error per cycle, and the
logical qubit outlived the best physical qubit by 2.4× (Google Quantum AI 2025). Useful chemistry or cryptography still needs hundreds to thousands of logical qubits,
far more physical qubits than exist today.</p>'''
    see = f'''
<p><b>Noise eats depth.</b> Choose a gate fidelity and the number of gates in a row. Grey curves: 96 % (the reported two-qubit figure for QpiAI-Indus) and 99.7 % (its one-qubit figure).
This is a back-of-envelope model: it ignores decoherence while idle and measurement error, so real circuits do worse.</p>
<div class="sw-box" id="w-fid"><div class="controls"><label>gate fidelity <input type="range" id="fid-f" min="0" max="6" step="1" value="2"> <b id="fid-f-lab"></b></label>
<label>gates <input type="range" id="fid-n" min="1" max="500" step="1" value="50"> <b id="fid-n-lab"></b></label></div>
<div class="plot" id="fid-plot"></div><p class="note" id="fid-out"></p></div>
<table class="plain wide"><thead><tr><th>Technology</th><th>The qubit is …</th><th>Notes (from the lecture)</th></tr></thead><tbody>
<tr><td>Superconducting</td><td>tiny circuits at about 10 mK</td><td>fast gates; used by IBM, Google and QpiAI-Indus</td></tr>
<tr><td>Trapped ions</td><td>single charged atoms held by fields</td><td>very accurate gates; slower (Cirac &amp; Zoller 1995)</td></tr>
<tr><td>Neutral atoms</td><td>atoms held by laser “tweezers”</td><td>large arrays; rapid progress</td></tr>
<tr><td>Photonic</td><td>particles of light</td><td>room-temperature parts; one of the platforms named in India's NQM</td></tr>
<tr><td>Quantum annealers</td><td>special-purpose Ising machines</td><td>optimisation (QUBO) only; not universal</td></tr></tbody></table>'''
    return chapter(4, "ch4", "1995–2025", "Building the machine", "मशीन का निर्माण: क्यूबिट से त्रुटि सुधार तक",
                   "A laboratory in Bengaluru, 2025. Inside a refrigerator colder than outer space sit 25 superconducting qubits. Each one keeps its quantum state for "
                   "a few tens of microseconds, less time than it takes a raindrop to fall a millimetre. Everything in this chapter is a fight against that clock.",
                   plain, maths, see,
                   misc("“More qubits means a better quantum computer.” Quality matters as much as quantity: with 96 % two-qubit gates, a deep circuit on a thousand "
                        "qubits returns mostly noise. Error-corrected <i>logical</i> qubits, not raw physical qubits, are the number to watch."))


# ------------------------------------------------------------------------------------------ Part II
def ch5():
    k = K
    hb = k["hb"]
    plain = f'''
<p>Machine learning is, at heart, linear algebra on large vectors and matrices: a satellite image is a vector of pixel values, a weather record a vector of
measurements, and training a model means multiplying and inverting matrices again and again. A quantum state is a vector of 2<sup>n</sup> numbers, and a quantum
gate multiplies it by a matrix. Around 2009 people noticed that the two roads could meet.</p>
<p><b>The first hope (2009–2014): exponential speed-ups.</b> In 2009 Aram Harrow, Avinatan Hassidim and Seth Lloyd (HHL) gave a quantum algorithm that solves
certain systems of linear equations exponentially faster than known classical methods. Lloyd, Mohseni and Rebentrost (2013) proposed quantum algorithms for
clustering and classification, and Rebentrost, Mohseni and Lloyd (2014) a quantum support vector machine. The catch, spelled out by Scott Aaronson in 2015 as
“read the fine print”: these speed-ups assume the data already sits in a quantum memory, the matrix is well behaved, and you want only a summary of the answer.</p>
<p><b>The NISQ turn (2014–2019): small, trainable circuits.</b> Since no fault-tolerant machine existed, researchers built algorithms for noisy ones. In 2014 came the
variational quantum eigensolver (VQE, Peruzzo et al.) for chemistry and the quantum approximate optimisation algorithm (QAOA, Farhi et al.) for optimisation:
a short circuit with adjustable angles, tuned by an ordinary computer. The same idea became quantum machine learning: “quantum circuit learning” (Mitarai et al. 2018),
gradients measured on the hardware itself by the parameter-shift rule (Schuld et al. 2019), and quantum kernels (Havlíček et al. 2019) that use qubits only to measure
how similar two data points are. Biamonte et al. (2017) reviewed the field in <i>Nature</i>.</p>
<p>The result is the {term("hybrid quantum-classical", "संकर क्वांटम-शास्त्रीय")} loop of the flowchart below: a quantum chip evaluates a
{term("variational circuit", "परिवर्तनशील परिपथ")}, and a classical computer trains it. The workshop's three hands-on sessions are exactly these three 2014–2019 ideas:
<a href="handson.html#ha">QAOA for crop allocation</a>, <a href="handson.html#hb">a variational {term("classifier", "वर्गीकारक")} for rice or jute</a> and
<a href="handson.html#hc">VQE for fertiliser chemistry</a>.</p>
<p>“Quantum machine learning” means four different things (the quadrant in <i>See it</i>). Almost every agricultural and climate paper is in the <b>CQ</b> box:
our ordinary data, processed by a quantum circuit. Keep that in mind for Chapter 6.</p>'''
    maths = rf'''
<p><b>HHL.</b> Given a sparse, well-conditioned \(N\times N\) matrix \(A\) and a vector \(b\) loaded as a quantum state \(|b\rangle\), HHL prepares \(|x\rangle \propto A^{{-1}}|b\rangle\) in time
polynomial in \(\log N\) and the condition number \(\kappa\), instead of roughly linear in \(N\). The output is a quantum state: you can sample from it or estimate
\(\langle x|M|x\rangle\), not read all \(N\) entries.</p>
<p><b>Variational classifier.</b> Encode the features \(x\) with \(U(x)\) ({term("feature encoding", "विशेषता कूटन")}, e.g. \(R_Y(x_k)\) on qubit \(k\)), apply trainable \(W(\theta)\), measure:</p>
<div class="formula">\[ f(x;\theta) = \langle 0|\,U^\dagger(x)\,W^\dagger(\theta)\,Z\,W(\theta)\,U(x)\,|0\rangle \in [-1,1], \qquad \min_\theta \sum_i \big(y_i - f(x_i;\theta)\big)^2 . \]</div>
<p><b>Parameter-shift rule.</b> For a rotation gate the exact gradient comes from two more runs of the same circuit:</p>
<div class="formula">\[ \frac{{\partial f}}{{\partial\theta}} = \frac{{f(\theta+\tfrac{{\pi}}{{2}}) - f(\theta-\tfrac{{\pi}}{{2}})}}{{2}} . \]</div>
<p><b>Quantum kernel.</b> \(k(x,x') = |\langle\phi(x')|\phi(x)\rangle|^2\), the probability of reading all zeros after encoding \(x\) and un-encoding \(x'\); hand the matrix to an ordinary SVM.
<b>QAOA.</b> \(|\gamma,\beta\rangle = \prod_{{l=1}}^{{p}} e^{{-i\beta_l\sum_j X_j}}\,e^{{-i\gamma_l H_C}}\,H^{{\otimes n}}|0\rangle\), with \(H_C=\sum_i h_iZ_i+\sum_{{i<j}}J_{{ij}}Z_iZ_j\)
built from a QUBO (a {term("Hamiltonian", "हैमिल्टनी")}).</p>
<p>In Hands-on B the circuit has 4 qubits, 2 entangling layers and <b>{k['hb_params']}</b> trainable numbers; over {k['hb_n_splits']} random splits it reached
<b>{f(hb['VQC (4 qubits, 2 layers)'])}</b>, against <b>{f(hb['Random forest'])}</b> for a random forest on the same four features.</p>'''
    see = f'''
<p><b>Four meanings of “quantum machine learning”.</b> Click a box (after Biamonte et al. 2017 and Schuld &amp; Petruccione 2021).</p>
<div class="sw-box" id="w-quad"><div class="quad-wrap"><div id="quad-svg" class="sw sw-quad"></div><p class="note" id="quad-out"></p></div></div>
<p><b>The parameter-shift rule, checked.</b> For one qubit, \\(f(\\theta) = \\langle Z\\rangle\\) after \\(R_Y(\\theta)\\) equals \\(\\cos\\theta\\). Move θ: the two red dots are the shifted
circuit runs; half their difference is exactly the slope.</p>
<div class="sw-box" id="w-shift"><div class="controls"><label>angle θ <input type="range" id="ps-th" min="0" max="360" step="5" value="60"> <b id="ps-th-lab"></b></label></div>
<div class="plot" id="ps-plot"></div><p class="note" id="ps-out"></p></div>'''
    return chapter(5, "ch5", "2009–2019", "Two roads meet: machine learning and quantum computing", "दो रास्तों का मिलन: मशीन लर्निंग और क्वांटम",
                   "A remote-sensing lab, 2014. A student stacks a year of satellite images of Vidarbha into one huge matrix and waits hours for it to be inverted. "
                   "Down the corridor a physicist says: a quantum computer stores a vector like that in a few dozen qubits. Could it learn from it faster?",
                   plain, maths, see,
                   flow("story_hybrid", "The hybrid loop of a variational quantum model") +
                   misc("“Quantum machine learning means running a neural network faster on a quantum computer.” Today's QML models are small circuits with tens of "
                        "parameters, mostly simulated on ordinary computers. Speed is not what they currently offer; the open question is whether they can "
                        "learn something classical models cannot."))


def ch6():
    k = K
    bpv = k["bp_var"]
    bprow = "".join(f"<td>{bpv[n]:.2g}</td>" for n in ("2", "4", "6", "8", "10"))
    plain = f'''
<p>From 2018 the field took a hard look at itself. Five findings changed how careful researchers read every “quantum beats classical” claim (the lecture's
“Five reasons for caution”, {hi("पाँच सावधानियाँ")}):</p>
<ol>
<li><b>Data loading.</b> The exponential speed-ups assume a quantum memory (QRAM) that already holds the data. For real farm and climate data, loading it in and
reading results out can cost as much as the classical computation itself (Aaronson 2015).</li>
<li><b>{term("Barren plateaus", "बंजर पठार")}.</b> McClean et al. (2018) showed that in large random circuits the gradients shrink exponentially with the number of qubits.
The landscape becomes a flat plain, and the optimiser has nothing to follow. The lecture measured it: the gradient variance fell from {bpv['2']:.3f} at 2 qubits to
{bpv['10']:.5f} at 10, about {1 / k['bp_factor_per_qubit']:.1f}× smaller per extra qubit.</li>
<li><b>Dequantisation.</b> In 2019 Ewin Tang, then an undergraduate, found a classical algorithm that matched a celebrated quantum recommendation-system algorithm
up to polynomial factors. Several other quantum ML speed-ups fell the same way.</li>
<li><b>Benchmarks.</b> Bowles, Ahmed and Schuld (2024) compared 12 popular quantum classifiers with simple classical models on 160 datasets: out-of-the-box classical
models won, and removing entanglement often did not hurt. Our rice/jute test agreed: no entanglement {f(k['hb']['VQC without entanglement'])} vs {f(k['hb']['VQC (4 qubits, 2 layers)'])} with it.</li>
<li><b>Trainable often means simulable.</b> Cerezo et al. (2025) argued that the circuits proven free of barren plateaus can usually be simulated classically. The
property that makes a model trainable is often the property that makes it unnecessary.</li></ol>
<p><b>But not all doors closed.</b> Huang et al. (2021) showed that classical models given data can match quantum models on many tasks, and also identified when
they cannot. Huang et al. (2022, <i>Science</i>) proved and demonstrated on hardware that learning about a quantum system can need exponentially fewer experiments
when the learner keeps quantum data in a quantum memory. The clearest case for {term("quantum advantage", "क्वांटम लाभ")} in learning is therefore <b>quantum data</b>:
signals that are born quantum, such as entangled sensors, not rainfall tables. <a href="cases.html#cs2">Case study 2</a> tests exactly this contrast.</p>'''
    maths = rf'''
<p><b>Barren plateaus.</b> For random circuits with a global cost \(C=\langle Z^{{\otimes n}}\rangle\), the gradient has mean zero and a variance that decays exponentially:</p>
<div class="formula">\[ \mathbb{{E}}[\partial_\theta C] = 0, \qquad \operatorname{{Var}}[\partial_\theta C] \in O(b^{{-n}}),\; b>1 . \]</div>
<p>The lecture's PennyLane run (10 layers of random \(R_X/R_Y/R_Z\) + CZ ladder, 100 random initialisations per size):</p>
<table class="plain mtab"><thead><tr><th>qubits</th><td>2</td><td>4</td><td>6</td><td>8</td><td>10</td></tr></thead><tbody><tr><th>Var</th>{bprow}</tr></tbody></table>
<p>A straight-line fit of \(\ln\operatorname{{Var}}\) on \(n\) has slope <b>{k['bp_slope']:.3f}</b>, i.e. the variance is multiplied by \(e^{{{k['bp_slope']:.3f}}}={k['bp_factor_per_qubit']:.3f}\)
per extra qubit. Each shot of \(\langle Z^{{\otimes n}}\rangle\) is \(\pm1\), so \(m\) shots estimate it with standard error about \(1/\sqrt m\). To see a gradient of typical size
\(\sqrt{{\operatorname{{Var}}}}\) above that noise needs</p>
<div class="formula">\[ m \gtrsim \frac{{1}}{{\operatorname{{Var}}}} \quad\Rightarrow\quad n=50:\; \operatorname{{Var}}\approx{sci(k['bp_var_50'])},\; m\approx{sci(k['bp_shots_50'], 0)}\ \text{{shots (extrapolated)}} . \]</div>
<p><b>Reading accuracy differences.</b> With 120 test samples at 90 % accuracy, \(\mathrm{{SE}}\approx\sqrt{{0.9\cdot0.1/120}}\approx0.027\): a 2-point “improvement” is inside the noise.
Use repeated splits and paired tests (McNemar, Wilcoxon) before claiming anything.</p>'''
    see = f'''
<p><b>Barren plateau, measured and extrapolated.</b> Red dots: the lecture's measurements. Dashed line: the straight-line fit carried beyond 10 qubits (an
extrapolation, not a measurement). Slide to see how many shots a single gradient would need.</p>
<div class="sw-box" id="w-bp"><div class="controls"><label>qubits <input type="range" id="bp-n" min="2" max="60" step="1" value="10"> <b id="bp-n-lab"></b></label></div>
<div class="plot" id="bp-plot"></div><p class="note" id="bp-out"></p></div>
'''
    return chapter(6, "ch6", "2018–2025", "The reality check", "वास्तविकता की जाँच",
                   "A reviewer in 2023 opens her fifth manuscript of the month titled “Quantum machine learning outperforms deep learning for crop disease detection”. "
                   "The quantum model scores 96 %, the CNN 88 %. She scrolls to the methods: one random split, an untuned CNN, a simulator. She starts writing.",
                   plain, maths, see,
                   flow("story_claim", "Five questions to ask of any quantum-beats-classical claim") +
                   misc("“Barren plateaus just need a better optimiser.” The problem is not the optimiser: the gradient is exponentially small and is buried in shot "
                        "noise. No optimiser can follow a signal it cannot measure. The cures are structural: small, local, problem-shaped circuits."))


# ------------------------------------------------------------------------------------------ Part III
IMPACT = [
    ("Fertiliser chemistry", "उर्वरक रसायन",
     "Textbook molecules only. Hands-on C: VQE reproduces the exact H₂ energy; classical computers do these exactly in a blink.",
     "Error-corrected logical qubits growing from one or a few towards tens; small chemistry demonstrations on them.",
     "The long-term prize: simulating nitrogenase's FeMoco cluster (Reiher et al. 2017) to find cheaper ammonia catalysts. A fault-tolerant-era goal (2030s and beyond).",
     "Ammonia fertiliser is made by the Haber–Bosch process at high temperature and pressure, using a significant share of the world's energy. Bacteria do the same at "
     "field temperature with nitrogenase. Its FeMoco cluster is too strongly correlated for exact classical simulation; Reiher et al. (2017) estimated that a fault-tolerant "
     "quantum computer could resolve its reaction mechanism, if enough logical qubits exist. In the model used in Hands-on C this is {femoco} qubits, whose state would need "
     "about 10<sup>{femexp}</sup> bytes classically. A cheaper catalyst would matter more to Indian agriculture than any quantum classifier.", "handson.html#hc"),
    ("Farm optimisation", "अनुकूलन",
     "Toy problems: QAOA and annealers solve 6-qubit crop plans (Hands-on A); classical solvers handle real sizes far better.",
     "Honest benchmarks of QAOA and annealers against classical solvers on real canal-command, crop-mix and cold-chain problems; quantum-inspired classical solvers usable now.",
     "No exponential speed-up is known for most hard optimisation problems; expect at most modest (often quadratic-type) gains.",
     "Crop allocation, irrigation rotation and truck routing are QUBO problems: yes/no choices with penalties for broken rules (Lucas 2014). They map directly onto qubits, "
     "which makes them the most natural near-term test bed. But mapping onto qubits is not the same as solving faster; the lecture lists this as a research question for "
     "Indian groups, with classical solvers as the baseline to beat.", "handson.html#ha"),
    ("Sensing (groundwater, soil)", "क्वांटम संवेदन",
     "Single quantum sensors (atomic clocks, magnetometers, gravimeters) are established instruments. Entangled sensor networks: none in the field.",
     "Sensing &amp; metrology is one of the four NQM hubs. Watch for small entangled sensor networks and learning directly from their quantum signals.",
     "Networks of entangled sensors whose data are processed as quantum data: the case where theory most clearly favours quantum learning.",
     "Quantum sensing is the most practical arm of the quantum story today. For groundwater and soil, precision gravimetry and magnetometry are the relevant tools "
     "(lecture: research questions). Case study 2 simulated an entangled network of quantum gravimeters: quantum learning beat seven tuned classical models in all "
     "{cs2n} settings, but only while each qubit kept about 92 % coherence at 16 qubits, and no such network exists yet.", "cases.html#cs2"),
    ("Security", "साइबर सुरक्षा",
     "Post-quantum cryptography standards published (NIST FIPS 203, 204, 205, August 2024); migration has begun.",
     "Migrating banking, payments, government and agricultural-market platforms to post-quantum algorithms, before large machines exist.",
     "Shor's algorithm breaks RSA and elliptic-curve cryptography; data recorded today could be decrypted then.",
     "Of all the impacts this one is certain in direction and already under way, because the threat does not need the machine to exist yet: encrypted data stolen today "
     "can be stored and decrypted later (“harvest now, decrypt later”). The response is classical: new algorithms that quantum computers are not known to break.", "#ch3"),
    ("Weather and climate", "मौसम पूर्वानुमान",
     "Small quantum models tested on weather data. Case study 1: on Vidarbha ET₀ and Niño-3.4 the classical models win.",
     "Hybrid use for sub-problems and parameter tuning (Tennie et al. 2023); quantum circuits trained on idealised flows (Jaderberg et al. 2024).",
     "Quantum algorithms for differential equations might one day speed up the dynamical core of a model, if data input/output can be solved.",
     "Weather is a big-data problem, so reading petabytes in and out of a quantum computer is the bottleneck (Tennie, Laizet, Lloyd &amp; Magri 2023). Jaderberg et al. (2024) "
     "trained quantum circuits to reproduce global stream-function dynamics at 4° resolution and to solve the barotropic vorticity equation. Expect hybrid use, not a "
     "“quantum IMD model” soon. Our own test on Vidarbha data is Case study 1.", "cases.html#cs1"),
    ("Learning from farm data", "डेटा से सीखना",
     "Quantum models match but do not beat tuned classical models (Hands-on B, Case study 3; Bowles et al. 2024).",
     "Few-label niches (20–50 labelled field samples, e.g. a new disease), quantum kernels, and honest replications of published claims.",
     "No general advantage is promised for classical data; dequantisation and simulability results limit it.",
     "This is where most agricultural QML papers sit (the CQ box of Chapter 5), and where the evidence is weakest. The useful contribution for Indian researchers today is "
     "domain knowledge plus honest benchmarking: bring the farm problem, the data and the statistics.", "handson.html#hb"),
]


def impact_table():
    k = K
    rows, details = [], []
    for i, (dom, dhi, today, nxt, ft, detail, link) in enumerate(IMPACT):
        rows.append(f'<tr data-imp="{i}" tabindex="0"><th>{dom}<br>{hi(dhi)}</th><td class="h-now">{today}</td><td class="h-next">{nxt}</td><td class="h-ft">{ft}</td></tr>')
        det = detail.format(femoco=k["femoco_qubits"], femexp=round(__import__("math").log10(k["femoco_bytes"])), cs2n=k["cs2_n_settings"])
        details.append(f'<div class="imp-detail" hidden><h4>{dom} {hi(dhi)}</h4><p>{det}</p><p class="small">Go deeper: <a href="{link}">{link}</a></p></div>')
    return (f'<div class="sw-box" id="w-impact"><table class="plain wide imp"><thead><tr><th>Area</th><th>Today (NISQ)</th><th>Next 5–10 years: what to watch (not a promise)</th>'
            f'<th>Fault-tolerant era (2030s and beyond)</th></tr></thead><tbody>{"".join(rows)}</tbody></table>{"".join(details)}</div>')


def ch7():
    k = K
    plain = f'''
<p>Impact depends on the time scale, and most confusion about quantum technology comes from mixing them up. Three horizons:</p>
<ul><li><b>Today (NISQ).</b> Small, noisy machines. Real but narrow uses: quantum sensors, post-quantum security, teaching and research. Quantum ML and optimisation run,
but on toy sizes and without beating good classical methods.</li>
<li><b>The next 5–10 years.</b> Error correction has crossed the threshold (Chapter 4), so the work is engineering at scale. What to watch: the number of good
<i>logical</i> qubits, honest benchmarks on real problems, and the first sensor networks. Nobody can promise dates.</li>
<li><b>The fault-tolerant era.</b> Thousands of logical qubits: Shor's algorithm, and chemistry such as nitrogen fixation. The lecture places this in the 2030s and beyond.</li></ul>
<p>The table in <i>See it</i> places six areas on these horizons. Two lessons stand out. First, the biggest agricultural prize is not a quantum classifier but
{term("fertiliser chemistry", "उर्वरक रसायन")}, and it belongs to the fault-tolerant era. Second, the most certain impact is in security, and it is already happening
without any large quantum computer, because the defence (post-quantum cryptography) is classical.</p>
<p><b>India's opportunity.</b> The National Quantum Mission funds people as well as hardware. Applied researchers in agriculture, climate, health and finance can supply
what quantum hardware needs most: real problems, real data and honest baselines. Careers named in the lecture: quantum software developer, algorithm and applications
scientist, quantum-hardware engineer and post-quantum-security engineer, in NQM hubs, start-ups, IT services and research labs. Research questions you can start next
month: QUBO models of real farm decisions, few-label learning with quantum kernels, replication of published agri-QML claims, quantum-inspired classical methods,
and {term("remote sensing", "सुदूर संवेदन")} and sensing problems.</p>'''
    maths = rf'''
<p><b>A farm rule as a QUBO.</b> Two crops, choose exactly one (from the lecture guide): profit 5 for crop 1, 3 for crop 2, {term("penalty", "दंड")} 10 for breaking the rule.</p>
<div class="formula">\[ E(x_1,x_2) = -5x_1 - 3x_2 + 10\,(x_1+x_2-1)^2, \qquad E(0,0)=10,\; E(1,0)=-5,\; E(0,1)=-3,\; E(1,1)=2 . \]</div>
<p>The lowest energy is the best legal plan. Substituting \(x=(1-z)/2\) gives an Ising Hamiltonian for QAOA or an annealer. Hands-on A does this for 2 plots × 3 crops =
6 qubits, {k['ha_n_plans']} plans, of which {k['ha_n_feasible']} obey every rule.</p>
<p><b>Scale of the chemistry prize.</b> The FeMoco model of Reiher et al. (2017) has 54 electrons in 54 orbitals: {k['femoco_qubits']} qubits, whose state vector would need
\(16\cdot2^{{{k['femoco_qubits']}}}\approx{sci(k['femoco_bytes'])}\) bytes. Running the needed deep circuits requires error-corrected logical qubits, not NISQ devices.</p>
<p><b>Size of the search speed-up.</b> Grover's quadratic gain turns \(N\) checks into about \(\tfrac{{\pi}}{{4}}\sqrt N\): \(N=10^6\to{k['grover_steps']}\). Useful, but no match for the
exponential gains people often imagine, and a fault-tolerant machine's slower clock eats part of it.</p>'''
    see = f'''
<p><b>The impact map.</b> Click a row for the story behind it and a link to the session or case study that tests it.</p>
{impact_table()}'''
    return chapter(7, "ch7", "today → 2030s", "The impact map: today, tomorrow and later", "प्रभाव का मानचित्र: आज, कल और आगे",
                   "Back to Sunita in Wardha. Which of her three questions could a quantum computer answer, and when? The honest answer is different for each: "
                   "her fertiliser bill is a 2030s question, her crop plan a research question for this decade, and her bank's security a question for this year.",
                   plain, maths, see,
                   misc("“Quantum computers will make all farm AI faster soon.” The near-term impact is in sensing and security; for learning from ordinary farm data "
                        "the evidence so far is a tie at best. Chemistry, the biggest prize, needs fault-tolerant machines."))


def score_rows():
    k = K
    hb, cs3 = k["hb"], k["cs3"]
    c4 = __import__("json").load(open(Path(__file__).resolve().parents[1] / "results" / "s3_keys.json"))["cs4"]
    vw = k["cs1_vqr_wins"]
    vtxt = " and ".join(f"{w['task'].replace('_h', ' ').replace('Akola', 'Akola')}-day lead +{w['gain']:.2f} %" for w in vw)
    R = [
        ("tie", "Hands-on A", "QAOA crop allocation (Qiskit, 6 qubits)", "Exact simulator; illustrative profits",
         f"At depth p = 3 the rule-obeying plans appear in <b>{pc(k['ha_p3_feasible'], 0)}</b> of {inr(k['ha_depth'][2]['shots'])} shots (random guessing: "
         f"{pc(k['ha_random_feasible'], 0)}), and the best plan, <b>{e(k['ha_opt_plan'])}</b> (Rs {int(k['ha_opt_profit'])}k), is the most likely outcome.",
         f"Brute force checks all {k['ha_n_plans']} plans instantly and finds the same plan. It works; no speed-up at this size.", "handson.html#ha"),
        ("lose", "Hands-on B", "Variational classifier, rice or jute (PennyLane, 4 qubits)", "Real data (Crop Recommendation), exact simulator",
         f"VQC <b>{f(hb['VQC (4 qubits, 2 layers)'])}</b>, quantum kernel {f(hb['Quantum-kernel SVM'])}, VQC without entanglement {f(hb['VQC without entanglement'])}; "
         f"random forest <b>{f(hb['Random forest'])}</b>, RBF-SVM {f(hb['SVM (RBF kernel)'])}, logistic regression {f(hb['Logistic regression'])} (mean of {k['hb_n_splits']} splits).",
         "Competitive, not better. Removing entanglement changed little.", "handson.html#hb"),
        ("tie", "Hands-on C", "VQE for H₂ and N₂ (PennyLane, 4 and 12 qubits)", "Exact simulator",
         f"H₂ ground-state energy within <b>{scih(k['hc_h2_err'])} Ha</b> of the exact value; N₂ (12 qubits) within {abs(k['hc_n2_err']) * 1000:.1f} mHa.",
         "Agrees with exact classical diagonalisation, which is instant at this size. The point is the method, not an advantage.", "handson.html#hc"),
        ("lose", "Case study 1", "Quantum reservoir (QRC) vs 10 models, Vidarbha ET₀ and Niño-3.4", "Real data (NASA POWER, NOAA), simulator",
         f"QRC best on <b>{k['cs1_qrc_wins']} of {k['cs1_n_tasks']}</b> tasks; mean rank <b>{k['cs1_qrc_rank']}th of {k['cs1_n_models']}</b>. Random forest and SVR lead.",
         f"{pc(k['cs1_esp_fail'], 0)} of random QRC settings failed the echo-state (fading-memory) test.", "cases.html#cs1"),
        ("lose", "Case study 1", "Variational quantum regressor (VQR) vs best classical", "Real data, simulator",
         f"VQR best on <b>{len(vw)} of {k['cs1_n_tasks']}</b> tasks ({vtxt.replace('_', ' ')} lower RMSE), mean rank <b>{k['cs1_vqr_rank']}th of {k['cs1_n_models']}</b>.",
         "Two narrow wins of about 1 %, neither significant (Diebold–Mariano p = "
         + " and ".join(f"{w['dm_p']:.2f}" for w in __import__('json').load(open(Path(__file__).resolve().parents[1] / 'results' / 's3_keys.json'))['cs1']['vqr_wins'])
         + ", recomputed on the case-studies page). "
         "It failed badly at the 1-day lead.", "cases.html#cs1"),
        ("tie", "Case study 1", "QRC vs LSTM", "Real data, simulator",
         f"{k['cs1_vs_lstm'][0]} wins, {k['cs1_vs_lstm'][1]} losses (Holm p = {k['cs1_vs_lstm'][2]:.1f}).",
         f"A tie, with <b>{k['cs1_w_ratio']:.0f}× fewer trained weights</b> ({int(k['cs1_w_qrc'])} vs {inr(k['cs1_w_lstm'])}) and no gradient training.", "cases.html#cs1"),
        ("win", "Case study 1", "QRC vs its classical twin (echo-state network)", "Real data, simulator",
         f"QRC better on <b>{k['cs1_vs_esn'][0]} of {k['cs1_n_tasks']}</b> tasks (Holm p = {scih(k['cs1_vs_esn'][2])}).",
         "A like-for-like win: a quantum reservoir beats a classical reservoir of the same design, though not the best classical models.", "cases.html#cs1"),
        ("win", "Case study 2A", "Entangled network of quantum gravimeters", "Simulated quantum data; no such network exists yet",
         f"Quantum learning beats the best of 7 tuned classical models in <b>{k['cs2_n_wins']} of {k['cs2_n_settings']}</b> settings ({k['cs2_n_sig']} with McNemar p &lt; 0.01). "
         f"16 qubits, 64 shots: <b>{pc(k['cs2_16_64'][0])}</b> vs {pc(k['cs2_16_64'][1])}. Shots needed for 80 % accuracy: "
         f"{k['cs2_shot_ratio']['4']:.1f}×, {k['cs2_shot_ratio']['8']:.1f}×, {k['cs2_shot_ratio']['16']:.1f}× fewer at 4, 8, 16 qubits.",
         "Quantum data is where theory predicts an advantage. It vanishes below about 92 % coherence per qubit at 16 qubits.", "cases.html#cs2"),
        ("lose", "Case study 2B", "Replica of a published hybrid QNN on EuroSAT", "Real images, simulator",
         f"The paper's 92 % was <b>not reproduced</b>: {pc(k['cs2b_qnn'])}. The same classical CNN trained with Adam: {pc(k['cs2b_cnn_adam'])}; an ordinary modern CNN: <b>{pc(k['cs2b_cnn_modern'])}</b>.",
         "The published gap came from an under-trained classical baseline.", "cases.html#cs2"),
        ("win", "Case study 3", "QCNN vs a 26-weight CNN on crop images", "Real images (EuroSAT, beans), simulator",
         f"QCNN better on <b>{k['cs3_beats_cnn26']} of {k['cs3_n_tasks']}</b> tasks; bean spot vs rust {k['cs3_spot_rust'][0]:.1f} vs {k['cs3_spot_rust'][1]:.1f} % "
         f"(p = {k['cs3_spot_rust'][2]:.3f}, {k['cs3_spot_rust'][3]} of 10 repeats).",
         f"Because tiny ReLU CNNs sometimes collapse to guessing one class. The QCNN also reproduced Hur, Kim &amp; Park (2022): {k['cs3_mnist']:.1f} % and {k['cs3_fashion']:.1f} %.", "cases.html#cs3"),
        ("tie", "Case study 3", "QCNN vs a 44-weight CNN", "Real images, simulator",
         f"Level on average over {k['cs3_n_tasks']} tasks; the CNN wins crop vs forest.", "A slightly larger tiny CNN catches up.", "cases.html#cs3"),
        ("lose", "Case study 3", "QCNN vs logistic regression with 9 weights", "Real images, simulator",
         f"Logistic regression on the same 8 PCA numbers beats the QCNN on <b>{k['cs3_lr_beats']} of {k['cs3_n_tasks']}</b> tasks; an ordinary CNN on full images wins on all {k['cs3_small_beats']}.",
         "The simplest baseline is the one most often left out of published comparisons.", "cases.html#cs3"),
        ("win", "Case study 4", "QCNN vs a 26-weight CNN on potato field photos", "Real field photos (Mendeley, Shabrina et al. 2024), simulator",
         f"QCNN better on <b>{c4['beats26']} of {len(c4['two'])}</b> two-class tasks ({c4['sig26']} significant), by up to {c4['gain26_max']:.1f} points of balanced accuracy.",
         f"Reliability again: {c4['stuck26']} of {c4['runs']} tiny-CNN runs got stuck guessing one class; no QCNN run did.", "cases.html#cs4"),
        ("tie", "Case study 4", "QCNN vs a 44-weight CNN on potato photos", "Real field photos, simulator",
         f"No significant difference on any of {len(c4['two'])} tasks; the largest gap, {c4['lbf44_diff']:.1f} points, has p = {c4['lbf44_p']:.2f}.",
         f"The slightly larger CNN still got stuck in {c4['stuck44']} of {c4['runs']} runs.", "cases.html#cs4"),
        ("lose", "Case study 4", "QCNN vs logistic regression and an ordinary CNN, potato photos", "Real field photos, simulator",
         f"Logistic regression on the same 8 numbers beats the QCNN on <b>{c4['lr_beats']} of {len(c4['two'])}</b> tasks (p &le; {c4['lr_p_max']:.3f}). "
         f"All 7 classes: QCNN <b>{c4['s_q']:.1f} %</b>, logistic regression {c4['s_lr']:.1f} %, fine-tuned EfficientNet <b>{c4['s_ft']:.1f} %</b> balanced accuracy.",
         f"The dataset itself had {c4['cleaning']['conflicting_label_copies']} photos filed under two labels; cleaning came before any model.", "cases.html#cs4"),
    ]
    mean = lambda key: sum(v[key] for v in cs3.values()) / len(cs3)
    m4 = lambda key: sum(v[key] for v in c4["two"].values()) / len(c4["two"])
    chart = [
        {"label": "Hands-on B · VQC vs random forest", "short": "HB · VQC vs RF", "q": 100 * hb["VQC (4 qubits, 2 layers)"], "c": 100 * hb["Random forest"], "qname": "VQC", "cname": "Random forest", "v": "lose"},
        {"label": "Case study 2A · sensors, 16 qubits, 64 shots", "short": "CS2A · sensors", "q": 100 * k["cs2_16_64"][0], "c": 100 * k["cs2_16_64"][1], "qname": "Quantum (trained)", "cname": "Best of 7 classical", "v": "win"},
        {"label": "Case study 2B · EuroSAT replica", "short": "CS2B · EuroSAT", "q": 100 * k["cs2b_qnn"], "c": 100 * k["cs2b_cnn_modern"], "qname": "Hybrid QNN", "cname": "Modern CNN", "v": "lose"},
        {"label": "Case study 3 · QCNN vs CNN-26 (6-task mean)", "short": "CS3 · vs CNN-26", "q": mean("QCNN-SU4"), "c": mean("CNN-26 paper"), "qname": "QCNN", "cname": "CNN-26", "v": "win"},
        {"label": "Case study 3 · QCNN vs CNN-44 (6-task mean)", "short": "CS3 · vs CNN-44", "q": mean("QCNN-SU4"), "c": mean("CNN-44 paper"), "qname": "QCNN", "cname": "CNN-44", "v": "tie"},
        {"label": "Case study 3 · QCNN vs logistic regr. (6-task mean)", "short": "CS3 · vs log. regr.", "q": mean("QCNN-SU4"), "c": mean("LogReg"), "qname": "QCNN", "cname": "Logistic regression", "v": "lose"},
        {"label": "Case study 4 · QCNN vs CNN-26 (6-task mean)", "short": "CS4 · vs CNN-26", "q": m4("q"), "c": m4("c26"), "qname": "QCNN", "cname": "CNN-26", "v": "win"},
        {"label": "Case study 4 · QCNN vs CNN-44 (6-task mean)", "short": "CS4 · vs CNN-44", "q": m4("q"), "c": m4("c44"), "qname": "QCNN", "cname": "CNN-44", "v": "tie"},
        {"label": "Case study 4 · QCNN vs logistic regr. (6-task mean)", "short": "CS4 · vs log. regr.", "q": m4("q"), "c": m4("lr"), "qname": "QCNN", "cname": "Logistic regression", "v": "lose"},
    ]
    return R, chart


def ch8():
    k = K
    R, chart = score_rows()
    nv = {v: sum(r[0] == v for r in R) for v in ("win", "tie", "lose")}
    vlab = {"win": "Quantum wins", "tie": "Tie", "lose": "Quantum loses"}
    trs = "".join(f'<tr data-v="{v}"><td><span class="vd {v}">{vlab[v]}</span></td><td><a href="{link}"><b>{who}</b></a><br>{what}<br><span class="small">{lab}</span></td>'
                  f'<td>{num}</td><td>{note}</td></tr>' for v, who, what, lab, num, note, link in R)
    K["_score"] = {"n_rows": len(R), "chart": chart, "counts": nv}
    plain = f'''
<p>The speaker did not stop at reading papers. Over the workshop's three hands-on sessions and four case studies the same question was put to quantum models on
farm and climate problems, with tuned classical baselines, repeated runs and statistical tests. Here is every comparison, including the ones that went badly for
quantum. Out of {len(R)} head-to-head comparisons: <b>{nv['win']} quantum wins, {nv['tie']} ties and {nv['lose']} losses</b>.</p>
<ul><li><b>Where quantum lost</b>: on ordinary data, against the best classical models. The rice/jute VQC ({f(k['hb']['VQC (4 qubits, 2 layers)'])} vs {f(k['hb']['Random forest'])} for a
random forest), the quantum reservoir on Vidarbha weather (best on {k['cs1_qrc_wins']} of {k['cs1_n_tasks']} tasks), the EuroSAT replica (92 % claimed, {pc(k['cs2b_qnn'])} reproduced),
and the QCNN against plain logistic regression.</li>
<li><b>Where it tied</b>: small optimisation and chemistry problems that it solves correctly but that classical methods solve instantly; and the quantum reservoir
against an LSTM, with {k['cs1_w_ratio']:.0f}× fewer trained weights, which is a genuine efficiency result.</li>
<li><b>Where it won</b>: against classical models of the same small design: the quantum reservoir beat an echo-state network, and the quantum CNN beat a 26-weight CNN on {k['cs3_beats_cnn26']} of {k['cs3_n_tasks']} crop-image tasks (bean spot vs rust {k['cs3_spot_rust'][0]:.1f} % vs {k['cs3_spot_rust'][1]:.1f} %, p = {k['cs3_spot_rust'][2]:.2f}), because it always trains while tiny CNNs often get stuck. And, most clearly, on <b>quantum data</b>: a simulated network
of entangled gravimeters, {pc(k['cs2_16_64'][0])} vs {pc(k['cs2_16_64'][1])}, in all {k['cs2_n_settings']} settings tested. That machine does not exist yet.</li></ul>
<p>This pattern is exactly what the theory of Chapter 6 predicts. It is also the message of the talk's title: beyond the hype, quantum machine learning is a
real research field with a clear map of where to look, and agricultural and climate researchers can help draw that map.</p>'''
    maths = rf'''
<p><b>How a comparison was judged.</b> Accuracy differences are read against their standard error \(\sqrt{{p(1-p)/n}}\) and tested with paired tests over repeated
splits or seeds: McNemar's test on the same test points, Wilcoxon signed-rank with Holm correction across competitors, Diebold–Mariano for forecasts.
Case study 1 ranks {k['cs1_n_models']} models on {k['cs1_n_tasks']} tasks: each model gets rank 1–{k['cs1_n_models']} on each task (1 = lowest RMSE); the mean rank is</p>
<div class="formula">\[ \bar r_m = \frac{{1}}{{T}}\sum_{{t=1}}^{{T}} r_{{m,t}}, \qquad T = {k['cs1_n_tasks']} ,\]</div>
<p>and Friedman's test checks whether the models differ at all before pairwise comparisons. Mean ranks: {", ".join(f"{m} {r:.2f}" for m, r in sorted(k['cs1_mean_rank'].items(), key=lambda x: x[1]))}.</p>
<p><b>Shots as sample size.</b> In Case study 2A the fair comparison is accuracy for a fixed shot budget: the quantum learner sees entangled readings, the classical
models see the same number of ordinary readings. The gain grows with network size, as theory predicts for quantum data.</p>'''
    see = f'''
<p><b>The scoreboard.</b> Filter by verdict. Each row links to the session or case study where you can rerun it. The chart shows the comparisons measured in accuracy
(coloured: quantum model; grey: classical comparison).</p>
<div class="sw-box" id="w-score"><div class="controls seg-row"><span class="seg">
<button type="button" class="on" data-filter="all">All ({len(R)})</button><button type="button" data-filter="win">Quantum wins ({nv['win']})</button>
<button type="button" data-filter="tie">Ties ({nv['tie']})</button><button type="button" data-filter="lose">Quantum loses ({nv['lose']})</button></span>
<span class="small" id="score-count"></span></div>
<div class="plot" id="score-plot"></div>
<div class="table-scroll"><table class="plain wide score"><thead><tr><th>Verdict</th><th>Study</th><th>Numbers</th><th>Why</th></tr></thead><tbody>{trs}</tbody></table></div></div>
<div class="grid2 figs">{img("story_B_model_comparison.png", "Hands-on B: test accuracy, mean ± SD over 5 random splits (80 train / 120 test), rice vs jute from four weather and soil features.")}
{img("story_A_quality_vs_depth.png", "Hands-on A: QAOA quality against circuit depth p (6 qubits, 4096 shots); deeper circuits put more probability on rule-obeying plans.")}</div>'''
    return chapter(8, "ch8", "2026, this workshop", "What we found when we tried it", "जब हमने स्वयं आज़माया",
                   "Nagpur, December 2026. Six notebooks, eleven forecasting models, three crop-image datasets and one simulated sensor network later, the speaker "
                   "puts every result in one table, the wins and the losses side by side.",
                   plain, maths, see,
                   misc("“A quantum model that loses to a random forest is a failed experiment.” A careful negative result is a contribution: it tells others where not to "
                        "spend scarce quantum hardware time, and replication studies of inflated claims are publishable and valuable."))


# ------------------------------------------------------------------------------------------ epilogue: timeline + take-home
THREADS = [("phys", "Physics", "#1F5C8B"), ("alg", "Ideas & algorithms", "#C0632B"), ("hw", "Hardware", "#5B8C1A"),
           ("qml", "Quantum ML", "#6A4C93"), ("pol", "India & society", "#B8860B")]
EVENTS = [
    ("phys", 1900, "Planck: energy comes in quanta", "Max Planck explains black-body radiation by assuming that energy is exchanged in packets. The start of quantum physics.", "#ch1"),
    ("phys", 1905, "Einstein: light comes in quanta", "The photoelectric effect explained by packets of light (photons).", "#ch1"),
    ("phys", 1925, "Heisenberg: matrix mechanics", "The first complete form of quantum mechanics. The UN's 2025 Year of Quantum marks its centenary.", "#ch1"),
    ("phys", 1926, "Schrödinger: the wave equation", "The equation that governs how amplitudes change in time.", "#ch1"),
    ("phys", 1935, "EPR paper; Schrödinger names entanglement", "Einstein, Podolsky and Rosen argue that quantum mechanics is incomplete; Schrödinger calls the linked states <i>entanglement</i>.", "#ch1"),
    ("phys", 1964, "Bell's inequality", "John Bell shows that “hidden instructions” and quantum entanglement make different, testable predictions.", "#ch1"),
    ("phys", 1982, "Aspect's Bell tests", "Alain Aspect's experiments violate Bell's inequality: nature is not locally classical.", "#ch1"),
    ("phys", 2022, "Nobel Prize: entangled photons", "Aspect, Clauser and Zeilinger, for experiments with entangled photons and Bell tests.", "#ch1"),
    ("alg", 1980, "Benioff: a quantum computer model", "Paul Benioff describes a computer that runs by quantum mechanics.", "#ch2"),
    ("alg", 1981, "Feynman: simulate nature with nature", "Richard Feynman's talk (published 1982, Int. J. Theor. Phys. 21:467): to simulate nature, build a quantum machine.", "#ch2"),
    ("alg", 1985, "Deutsch: universal quantum computer", "David Deutsch defines a universal quantum computer (Proc. R. Soc. A 400:97).", "#ch3"),
    ("alg", 1992, "Deutsch–Jozsa algorithm", "The first problem a quantum computer solves with one query where exact classical methods need many.", "#ch3"),
    ("alg", 1994, "Shor: factoring", "A large quantum computer could factor big numbers quickly, breaking RSA and elliptic-curve cryptography.", "#ch3"),
    ("alg", 1995, "Shor: quantum error correction", "The first quantum error-correcting code: fragile qubits can be protected.", "#ch4"),
    ("alg", 1996, "Grover: quantum search", "A quadratic speed-up for unstructured search: about √N steps instead of N.", "#ch3"),
    ("hw", 1995, "Cirac–Zoller: ion-trap quantum computer", "A concrete design using trapped ions and lasers.", "#ch4"),
    ("hw", 2001, "Shor's algorithm factors 15", "Vandersypen et al. (Nature 414:883) run Shor's algorithm on a liquid NMR machine: 15 = 3 × 5.", "#ch4"),
    ("hw", 2011, "D-Wave One", "A commercial quantum annealer: a special-purpose machine for optimisation (QUBO), not a universal computer.", "#ch4"),
    ("hw", 2016, "IBM puts 5 qubits on the cloud", "Anyone can run circuits on real quantum hardware through a browser.", "#ch4"),
    ("hw", 2017, "Qiskit", "IBM's open-source quantum software library (used in Hands-on A).", "#ch4"),
    ("hw", 2018, "Preskill names the NISQ era", "Noisy intermediate-scale quantum: tens to thousands of qubits without full error correction (Quantum 2:79).", "#ch4"),
    ("hw", 2019, "Sycamore, 53 qubits", "Google's processor runs a random-circuit sampling task claimed to be beyond classical supercomputers (Nature 574:505); classical methods later narrowed the gap.", "#ch4"),
    ("hw", 2024, "Willow: below threshold", "Announced December 2024, published Nature 2025 (638:920): bigger surface codes give fewer logical errors, about 2.1× per step.", "#ch4"),
    ("hw", 2025, "Nobel Prize: quantum circuits", "Clarke, Devoret and Martinis, for macroscopic quantum tunnelling and energy quantisation in an electric circuit, the physics of superconducting qubits.", "#ch4"),
    ("qml", 2009, "HHL algorithm", "Harrow, Hassidim and Lloyd: solving linear systems exponentially faster, under strict conditions (PRL 103:150502).", "#ch5"),
    ("qml", 2013, "Quantum algorithms for ML", "Lloyd, Mohseni and Rebentrost propose quantum algorithms for supervised and unsupervised learning (arXiv:1307.0411).", "#ch5"),
    ("qml", 2014, "Quantum SVM, VQE and QAOA", "Rebentrost et al. (quantum support vector machine), Peruzzo et al. (VQE) and Farhi et al. (QAOA): the year the NISQ-friendly ideas arrived.", "#ch5"),
    ("qml", 2017, "Quantum machine learning review", "Biamonte et al., Nature 549:195: the field's first big review.", "#ch5"),
    ("qml", 2018, "Barren plateaus; quantum circuit learning", "McClean et al. find vanishing gradients in random circuits; Mitarai et al. propose quantum circuit learning.", "#ch6"),
    ("qml", 2019, "Parameter shift, quantum kernels, dequantisation", "Schuld et al. (gradients on hardware), Havlíček et al. (quantum-enhanced feature spaces), and Tang's classical algorithm matching a quantum recommendation algorithm.", "#ch6"),
    ("qml", 2021, "The power of data", "Huang et al. (Nat. Commun. 12:2631): classical models with data can match quantum models, and when they cannot.", "#ch6"),
    ("qml", 2022, "Advantage in learning from experiments", "Huang et al. (Science 376:1182): exponentially fewer experiments when quantum data is kept quantum; shown on hardware.", "#ch6"),
    ("qml", 2024, "Benchmarking quantum classifiers", "Bowles, Ahmed and Schuld: on 160 datasets, out-of-the-box classical models beat 12 popular quantum classifiers.", "#ch6"),
    ("qml", 2025, "Trainable often means simulable", "Cerezo et al. (Nat. Commun. 16:7907): circuits provably free of barren plateaus can often be simulated classically.", "#ch6"),
    ("qml", 2026, "This workshop: our own scoreboard", "Three hands-on sessions and four case studies, every result reported: wins, ties and losses.", "#ch8"),
    ("pol", 2023, "National Quantum Mission", "Approved 19 April 2023: Rs 6003.65 crore, 2023–24 to 2030–31, four thematic hubs.", "#ch4"),
    ("pol", 2024, "Post-quantum cryptography standards", "NIST publishes FIPS 203, 204 and 205 (August 2024).", "#ch3"),
    ("pol", 2025, "Year of Quantum; QpiAI-Indus", "The UN's International Year of Quantum Science and Technology; QpiAI unveils the 25-qubit QpiAI-Indus in Bengaluru (April).", "#ch4"),
]


def timeline_html():
    btns = '<button type="button" class="on" data-thread="all">All threads</button>' + "".join(
        f'<button type="button" data-thread="{t}" style="--tc:{c}">{n}</button>' for t, n, c in THREADS)
    return (f'<div class="sw-box tlw" id="w-time"><div class="controls seg-row"><span class="seg">{btns}</span></div>'
            f'<div id="tl-svg" class="sw tl-svg"></div><div class="tl-nav"><button class="btn ghost sm" type="button" id="tl-prev">◀ Earlier</button>'
            f'<span class="tl-count" id="tl-count"></span><button class="btn ghost sm" type="button" id="tl-next">Later ▶</button></div>'
            f'<div id="tl-panel" class="tl-panel"></div></div>')


def epilogue():
    k = K
    return f'''<section class="part" id="epilogue">
{part_head("epilogue-h", "Epilogue", "Take-home messages", "उपसंहार: मुख्य संदेश", "Five sentences to remember, the whole story on one timeline, and where to go next.")}
<div class="box key"><div class="box-title">Five take-home messages · {hi("पाँच मुख्य संदेश")}</div><ol>
<li><b>Why quantum:</b> nature is not classical, and simulating it exactly hits a 2<sup>n</sup> wall. Qubits use superposition, interference and entanglement;
measurement is sampling ({hi("मापन = प्रतिचयन")}).</li>
<li><b>Why QML:</b> machine learning is linear algebra on huge vectors and a quantum state is a huge vector. The first exponential promises came with fine print;
today's QML is small hybrid circuits trained by classical computers.</li>
<li><b>Reality:</b> data loading, barren plateaus, dequantisation and fair benchmarks mean that on ordinary farm and climate data quantum ML <b>matches but does not
beat</b> good classical models. Our own scoreboard agrees.</li>
<li><b>Impact:</b> sensing and post-quantum security now; optimisation and few-label learning as research questions this decade; fertiliser chemistry in the
fault-tolerant era. The clearest learning advantage is on <b>quantum data</b>.</li>
<li><b>Your edge:</b> domain knowledge plus honest benchmarking. Bring the farm problem, the data and the statistics.</li></ol></div>
<h2 id="timeline">The whole story on one timeline <span class="chap-hi">{hi("समय-रेखा")}</span></h2>
<p>Every dated event on this page, 1900–2026. Filter a thread, click a dot, or step through with the buttons. (The years before 1980 are compressed.)</p>
{timeline_html()}
<h2 id="next">Where to go next <span class="chap-hi">{hi("आगे कहाँ जाएँ")}</span></h2>
<table class="plain wide qtab"><tbody>
<tr><td><a href="basics.html"><b>Session 1 · Building blocks</b></a></td><td>Qubits, gates, measurement as sampling, interference and entanglement, step by step, with code.</td></tr>
<tr><td><a href="handson.html"><b>Session 2 · QML in practice</b></a></td><td>The three hands-on notebooks: <a href="handson.html#ha">A · QAOA crop allocation</a>, <a href="handson.html#hb">B · rice or jute classifier</a>, <a href="handson.html#hc">C · VQE fertiliser chemistry</a>. All run in Google Colab.</td></tr>
<tr><td><a href="cases.html"><b>Case studies</b></a></td><td><a href="cases.html#cs1">1 · quantum reservoir vs 10 models on Vidarbha weather</a>, <a href="cases.html#cs2">2 · where QML wins (quantum sensors) and a failed replication</a>, <a href="cases.html#cs3">3 · QCNN vs CNN on crop images</a>.</td></tr>
<tr><td><a href="quiz.html"><b>Quiz</b></a></td><td>Check yourself: twelve of the questions come from this page.</td></tr>
<tr><td><a href="index.html"><b>Course home</b></a></td><td>The plan for the session and all materials.</td></tr></tbody></table>
<h2 id="sources">Sources</h2><ul class="refs">{REFS}</ul>
<p class="small">How this page was made: every number was read from the speaker's results files (L1 lecture, Hands-on A–C, Case studies 1–3) or computed by
<code>scripts/story_precompute.py</code> (Qiskit {k['versions']['qiskit']}, exact StatevectorSampler with a fixed seed, for the qubit and interference widgets),
and written into the text by <code>scripts/story_page.py</code>. Sunita is an illustrative farmer; the profit numbers of Hands-on A are illustrative. Simulated and
real data are labelled in every comparison.</p></section>'''


REFS = "".join(f"<li>{r}</li>" for r in [
    "Aaronson, S. (2015). Read the fine print. <i>Nature Physics</i> 11:291–293.",
    "Arute, F. et al. (2019). Quantum supremacy using a programmable superconducting processor. <i>Nature</i> 574:505–510.",
    "Bell, J.S. (1964). On the Einstein Podolsky Rosen paradox. <i>Physics</i> 1:195–200.",
    "Biamonte, J. et al. (2017). Quantum machine learning. <i>Nature</i> 549:195–202.",
    "Bowles, J., Ahmed, S. &amp; Schuld, M. (2024). Better than classical? The subtle art of benchmarking quantum machine learning models. arXiv:2403.07059.",
    "Cerezo, M. et al. (2021). Variational quantum algorithms. <i>Nature Reviews Physics</i> 3:625–644.",
    "Cerezo, M. et al. (2025). Does provable absence of barren plateaus imply classical simulability? <i>Nature Communications</i> 16:7907.",
    "Deutsch, D. (1985). Quantum theory, the Church–Turing principle and the universal quantum computer. <i>Proc. R. Soc. A</i> 400:97–117.",
    "Department of Science &amp; Technology (2023). Cabinet approves National Quantum Mission. dst.gov.in/node/7008.",
    "Farhi, E., Goldstone, J. &amp; Gutmann, S. (2014). A quantum approximate optimization algorithm. arXiv:1411.4028.",
    "Feynman, R.P. (1982). Simulating physics with computers. <i>International Journal of Theoretical Physics</i> 21:467–488.",
    "Google Quantum AI and collaborators (2025). Quantum error correction below the surface code threshold. <i>Nature</i> 638:920–926.",
    "Grover, L.K. (1996). A fast quantum mechanical algorithm for database search. <i>Proc. STOC</i>, 212–219.",
    "Harrow, A.W., Hassidim, A. &amp; Lloyd, S. (2009). Quantum algorithm for linear systems of equations. <i>Physical Review Letters</i> 103:150502.",
    "Havlíček, V. et al. (2019). Supervised learning with quantum-enhanced feature spaces. <i>Nature</i> 567:209–212.",
    "Huang, H.-Y. et al. (2021). Power of data in quantum machine learning. <i>Nature Communications</i> 12:2631.",
    "Huang, H.-Y. et al. (2022). Quantum advantage in learning from experiments. <i>Science</i> 376:1182–1186.",
    "Jaderberg, B. et al. (2024). Potential of quantum scientific machine learning applied to weather modeling. <i>Physical Review A</i>.",
    "Lloyd, S., Mohseni, M. &amp; Rebentrost, P. (2013). Quantum algorithms for supervised and unsupervised machine learning. arXiv:1307.0411.",
    "Lucas, A. (2014). Ising formulations of many NP problems. <i>Frontiers in Physics</i> 2:5.",
    "McClean, J.R. et al. (2018). Barren plateaus in quantum neural network training landscapes. <i>Nature Communications</i> 9:4812.",
    "Mitarai, K., Negoro, M., Kitagawa, M. &amp; Fujii, K. (2018). Quantum circuit learning. <i>Physical Review A</i> 98:032309.",
    "NIST (2024). FIPS 203, 204 and 205: post-quantum cryptography standards.",
    "Peruzzo, A. et al. (2014). A variational eigenvalue solver on a photonic quantum processor. <i>Nature Communications</i> 5:4213.",
    "Preskill, J. (2018). Quantum computing in the NISQ era and beyond. <i>Quantum</i> 2:79.",
    "QpiAI (2025). QpiAI announces dawn of quantum era in India with 25 qubit quantum computer. Business Wire, 15 April 2025.",
    "Rebentrost, P., Mohseni, M. &amp; Lloyd, S. (2014). Quantum support vector machine for big data classification. <i>Physical Review Letters</i> 113:130503.",
    "Reiher, M., Wiebe, N., Svore, K.M., Wecker, D. &amp; Troyer, M. (2017). Elucidating reaction mechanisms on quantum computers. <i>PNAS</i> 114:7555–7560.",
    "Schuld, M., Bergholm, V., Gogolin, C., Izaac, J. &amp; Killoran, N. (2019). Evaluating analytic gradients on quantum hardware. <i>Physical Review A</i> 99:032331.",
    "Schuld, M. &amp; Petruccione, F. (2021). <i>Machine Learning with Quantum Computers</i>. Springer.",
    "Shor, P.W. (1994). Algorithms for quantum computation: discrete logarithms and factoring. <i>Proc. FOCS</i>, 124–134.",
    "Tang, E. (2019). A quantum-inspired classical algorithm for recommendation systems. <i>Proc. STOC</i>, 217–228.",
    "Tennie, F., Laizet, S., Lloyd, S. &amp; Magri, L. (2023). Quantum computers for weather and climate prediction: the good, the bad, and the noisy. <i>Bull. Amer. Meteor. Soc.</i>",
    "Vandersypen, L.M.K. et al. (2001). Experimental realization of Shor's quantum factoring algorithm using nuclear magnetic resonance. <i>Nature</i> 414:883–887.",
    "The speaker's own materials: L1 lecture deck and results; Hands-on A–C notebooks and results; Case studies 1–3 (reports, notebooks, results), GHRCE Nagpur, December 2026.",
])


# ------------------------------------------------------------------------------------------ page CSS (own block)
CSS = r"""
<style>
.hi{font-family:"Kohinoor Devanagari","Noto Sans Devanagari","Nirmala UI","Mangal",sans-serif;color:#5a3d8a}
.hi-svg{font-family:"Kohinoor Devanagari","Noto Sans Devanagari","Nirmala UI","Mangal",sans-serif}
.chap-hi{display:block;font-size:18px;font-weight:600;margin-top:2px}.part-hi{font-size:.62em;font-weight:600;margin-left:8px}
h2 .chap-hi{font-size:17px}
.hero-hi{font-size:20px;margin:4px 0 10px;color:#E3D7F5}.hero-hi .hi{color:#E3D7F5}
.talk{font-size:14px;color:#cfd8dc;margin:8px 0 0}.talk .hi{color:#E3D7F5}
.part-sub{color:var(--grey);margin-top:-4px}
.scene{font-size:17px;border-left:4px solid var(--rust);padding:6px 0 6px 14px;background:#FBF7F2}
article.chap{margin-top:40px;scroll-margin-top:10px}article.chap h2{margin-top:.15em;border-top:0;padding-top:0}
.chap-no{color:var(--rust);font-weight:700;font-size:12px;letter-spacing:.08em;text-transform:uppercase;border-top:3px solid var(--navy);padding-top:14px}
figure.ill{margin:14px 0 16px}figure.ill svg{width:100%;height:auto;display:block;font-family:"Segoe UI",system-ui,-apple-system,Roboto,sans-serif}
figure.ill img{max-width:100%;height:auto;display:block;margin:0 auto;border:1px solid var(--line)}
figure.ill figcaption{font-size:13.5px;color:var(--grey);margin-top:4px}
.grid2.figs{align-items:start}.grid2.mf .box{margin:8px 0}
.lens-all{font-size:14px;margin:10px 0 4px;display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.lens-all button,.seg button{border:1px solid var(--navy);background:#fff;color:var(--navy);border-radius:4px;padding:4px 10px;cursor:pointer;font:600 13px "Segoe UI",system-ui,sans-serif;margin:0 2px 2px 0}
.lens-all button.on,.seg button.on{background:var(--navy);color:var(--lime)}
.lens-tabs{display:flex;gap:2px;border-bottom:2px solid var(--line);margin:10px 0 10px}
.lens-tabs button{background:none;border:0;border-bottom:3px solid transparent;margin-bottom:-2px;padding:7px 14px;cursor:pointer;font:600 14.5px "Segoe UI",system-ui,sans-serif;color:var(--grey)}
.lens-tabs button.on{color:var(--navy);border-bottom-color:var(--rust)}.lens-tabs button:hover{color:var(--navy)}
.sw-box{border:1px solid var(--line);border-radius:8px;padding:10px 14px 8px;margin:12px 0 16px;background:#fff}
.sw-box .controls{display:flex;flex-wrap:wrap;gap:8px 22px;align-items:center;margin-bottom:6px}
.sw-box input[type=range]{width:240px;vertical-align:middle}
.sw{margin:4px 0;overflow-x:auto}.sw-svg{width:100%;height:auto;display:block;max-width:760px}
.sw-quad .sw-svg{max-width:520px}
.sw-lab{font:600 14px "Segoe UI",system-ui,sans-serif;fill:var(--navy)}.sw-ax{font:12.5px "Segoe UI",system-ui,sans-serif;fill:var(--grey)}
.sw-num{font:12px "Segoe UI",system-ui,sans-serif;fill:var(--navy)}
.quad-code{font:700 30px "Segoe UI",system-ui,sans-serif}.quad-cell{cursor:pointer}.quad-cell:hover rect{fill:var(--cream)}
.quad-cell.on rect{fill:#F4F0FA;stroke-width:4}
.quad-wrap{display:grid;grid-template-columns:minmax(0,520px) minmax(0,1fr);gap:18px;align-items:center}
p.note{font-size:14.5px;background:var(--cream);padding:8px 12px;border-radius:5px;margin:6px 0}p.note:empty{display:none}
.small{font-size:13px;color:var(--grey)}
table.mtab{margin:8px 0;font-size:14px}table.mtab th,table.mtab td{text-align:center;padding:4px 12px}
table.qtab td:first-child{width:300px}
table.imp{font-size:13.5px}table.imp tbody tr{cursor:pointer}table.imp tbody tr:hover{background:var(--cream)}
table.imp tbody tr.on{outline:2.5px solid var(--rust);outline-offset:-2px;background:#FBF7F2}
table.imp th:first-child{width:150px}table.imp tbody th{text-align:left;color:var(--navy)}
table.imp td.h-now{border-left:4px solid var(--teal)}table.imp td.h-next{border-left:4px solid #B8860B}table.imp td.h-ft{border-left:4px solid var(--violet,#6A4C93)}
.imp-detail{border-top:1px solid var(--line);margin-top:8px;padding-top:4px}.imp-detail h4{color:var(--navy);margin:8px 0 4px;font-size:17px}
.table-scroll{overflow-x:auto}
table.score{font-size:13.5px}table.score td:first-child{white-space:nowrap}
.vd{display:inline-block;font-weight:700;font-size:12px;padding:2px 8px;border-radius:3px;border:1.5px solid}
.vd.win{color:var(--teal);border-color:var(--teal)}.vd.tie{color:#8A6A00;border-color:#B8860B}.vd.lose{color:var(--red);border-color:var(--red)}
.seg-row{justify-content:space-between}
.tl-svg .sw-svg{max-width:none;min-width:760px}.tl-thread{font:600 13px "Segoe UI",system-ui,sans-serif}.tl-dot{cursor:pointer}
#w-time .seg button[data-thread]:not([data-thread=all]){border-color:var(--tc);color:var(--tc)}
#w-time .seg button.on[data-thread]:not([data-thread=all]){background:var(--tc);color:#fff}
.tl-nav{display:flex;gap:10px;align-items:center;justify-content:space-between;margin:4px 0}.tl-count{font-size:13px;color:var(--grey)}
.tl-nav .btn{padding:5px 12px;font-size:13px;color:var(--navy);border-color:var(--navy)}
.tl-panel{min-height:96px;border-top:1px solid var(--line);padding-top:4px}.tl-panel h4{margin:2px 0 4px;color:var(--navy);font-size:18px}
.tl-when{font-size:12.5px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:var(--grey);margin-top:6px}
.tl-panel p{margin:4px 0}
.katex{font-size:1.06em}.formula{overflow-x:auto;overflow-y:hidden}.formula .katex-display{margin:.3em 0}
@media (max-width:900px){.quad-wrap{grid-template-columns:1fr}.sw-box input[type=range]{width:170px}table.qtab td:first-child{width:auto}
 table.imp{display:block;overflow-x:auto}table.score{min-width:760px}figure.ill svg{min-width:640px}figure.ill{overflow-x:auto}}
</style>"""


def side_nav():
    a = [f'<nav id="side"><a class="brand" href="index.html"><img src="assets/avyagraha_logo_white.png" alt="Avyagraha">'
         f'<b>The story<br><span>{e(META["short"])}</span></b></a>', '<a class="nbh" href="#top">Overview</a>',
         '<a class="nbh" href="#prologue">Prologue · three hard questions</a>',
         '<div class="grp">Part I · Why quantum</div>']
    t1 = [("ch1", "1 · Nature is not classical"), ("ch2", "2 · Feynman's challenge"), ("ch3", "3 · The first algorithms"), ("ch4", "4 · Building the machine")]
    t2 = [("ch5", "5 · Two roads meet"), ("ch6", "6 · The reality check")]
    t3 = [("ch7", "7 · The impact map"), ("ch8", "8 · What we found")]
    a += [f'<a href="#{i}">{e(t)}</a>' for i, t in t1]
    a += ['<div class="grp">Part II · Why QML</div>'] + [f'<a href="#{i}">{e(t)}</a>' for i, t in t2]
    a += ['<div class="grp">Part III · Impact</div>'] + [f'<a href="#{i}">{e(t)}</a>' for i, t in t3]
    a += ['<div class="grp">Epilogue</div>', '<a href="#epilogue">Take-home messages</a>', '<a href="#timeline">Timeline 1900–2026</a>',
          '<a href="#next">Where to go next</a>', '<a href="#sources">Sources</a>',
          '<div class="grp">More</div>', '<a href="index.html">Course home</a>', '<a href="story.html">The story</a>',
          '<a href="basics.html">Session 1 · Building blocks</a>', '<a href="handson.html">Session 2 · QML in practice</a>',
          '<a href="cases.html">Case studies</a>', '<a href="quiz.html">Quiz</a>',
          f'<a href="{S.SITE}" target="_blank" rel="noopener">Avyagraha · aviqlabs.com</a></nav>']
    return "".join(a)


def build():
    K.clear()
    K.update(json.loads((ROOT / "results" / "story_keys.json").read_text(encoding="utf-8")))
    hero = f'''<header class="hero" id="top"><div class="wrap">
 <div class="hero-top"><a href="{S.SITE}" target="_blank" rel="noopener"><img src="assets/avyagraha_logo_white.png" alt="Avyagraha" class="hero-logo"></a>
 <div><div class="kicker">{S.PROGRAMME}</div>
 <h1>The story: why quantum, why quantum machine learning, and what impact</h1>
 <div class="hero-hi">{hi("कहानी: क्वांटम क्यों, क्वांटम मशीन लर्निंग क्यों, और इसका प्रभाव")}</div></div></div>
 <p class="lead">A Vidarbha farmer's three questions lead to three of the hardest problems in computing. This page tells how physicists concluded that only a quantum
 machine could simulate nature, how machine learning and quantum computing met, what the evidence of the last seven years says, and what happened when we tested
 quantum models on farm and climate data ourselves. Every chapter reads three ways: in plain words, as maths, or as an interactive picture.</p>
 <p class="talk">Opening of the talk “{e(S.TOPIC)}” · {hi(S.TOPIC_HI)}</p>
 <div class="person">{S.AUTHOR}<small>{S.ROLE}, {S.FIRM} · <a href="{S.SITE}" target="_blank" rel="noopener">www.aviqlabs.com</a></small></div>
 <div class="cta"><a class="btn" href="#part1">Part I · Why quantum</a><a class="btn" href="#part2">Part II · Why QML</a><a class="btn" href="#part3">Part III · Impact</a>
 <a class="btn ghost" href="#ch8">The scoreboard</a><a class="btn ghost" href="quiz.html">Quiz</a></div>
</div></header>'''
    p1 = (f'<section class="part" id="part1">{part_head("part1-h", "Part I", "Why quantum?", "क्वांटम क्यों?", "1900–2025: from a strange new physics to real, noisy machines. About 15 minutes.")}'
          f'{ch1()}{ch2()}{ch3()}{ch4()}</section>')
    p2 = (f'<section class="part" id="part2">{part_head("part2-h", "Part II", "Why quantum machine learning?", "क्वांटम मशीन लर्निंग क्यों?", "2009–2025: a promising marriage, and a hard look at the evidence. About 10 minutes.")}'
          f'{ch5()}{ch6()}</section>')
    p3 = (f'<section class="part" id="part3">{part_head("part3-h", "Part III", "Impact", "प्रभाव", "What it changes for farms, climate, security and India, and what our own tests showed. About 10 minutes.")}'
          f'{ch7()}{ch8()}</section>')
    body = f'''{hero}<div class="wrap">
<div class="howto"><strong>How to use this page.</strong> Read it as a story from top to bottom (about 35 minutes), or jump to a part. In each chapter choose
<b>In plain words</b>, <b>The maths</b> or <b>See it</b>. The interactive pictures use numbers from the speaker's own runs; simulated and real results are labelled.
The chapters lead into <a href="basics.html">Session 1</a>, <a href="handson.html">Session 2</a> and the <a href="cases.html">case studies</a>.</div>
{prologue()}{p1}{p2}{p3}{epilogue()}
</div>'''
    score = {"n_rows": K["_score"]["n_rows"], "chart": K["_score"]["chart"]}
    data = (f'<script>window.STORY_EVENTS = {json.dumps([dict(t=t, y=y, title=ti, text=tx, link=ln, linktext="the chapter") for t, y, ti, tx, ln in EVENTS], ensure_ascii=False)};\n'
            f'window.STORY_THREADS = {json.dumps(THREADS, ensure_ascii=False)};\nwindow.STORY_SCORE = {json.dumps(score)};</script>\n')
    kx = "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/"
    scripts = (f'<link rel="stylesheet" href="{kx}katex.min.css">\n<script src="{kx}katex.min.js"></script>\n<script src="{kx}contrib/auto-render.min.js"></script>\n'
               '<script src="assets/plotly.min.js"></script>\n<script src="assets/flowchart.js"></script>\n<script src="assets/story_data.js"></script>\n'
               + data + '<script src="assets/story_flows.js"></script>\n<script src="assets/story_widgets.js"></script>\n'
               '<script>document.addEventListener("DOMContentLoaded",()=>{if(window.renderMathInElement)renderMathInElement(document.querySelector("main"),'
               '{delimiters:[{left:"\\\\[",right:"\\\\]",display:true},{left:"\\\\(",right:"\\\\)",display:false}],throwOnError:false});});</script>\n')
    out = page_shell(f"The story · {META['title']} · GHRCE VAANI · Avyagraha",
                     "Why quantum computing, why quantum machine learning, and what impact for agriculture and climate: a story with maths, interactive widgets and an honest scoreboard.",
                     side_nav(), CSS + body, "", scripts)
    (DOCS / META["page"]).write_text(out, encoding="utf-8")
    print(f"docs/{META['page']}: {len(out) / 1e6:.2f} MB, {len(EVENTS)} timeline events, {K['_score']['n_rows']} scoreboard rows")


if __name__ == "__main__":
    build()
