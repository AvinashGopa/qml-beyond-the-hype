"""Case studies page docs/cases.html: "Beyond the hype, tested: three honest head-to-heads".

    python common/sitebuild.py s3            (calls build())

Before the page is written, build() refreshes
  results/s3_keys.json + docs/assets/s3_data.js   (scripts/s3_export.py: every number, read from the speaker's result files)
  docs/assets/fig/s3_*.png + docs/assets/s3_*.pdf (scripts/s3_assets.py: the speaker's figures, decks, CS3 report, CS2 guide)
  results/s3_quiz.json                             (scripts/s3_quiz.py)
The four notebooks are built separately (scripts/s3_notebooks.py: header/footer, CS1 executed, local paths scrubbed).
Text placeholders [[name]] are filled from the exported numbers; no number on the page is typed by hand.
"""
import base64
import hashlib
import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "common"))
sys.path.insert(0, str(ROOT / "scripts"))
import shared as S  # noqa: E402
from sitebuild import COLAB, DOCS, flow_block, md, page_shell, render_code, render_md  # noqa: E402

META = {"key": "s3", "page": "cases.html", "title": "Beyond the hype, tested: four honest head-to-heads",
        "hi": "केस अध्ययन: प्रचार की कसौटी", "short": "Four honest head-to-heads"}
e = html.escape
V = {}
KATEX = "https://cdnjs.cloudflare.com/ajax/libs/KaTeX/0.16.11/"


def hi(en, hindi):
    return f'{en} (<span class="hi" lang="hi">{hindi}</span>)'


def T(s):
    """Fill [[name]] placeholders from V; fail loudly on a missing number."""
    def rep(m):
        if m.group(1) not in V:
            raise KeyError(m.group(1))
        return str(V[m.group(1)])
    return re.sub(r"\[\[([\w.]+)\]\]", rep, s)


def fig(name, caption, alt=None, wide=True):
    src = f"assets/fig/{name}.png"
    return (f'<figure class="s3fig{" wide" if wide else ""}"><a href="{src}" target="_blank" rel="noopener">'
            f'<img src="{src}" alt="{e(alt or re.sub("<[^>]+>", "", caption))}" loading="lazy"></a>'
            f'<figcaption>{caption} <span class="small">Click to enlarge.</span></figcaption></figure>')


def F(name, caption):
    return flow_block(name, caption)


def set_values(K):
    k1, k2, k3, k4 = K["cs1"], K["cs2"], K["cs3"], K["cs4"]
    V.update({
        "c4.files": f'{k4["cleaning"]["files"]:,}', "c4.conf": k4["cleaning"]["conflicting_label_copies"], "c4.same": k4["cleaning"]["same_class_copies"],
        "c4.kept": f'{k4["cleaning"]["kept"]:,}', "c4.groups": k4["cleaning"]["near_duplicate_groups"],
        "c4.b26": k4["beats26"], "c4.sig26": k4["sig26"], "c4.sig44": k4["sig44"], "c4.lr": k4["lr_beats"], "c4.lrp": f'{k4["lr_p_max"]:.3f}',
        "c4.g26": k4["gain26_max"], "c4.lbf": k4["lbf44_diff"], "c4.lbfp": f'{k4["lbf44_p"]:.2f}',
        "c4.st26": k4["stuck26"], "c4.st44": k4["stuck44"], "c4.stq": k4["stuckq"], "c4.runs": k4["runs"],
        "c4.sq": k4["s_q"], "c4.sqpix": k4["s_qpix"], "c4.sq16": k4["s_q16"], "c4.s331": k4["s_c331"], "c4.slr": k4["s_lr"], "c4.s51": k4["s_c51"],
        "c4.sprobe": k4["s_probe"], "c4.ssmall": k4["s_small"], "c4.sft": k4["s_ft"], "c4.sftacc": k4["s_ft_acc"], "c4.paper": k4["paper_acc"],
        "c1.cd": f'{k1["cd"]:.2f}', "c1.chi2": f'{k1["friedman_chi2"]:.1f}', "c1.qrc_rank": f'{k1["rank"]["QRC"]:.2f}',
        "c1.rf_rank": f'{k1["rank"]["RF"]:.2f}', "c1.svr_rank": f'{k1["rank"]["SVR"]:.2f}', "c1.vqr_rank": f'{k1["rank"]["VQR"]:.2f}',
        "c1.lstm_rank": f'{k1["rank"]["LSTM"]:.2f}', "c1.esn_rank": f'{k1["rank"]["ESN"]:.2f}',
        "c1.qrc_place": k1["qrc_place"], "c1.vqr_place": k1["vqr_place"], "c1.qrc_wins": k1["qrc_task_wins"], "c1.svrf": k1["sv_rf_wins"],
        "c1.svr_w": k1["wins"]["SVR"], "c1.rf_w": k1["wins"]["RF"], "c1.vqr_w": k1["wins"]["VQR"], "c1.gbm_w": k1["wins"]["GBM"], "c1.mlp_w": k1["wins"]["MLP"],
        "c1.gap_min": k1["qrc_gap_min"], "c1.gap_max": k1["qrc_gap_max"], "c1.gap_med": k1["qrc_gap_med"],
        "c1.gap_h1_min": k1["qrc_gap_h1_min"], "c1.gap_h1_max": k1["qrc_gap_h1_max"],
        "c1.vq1_gain": f'{k1["vqr_wins"][0]["gain"]:.2f}', "c1.vq2_gain": f'{k1["vqr_wins"][1]["gain"]:.2f}',
        "c1.vq1_p": f'{k1["vqr_wins"][0]["dm_p"]:.2f}', "c1.vq2_p": f'{k1["vqr_wins"][1]["dm_p"]:.2f}',
        "c1.w_qrc": k1["w_qrc"], "c1.w_lstm": f'{k1["w_lstm"]:,}', "c1.w_esn": k1["w_esn"], "c1.w_vqr": k1["w_vqr"],
        "c1.w_min": k1["w_qrc_min"], "c1.w_max": k1["w_qrc_max"], "c1.ratio": k1["lstm_ratio"],
        "c1.esp_q": k1["esp_qrc_pct"], "c1.esp_e": k1["esp_esn_pct"], "c1.esp_qn": k1["esp_qrc_n"], "c1.esp_qt": k1["esp_qrc_tot"],
        "c1.esp_en": k1["esp_esn_n"], "c1.esp_et": k1["esp_esn_tot"],
        "c1.esn_w": k1["holm"]["ESN"]["w"], "c1.esn_l": k1["holm"]["ESN"]["l"], "c1.esn_p": f'{k1["holm"]["ESN"]["p_holm"]:.5f}',
        "c1.lstm_w": k1["holm"]["LSTM"]["w"], "c1.lstm_l": k1["holm"]["LSTM"]["l"], "c1.n_test": f'{k1["n_test_days"]:,}',
        "c2.nset": k2["n_settings"], "c2.nwin": k2["n_q_wins"], "c2.nsig": k2["n_sig"], "c2.q16": k2["q16_64"], "c2.c16": k2["c16_64"],
        "c2.gmax": k2["gain_max"], "c2.r4": k2["shots"]["4"]["ratio"], "c2.r8": k2["shots"]["8"]["ratio"], "c2.r16": k2["shots"]["16"]["ratio"],
        "c2.s16q": k2["shots"]["16"]["q"], "c2.s16c": k2["shots"]["16"]["c"],
        "c2.eta16": round(100 * k2["eta_cross"]["16"]), "c2.eta8": round(100 * k2["eta_cross"]["8"]),
        "c2.tq": k2["tilt_q"], "c2.th": round(k2["tilt_hand"]), "c2.tc": k2["tilt_c"],
        "c2.sgd": k2["b_sgd"], "c2.q25": k2["b_q25"], "c2.q50": k2["b_q50"], "c2.twin": k2["b_twin"], "c2.adam50": k2["b_adam50"],
        "c2.strong": k2["b_strong"], "c2.std": k2["b_std"], "c2.pmin": k2["b_pair_min"], "c2.pmax": k2["b_pair_max"],
        "c2.q50sd": k2["b_q50_sd"], "c2.params_q": f'{k2["b_q50_params"]:,}', "c2.params_c": f'{k2["b_sgd_params"]:,}',
        "c2.params_strong": f'{k2["b_strong_params"]:,}',
        "c3.b26": k3["beats26"], "c3.lr": k3["lr_beats"], "c3.lrsig": k3["lr_sig"], "c3.smin": f'{k3["small_min"]:.0f}', "c3.smax": f'{k3["small_max"]:.0f}',
        "c3.rq": k3["rust_q"], "c3.rc": k3["rust_c"], "c3.rp": f'{k3["rust_p"]:.3f}', "c3.rw": k3["rust_w"], "c3.hp": f'{k3["healthy_p"]:.2f}',
        "c3.mn": k3["repro_mnist"], "c3.fa": k3["repro_fashion"], "c3.lrmn": k3["repro_lr_mnist"], "c3.lrfa": k3["repro_lr_fashion"],
        "c3.c26mn": k3["repro_cnn26_mnist"], "c3.c26sd": k3["repro_cnn26_mnist_sd"],
        "c3.lp": k3["long_pasture"], "c3.lh": k3["long_healthy"], "c3.lrq": k3["long_rust_q"], "c3.lrc": k3["long_rust_c"],
        "c3.params": f'{k3["smallcnn_params"]:,}',
    })
    s = k3["summary"]
    for i, t in enumerate(k3["tasks"]):
        for m, key in [("QCNN-SU4", "q"), ("CNN-26 paper", "c26"), ("CNN-44 paper", "c44"), ("LogReg", "lr"), ("SmallCNN", "big"), ("majority", "maj")]:
            V[f"c3.t{i}.{key}"] = s[t][m]
    for i, t in enumerate(k4["tasks"]):
        for key in ("q", "qpix", "c26", "c44", "lr", "probe", "big"):
            V[f"c4.t{i}.{key}"] = k4["two"][t][key]
        V[f"c4.t{i}.lq"], V[f"c4.t{i}.lc"] = k4["long_q"][t], k4["long_c44"][t]
    for lab, d in k3["stuck"].items():
        for i, t in enumerate(k3["tasks"]):
            V[f"c3.stuck.{lab}.{i}"] = d[t]
    # Wilcoxon-Holm table rows for CS1
    rows = []
    order = ["ESN", "Persistence", "Climatology", "LSTM", "VQR", "Ridge-AR", "SVR", "MLP", "RF", "GBM"]
    names = {"ESN": "Echo state network (classical reservoir)", "LSTM": "LSTM (deep learning)", "VQR": "Variational quantum regressor",
             "Ridge-AR": "Ridge regression on lags", "SVR": "Support vector regression", "MLP": "Neural network (MLP)", "RF": "Random forest",
             "GBM": "Gradient boosting", "Persistence": "Persistence (tomorrow = today)", "Climatology": "Climatology (seasonal mean)"}
    for m in order:
        h = k1["holm"][m]
        p = h["p_holm"]
        verdict = ("QRC better" if p < 0.05 and h["w"] > h["l"] else "QRC worse" if p < 0.05 else "no significant difference")
        cls = "good" if verdict == "QRC better" else "bad" if verdict == "QRC worse" else ""
        rows.append(f'<tr><td>{names[m]}</td><td class="num">{h["w"]} / {h["l"]}</td><td class="num">{h["p_raw"]:.2g}</td>'
                    f'<td class="num">{p:.2g}</td><td class="{cls}">{verdict}</td></tr>')
    V["c1.holm_rows"] = "".join(rows)


STYLE = '''<style>
.hi{font-family:"Kohinoor Devanagari","Noto Sans Devanagari","Nirmala UI","Mangal",sans-serif;color:#5a3d8a}
.s3 h2{margin-top:1.6em}.s3 h3{margin-top:1.3em}
.s3 figure.s3fig{margin:16px 0 22px;text-align:center}
.s3 figure.s3fig img{width:100%;max-width:1000px;border:1px solid #dfe5e8;background:#fff;display:block;margin:0 auto}
.s3 figure.s3fig.narrow img{max-width:760px}
.s3 figure.s3fig figcaption{font-size:14px;color:#3d4b53;margin-top:8px;text-align:left;line-height:1.5;max-width:1000px;margin-left:auto;margin-right:auto}
.s3 .small{font-size:12.5px;color:#6b7780}
.s3 table.plain td,.s3 table.plain th{vertical-align:top}
.s3 table.cmp{font-size:14px}.s3 table.cmp td:first-child{font-weight:600;white-space:nowrap}
.s3 td.num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.s3 .good{color:#1F7A6E;font-weight:600}.s3 .bad{color:#B03A2E;font-weight:600}
.s3 .verdict{display:inline-block;padding:1px 9px;font-weight:700;border:1.5px solid;white-space:nowrap;font-size:13px}
.s3 .verdict.win{color:#1F7A6E;border-color:#1F7A6E}.s3 .verdict.lose{color:#B03A2E;border-color:#B03A2E}
.s3 .verdict.tie{color:#8a6d00;border-color:#D4A017}.s3 .verdict.nr{color:#6A4C93;border-color:#6A4C93}
.s3 .tex{overflow-x:auto;margin:10px 0;padding:6px 10px;background:#fff;border:1px dashed #cfd8dc;border-radius:6px}
.s3 .tex .katex-display{margin:.4em 0}
.s3 .lens{border-left:3px solid #1F5C8B;padding:2px 0 2px 14px;margin:14px 0}
.s3 .lens>b:first-child{display:block;color:#1F5C8B;font-size:13px;letter-spacing:.04em;text-transform:uppercase;margin-bottom:2px}
.s3 .story{font-size:16px;line-height:1.65;border-left:3px solid #C6E84B;padding-left:14px}
.s3 ol.check li{margin:4px 0}
.s3 .ex-row{display:flex;gap:16px;align-items:center;flex-wrap:wrap;font-size:14.5px;margin:10px 0}
.s3 .ex-row select{font-size:14px;padding:3px 6px;max-width:100%}
.s3 .ex-row input[type=range]{width:260px;vertical-align:middle}
.s3 .plot{height:430px;margin:6px 0}.s3 .plot.tall{height:520px}
.s3 .info{font-size:14.5px;border-top:1px solid #dfe5e8;padding-top:6px;min-height:40px;margin-bottom:14px}
.s3 details.nbdet{border:1px solid #dfe5e8;border-radius:6px;margin:12px 0 22px;background:#fff}
.s3 details.nbdet>summary{cursor:pointer;padding:10px 14px;font-weight:700;color:#0F1D26;background:#f4f7f8}
.s3 details.nbdet .nbbody{padding:6px 16px 14px}
.s3 details.longcode>summary{cursor:pointer;font-size:13.5px;color:#1F5C8B;padding:4px 0}
.s3 .nbbody .cell pre.static{max-height:520px;overflow:auto}
.s3 .nbbody figure img{max-width:100%}
.s3 .badge.colab-run{background:#EEF5E4;color:#3c5f12;border:1px solid #5B8C1A;padding:1px 8px;border-radius:4px;font-size:12.5px}
.s3 .nb-actions{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:8px 0}
@media (max-width:760px){.s3 .plot{height:380px}.s3 table.cmp td:first-child{white-space:normal}}
</style>'''


# ----------------------------------------------------------------------------------------------------------- parts
def part_intro():
    return T(r'''
<section class="part s3" id="howtoread"><div class="part-head"><span class="tag">Start here</span><h1>How to read a quantum-vs-classical claim</h1></div>
<p>Each of the four studies below began with a published or popular claim that quantum machine learning beats classical machine learning, and each
put it through the same tests. The speaker's seven-point checklist from the lecture (slide "A checklist for your next QML paper",
<span class="hi" lang="hi">शोध-पत्र जाँच-सूची</span>) is the yardstick. Use it on any paper you read.</p>
<div class="box key"><div class="box-title">A checklist for your next QML paper</div><ol class="check">
<li>Compare with <b>tuned</b> classical baselines on the same features (logistic regression, RBF-SVM, random forest, gradient boosting).</li>
<li>Repeat over <b>several splits or seeds</b>; report mean ± SD or a confidence interval.</li>
<li>Test differences statistically (e.g. McNemar's test, paired t over folds).</li>
<li>Report the <b>shot budget</b> and whether results are exact simulation, noisy simulation or hardware.</li>
<li>Ablate: no entanglement, fewer layers, a classical model with the same parameter count.</li>
<li>Count parameters and wall-clock time honestly.</li>
<li>Release code and data.</li></ol></div>
<div class="box stat"><div class="box-title">A statistician's rule (from the same slide)</div>
120 test samples at 90 % accuracy have a standard error of about
<span class="tex-inline">\(\sqrt{0.9\times0.1/120}\approx0.027\)</span>, so a "2-point improvement" is inside the noise. That is why every study below uses
several seeds, thousands of test cases and paired tests.</div>
<p>Case study 2 adds one more question to ask before anything else: <b>was the data born quantum?</b> A quantum computer that must first load a table of
weather numbers or the pixels of a photograph starts at a disadvantage; a quantum sensor that hands its signal over while it is still a quantum state does not.</p>
''' + F("s3_check", "Seven checks and one question about the data") + r'''
<div class="box warn"><div class="box-title">Common misconception</div>"Quantum computers are faster, so quantum machine learning must be more accurate."
Accuracy depends on the data, the model and how fairly the rivals were trained, not on the speed of the hardware. In every study on classical data
(weather, satellite images, leaf photos) the quantum model was matched or beaten as soon as the classical side was trained as carefully as the quantum side.</div>
</section>''')


def part_compare():
    return T(r'''
<section class="part s3" id="compare"><div class="part-head"><span class="tag">At a glance</span><h1>Four studies side by side</h1></div>
<p>All quantum models here are <b>simulated</b> on ordinary computers (exact state-vector or density-matrix simulation); none ran on quantum hardware.
The data in Case studies 1, 2B, 3 and 4 is real and public; the data in Case study 2A is simulated, because the sensor network it needs does not exist yet.</p>
<table class="plain wide cmp"><thead><tr><th></th><th>The question</th><th>Data</th><th>Quantum model</th><th>Best classical</th><th>Verdict</th></tr></thead><tbody>
<tr><td><a href="#cs1">1 · Vidarbha forecasting</a></td><td>Can a quantum reservoir forecast crop-water demand (ET₀) at 1, 3, 7 days and El Niño at 1, 3, 6 months?</td>
<td>Real: NASA POWER daily weather for six Vidarbha districts 2001–2025; NOAA Niño-3.4</td><td>6-qubit quantum reservoir (QRC); variational quantum regressor (VQR)</td>
<td>Random forest (mean rank [[c1.rf_rank]]) and SVR ([[c1.svr_rank]])</td>
<td><span class="verdict lose">quantum loses</span><br>QRC best on [[c1.qrc_wins]] of 21 tasks, [[c1.qrc_place]]th of 11; VQR nominally best on 2, not significant. QRC beats its classical twin (ESN) on [[c1.esn_w]] of 21.</td></tr>
<tr><td><a href="#cs2">2A · Quantum sensors</a></td><td>Which half of a field holds the aquifer, read from a line of quantum gravity sensors?</td>
<td>Simulated surveys (4, 8, 16 sensor qubits)</td><td>Entangled (GHZ) sensor network with trained weights</td><td>Best of 7 tuned models (LogReg, LDA, SVMs, RF, boosting, MLP)</td>
<td><span class="verdict win">quantum wins</span><br>[[c2.nwin]] of [[c2.nset]] settings, up to [[c2.r16]]× fewer shots; simulation only, needs over [[c2.eta16]] % coherence per qubit at 16 qubits.</td></tr>
<tr><td><a href="#cs2-b">2B · EuroSAT replica</a></td><td>Does the hybrid quantum CNN of Sebastianelli et al. (2022) really reach 92 % on satellite images?</td>
<td>Real: EuroSAT, 27 000 Sentinel-2 tiles, 10 land-use classes</td><td>CNN + 4-qubit circuit (hybrid)</td><td>Same CNN trained with Adam ([[c2.adam50]] %); modern CNN ([[c2.strong]] %)</td>
<td><span class="verdict nr">not reproduced</span><br>[[c2.q50]] % instead of 92 %; the classical twin trained alike wins all 3 repeats.</td></tr>
<tr><td><a href="#cs3">3 · Quantum CNN on crops</a></td><td>Does the 8-qubit QCNN of Hur, Kim &amp; Park (2022) beat a classical CNN on crop images?</td>
<td>Real: EuroSAT tiles and iBean bean-leaf photos, six yes/no tasks</td><td>8-qubit QCNN, 51 weights</td><td>Logistic regression on the same 8 numbers; ordinary CNN on the full image</td>
<td><span class="verdict win">partly wins</span><br>Beats an equally small 26-weight CNN on [[c3.b26]] of 6 tasks, significantly on both bean-disease tasks (spot vs rust [[c3.rq]] vs [[c3.rc]] %, p = [[c3.rp]]), because it always trains. <span class="verdict lose">loses</span><br>Level with a 44-weight CNN; logistic regression on the same 8 numbers beats it on all [[c3.lr]].</td></tr>
<tr><td><a href="#cs4">4 · Quantum CNN on potato disease</a></td><td>Does the same QCNN tell potato leaf diseases apart in real field photos better than a classical CNN?</td>
<td>Real: [[c4.files]] smartphone photos from Indonesian potato farms, 7 classes (Mendeley Data); [[c4.kept]] after removing duplicate and double-labelled files</td><td>8-qubit QCNN, 51 weights (7 of them, one per class, for the 7-class task)</td>
<td>Logistic regression on the same 8 numbers; fine-tuned EfficientNet-B0 on the photo ([[c4.sft]] %)</td>
<td><span class="verdict win">partly wins</span><br>Higher than an equally small 26-weight CNN on all [[c4.b26]] two-class tasks (significant on [[c4.sig26]]); never collapsed, the tiny CNNs did in [[c4.st26]] and [[c4.st44]] of [[c4.runs]] runs. <span class="verdict lose">loses</span><br>Logistic regression beats it on all [[c4.lr]]; on 7 classes [[c4.sq]] % against [[c4.sft]] %.</td></tr>
</tbody></table>
<div class="box interp"><div class="box-title">One sentence that ties them together</div>
Quantum machine learning won clearly where the data was born quantum (Case study 2A), and only while the quantum state survived. On classical data
it won partly, against classical models of the same small size: the QCNN beat a 26-weight CNN on [[c3.b26]] of 6 crop tasks (Case study 3) and on
[[c4.b26]] of 6 potato-disease tasks (Case study 4), and the quantum reservoir beat its classical twin on [[c1.esn_w]] of 21 (Case study 1). But no quantum
advantage survived fair, tuned classical baselines (weather tables, satellite images, leaf photos).</div>
</section>''')


def part_cs1():
    return T(r'''
<section class="part s3" id="cs1"><div class="part-head"><span class="tag">Case study 1 · real data</span><h1>Can a quantum reservoir computer forecast crop-water demand and El Niño?</h1></div>
<p class="small">Hindi: <span class="hi" lang="hi">फसल-जल माँग और एल नीनो का क्वांटम पूर्वानुमान</span> · slides: <a href="assets/s3_CS1_Quantum_Reservoir_slides.pdf" target="_blank" rel="noopener">CS1 deck (PDF)</a> · notebook: <a href="#nb-cs1">below</a></p>

<h2 id="cs1-story">The farm question</h2>
<div class="story">A cotton and tur farmer near Wardha has canal water on a fixed rota and a small farm pond. Whether to irrigate this week depends on
how thirsty the crop will be: the <b>reference evapotranspiration</b> ET₀ (<span class="hi" lang="hi">वाष्पोत्सर्जन</span>), the water a well-watered
reference crop would lose to the air, in millimetres per day. A good forecast of ET₀ for tomorrow, three days and a week ahead saves water and pumping.
Further out, the monsoon that refills the pond depends on <b>El Niño</b>, measured by the Niño-3.4 sea-surface temperature index.
Quantum machine learning papers often claim to beat classical models on such series. The speaker asked a plain question: on <b>real data</b>, with
<b>equally tuned</b> rivals and an <b>untouched test period</b>, does a quantum model win?</div>
''' + fig("s3_cs1_data", "<b>The data, all public and real.</b> Top: daily FAO-56 ET₀ for Nagpur from NASA POWER (MERRA-2), 2001–2025; six district headquarters are used "
          "(Nagpur, Wardha, Amravati, Akola, Yavatmal, Chandrapur). Bottom: monthly Niño-3.4 anomaly from NOAA. Models are trained, settings chosen on the "
          "validation years, and the test period (2020–2025 for ET₀, 2010–2025 for Niño-3.4) is opened once.") + r'''

<h2 id="cs1-method">The method: a quantum system that is never trained</h2>
<div class="lens"><b>In plain words</b>A variational quantum circuit is trained by gradient descent and runs into
''' + hi("barren plateaus", "बंजर पठार") + r''': the gradients vanish as qubits grow. A ''' + hi("quantum reservoir", "क्वांटम रिज़र्वॉयर") + r''' is never trained.
Each day today's value is written into one qubit; a fixed, random system of six interacting qubits stirs it together with what it still remembers of
earlier days; we measure many simple averages and fit only a <b>straight line</b> from those measurements to the forecast. The quantum dynamics supply
memory and non-linearity for free, and nothing quantum has to be optimised, which suits today's small, noisy devices.</div>
<div class="lens"><b>The maths</b>
ET₀ comes from the FAO-56 Penman–Monteith equation (Allen et al. 1998), with net radiation R<sub>n</sub>, soil heat flux G (zero for daily steps),
air temperature T, wind speed u<sub>2</sub> and vapour-pressure deficit e<sub>s</sub> − e<sub>a</sub>:
<div class="tex">\[ET_0=\frac{0.408\,\Delta\,(R_n-G)+\gamma\,\dfrac{900}{T+273}\,u_2\,(e_s-e_a)}{\Delta+\gamma\,(1+0.34\,u_2)}\]</div>
The reservoir is a transverse-field Ising ''' + hi("Hamiltonian", "हैमिल्टनी") + r''' with random couplings and random local fields (the disorder W):
<div class="tex">\[H=\sum_{i\lt j}J_{ij}\,X_iX_j+\sum_i\,(h+W_i)\,Z_i,\qquad J_{ij}\sim U\!\left[-\tfrac{J_s}{2},\tfrac{J_s}{2}\right],\quad W_i\sim U[-W,W]\]</div>
Each day qubit 0 is reset to encode the scaled input s<sub>t</sub> ∈ [0, 1], the state evolves for time τ in V slices, and after every slice the
expectation values ⟨Z<sub>i</sub>⟩ and ⟨Z<sub>i</sub>Z<sub>j</sub>⟩ are recorded (''' + hi("measurement", "मापन") + r'''):
<div class="tex">\[|\psi(s_t)\rangle=\sqrt{1-s_t}\,|0\rangle+\sqrt{s_t}\,|1\rangle,\qquad \rho\;\to\;e^{-iH\tau/V}\,\rho\,e^{iH\tau/V},\qquad
\mathbf{x}_t\in\mathbb{R}^{\,V\,n(n+1)/2}\]</div>
With n = 6 qubits that is 21 numbers per slice; V = 12 slices give 252 features. Only the read-out is trained, by ridge regression in closed form:
<div class="tex">\[\hat y_{t+h}=\mathbf{w}_h^{\top}\,[\mathbf{x}_t,\;s_t,\;\sin\phi_t,\;\cos\phi_t],\qquad \mathbf{w}_h=(X^{\top}X+\alpha I)^{-1}X^{\top}\mathbf{y}\]</div>
(φ<sub>t</sub> = day of the season). Median over the 21 tasks: [[c1.w_qrc]] trained weights ([[c1.w_min]]–[[c1.w_max]] over the tuned settings).
Accuracy is reported as RMSE and as skill over the "tomorrow = today" persistence forecast:
<div class="tex">\[\text{skill}=1-\frac{\text{MSE}_{\text{model}}}{\text{MSE}_{\text{persistence}}}\qquad(1=\text{perfect},\;0=\text{no better than persistence})\]</div>
Across the 21 tasks the models are ranked (Friedman test) and two models differ significantly when their mean ranks differ by more than the Nemenyi critical difference
<div class="tex">\[CD=q_{0.05}\sqrt{\frac{k(k+1)}{6N}}=3.219\sqrt{\frac{11\cdot 12}{6\cdot 21}}=[[c1.cd]]\qquad(k=11\text{ models},\;N=21\text{ tasks})\]</div></div>
<div class="lens"><b>See it</b>The schematic below and the interactive flowchart walk through one forecast; the <a href="#c-cs1">C1 explorer</a> lets you open any of the 21 tasks.</div>
''' + fig("s3_cs1_schematic", "<b>How the quantum reservoir works.</b> (a) daily ET₀ or monthly Niño-3.4, scaled to [0, 1]; (b) qubit q₀ is reset to encode today's value, "
          "six qubits interact through a random Ising Hamiltonian; (c) the state evolves and ⟨Z<sub>i</sub>⟩, ⟨Z<sub>i</sub>Z<sub>j</sub>⟩ are recorded at V moments; "
          "(d) only the linear ridge read-out is trained, in closed form. Exact density-matrix simulation written in NumPy (no quantum SDK).") + r'''
''' + F("s3_cs1", "Case study 1: from public weather data to a fair 11-model contest") + r'''
<h3>A fair contest</h3>
<ul><li><b>11 models.</b> Quantum: quantum reservoir (QRC), variational quantum regressor (VQR). Classical: echo state network (ESN), LSTM, MLP, random forest,
gradient boosting, SVR, ridge regression, persistence, climatology.</li>
<li><b>Same information</b> for every model (the past of the series plus the season) and the <b>same tuning budget</b>: 20 random settings each, chosen on 2017–2019 only.</li>
<li><b>21 tasks</b>: 6 sites × 3 leads (1, 3, 7 days) + Niño-3.4 at 1, 3, 6 months; [[c1.n_test]] test days per ET₀ task. <b>5 random seeds</b>;
Diebold–Mariano tests per task, Friedman and Wilcoxon–Holm tests across tasks. Test years opened <b>once</b>, after all choices were frozen.</li></ul>

<h2 id="cs1-results">The honest results</h2>
''' + fig("s3_cs1_heatmap", "<b>Who forecasts best?</b> MSE skill over persistence for every model and task; bold = best model for the task. "
          "SVR and random forest win [[c1.svrf]] of 21 tasks (SVR [[c1.svr_w]], RF [[c1.rf_w]]); gradient boosting and the MLP win one each. "
          "The quantum reservoir wins none. The variational quantum regressor is nominally best on two Akola tasks.") + r'''
<div class="box stat"><div class="box-title">The two quantum "wins", checked</div>
The variational quantum regressor (VQR) had the lowest RMSE at Akola for the 3-day and 7-day leads, ahead of random forest by [[c1.vq1_gain]] % and
[[c1.vq2_gain]] %. A Diebold–Mariano test of VQR against random forest on the same test days (loss averaged over the five seeds, as in the study) gives
<b>p = [[c1.vq1_p]] and p = [[c1.vq2_p]]</b>: neither is significant. The VQR's mean rank is [[c1.vqr_rank]] ([[c1.vqr_place]]th of 11), ahead of ridge regression,
LSTM and the QRC; on 1-day leads it is worse than persistence at every site (negative skill in the heat map).
<span class="small">(These two p-values were recomputed for this page from the study's saved test predictions, results/test/Akola_*.npz, with the study's own
Diebold–Mariano code; the study's dm_tests.csv covers only the QRC.)</span></div>
''' + fig("s3_cs1_rank", "<b>The ranking.</b> Mean rank over the 21 tasks (1 = best); Friedman χ² = [[c1.chi2]], p &lt; 10<sup>−21</sup>. Random forest ([[c1.rf_rank]]) and SVR "
          "([[c1.svr_rank]]) lead; the quantum reservoir ([[c1.qrc_rank]]) is [[c1.qrc_place]]th of 11, ahead only of the classical reservoir (ESN) and the two baselines. "
          "With the Nemenyi critical difference [[c1.cd]], the QRC is significantly behind random forest; the LSTM ([[c1.lstm_rank]]) is not.", wide=False) + r'''
''' + fig("s3_cs1_gain", "<b>How far behind?</b> Each dot is one site. Against the best tuned classical model for each task the quantum reservoir is "
          "[[c1.gap_min]]–[[c1.gap_max]] % worse in RMSE (median [[c1.gap_med]] %). It comes closest at the 1-day lead ([[c1.gap_h1_min]]–[[c1.gap_h1_max]] % for ET₀) "
          "and falls further behind at longer leads.", wide=False) + r'''
<h3 id="cs1-wins">Where the quantum model does win</h3>
<p>Paired over the 21 tasks (Wilcoxon signed-rank test, Holm-corrected for ten comparisons; file <code>wilcoxon_holm.csv</code>):</p>
<table class="plain wide"><thead><tr><th>Quantum reservoir versus</th><th>QRC better / worse (tasks)</th><th>raw p</th><th>Holm p</th><th>Reading</th></tr></thead>
<tbody>[[c1.holm_rows]]</tbody></table>
<ul><li>Like for like, the <b>tuned quantum reservoir beats the tuned classical reservoir</b> (ESN) on [[c1.esn_w]] of 21 tasks ([[c1.w_qrc]] vs [[c1.w_esn]] trained
weights, median). The deck adds: 17 of 21 even with memory-valid draws only; for ENSO this is robust, for ET₀ a very small ESN can catch up.</li>
<li>It <b>ties an LSTM</b> ([[c1.lstm_w]] better, [[c1.lstm_l]] worse) with about <b>[[c1.ratio]] times fewer trained weights</b> ([[c1.w_qrc]] vs [[c1.w_lstm]]) and no gradient descent.</li>
<li>Against SVR, random forest, gradient boosting, the MLP and ridge regression it is significantly worse.</li></ul>
''' + fig("s3_cs1_forecast", "<b>What the forecasts look like.</b> Top: Nagpur, next-day ET₀, 2024. Bottom: Niño-3.4, three months ahead. "
          "Both models under-predict the strong 2015–16 El Niño peak.") + r'''
''' + fig("s3_cs1_memory", "<b>A surprise: quantum memory can fail.</b> A useful reservoir must forget its starting state (" + hi("fading memory", "क्षीण स्मृति") + "). "
          "Strongly disordered quantum reservoirs never forget (a), so their forecasts drift by 3.5 mm/day within six years (b). "
          "[[c1.esp_q]] % of random quantum settings failed this test ([[c1.esp_qn]] of [[c1.esp_qt]]), against [[c1.esp_e]] % for the classical ESN "
          "([[c1.esp_en]] of [[c1.esp_et]]). The first run of the study missed this; the error showed up only in the test years.", wide=False) + r'''
''' + fig("s3_cs1_learning", "<b>Short records.</b> With only 2–4 years of daily data the quantum reservoir is 2nd of 10 at both 1- and 3-day leads, ahead of LSTM, "
          "boosting and MLP; only SVR or random forest are slightly better. With 19 years the classical models keep improving and the QRC slips to 5th–8th. "
          "For Niño-3.4 it needs long records.") + r'''
''' + fig("s3_cs1_noise", "<b>Shots and noise.</b> (a, b) Finite shots and gate noise do not hurt: with 10⁴ shots the error even falls by 2 % (noise acts as "
          "regularisation), but the gap to the best classical model (dashed line) stays. (c) More qubits did not help ET₀ beyond 3 qubits; a tiny 10–20-unit "
          "ESN matches the quantum reservoir on ET₀, while for Niño-3.4 the QRC stays 5.7 % better than every ESN size.") + r'''
<h3 id="cs1-limits">Limitations</h3>
<ul><li>Everything quantum is an <b>exact simulation</b>. On hardware, measuring destroys the state, so every time step would need the history to be re-run:
a hidden cost much larger than in simulation.</li>
<li>Six sites in one region and one climate index; other regions, variables or longer leads may behave differently.</li>
<li>The ESN-size sweep and the qubit sweep looked at the test period and are descriptive only.</li>
<li>The Colab notebook is a short version (one site, seed 0, five of the eleven models), so its numbers differ slightly from the 5-seed study.</li></ul>
<div class="box try" id="cs1-change"><div class="box-title">What would change the verdict</div><ul>
<li>A quantum model that beats SVR and random forest on held-out years with significant Diebold–Mariano tests at several sites, not one.</li>
<li>Evidence from <b>short-record stations</b>: the one place where the QRC was near the top (2–4 years of data). A study on automatic weather stations with
only a few years of records would test this niche directly.</li>
<li>A hardware run with an honest wall-clock and shot count, showing the memory check passed on the device.</li></ul></div>
<div class="box warn"><div class="box-title">Claim only what the evidence supports</div>
"Quantum reservoirs beat classical reservoirs" is defensible here; "quantum beats classical" is not.</div>
</section>''')


def part_cs2():
    return T(r'''
<section class="part s3" id="cs2"><div class="part-head"><span class="tag">Case study 2 · simulation + replication</span><h1>Where quantum machine learning wins: quantum sensors for groundwater</h1></div>
<p class="small">Hindi: <span class="hi" lang="hi">सिक्के का दूसरा पहलू: जहाँ क्वांटम मशीन लर्निंग जीतती है</span> · slides: <a href="assets/s3_CS2_Where_QML_Wins_slides.pdf" target="_blank" rel="noopener">CS2 deck (PDF)</a> ·
<a href="assets/s3_CS2_Presenter_Guide.pdf" target="_blank" rel="noopener">presenter's guide (PDF, 19 pages)</a> · notebooks: <a href="#nb-cs2a">Part A</a>, <a href="#nb-cs2b">Part B</a></p>

<h2 id="cs2-story">The other side of the coin</h2>
<div class="story">Case study 1 used weather tables: classical numbers in a CSV file. A quantum computer has to load them first, and loading wipes out most of
the possible gain. So the better question is not "is quantum ML better?" but "<b>for which data</b> is quantum ML better?" Picture a soil scientist in
Marathwada hunting for groundwater before a borewell is drilled. Water is mass: an aquifer that fills or empties changes local gravity very slightly, and
cold-atom ''' + hi("quantum gravimeters", "क्वांटम गुरुत्वमापी") + r''' can already sense such changes in the field (a buried tunnel found under a UK road;
the gravity change after one rainfall event at a French karst observatory). Today each sensor is read on its own. What if a line of them were
''' + hi("entangled", "क्वांटम उलझाव") + r''' and read by a trained quantum circuit while the signal is still quantum?</div>
<div class="box warn"><div class="box-title">Label first</div>Part A is a <b>simulation</b>. No entangled network of gravimeters exists yet; the study shows
what one would gain and what coherence it would need. Part B uses real satellite images.</div>

<h2 id="cs2-method">Part A · The method: two ways to read the same sensors</h2>
''' + fig("s3_cs2_field", "<b>The task.</b> 4, 8 or 16 sensor qubits on a 1-km line. Each picks up a tiny phase from the aquifer's gravity bump, plus an unknown "
          "regional tilt from the local geology. Decide: west or east? (simulated)", wide=False) + r'''
<div class="lens"><b>In plain words</b>Independent sensors each carry their own measurement noise: add up M readings and you add up M noises (the
''' + hi("standard quantum limit", "मानक क्वांटम सीमा") + r'''). Entangled sensors add their phases <b>inside</b> the quantum state before anything is measured,
so there is only one noise (the ''' + hi("Heisenberg limit", "हाइज़ेनबर्ग सीमा") + r'''). The machine-learning part chooses <b>which</b> weighted sum to form:
a weight c<sub>m</sub> for each sensor, trained on simulated surveys.</div>
<div class="lens"><b>The maths</b>For sensor m at position x<sub>m</sub>, with aquifer centre x<sub>0</sub>, depth d, amplitude A, regional offset r and tilt β:
<div class="tex">\[\phi_m=\varepsilon\Big[g(x_m)+r+\beta\big(x_m-\tfrac12\big)\Big],\qquad g(x)=\frac{A}{\big(1+((x-x_0)/d)^2\big)^{3/2}},\qquad \varepsilon=0.1\]</div>
Classical read-out, M bits per shot, η = coherence (visibility) per qubit; quantum read-out, one bit per shot from the GHZ-entangled network:
<div class="tex">\[P(b_m=1)=\tfrac12\big(1+\eta\,\sin\phi_m\big)\qquad\text{vs}\qquad P(1)=\tfrac12\Big[1+\eta^{M}\sin\Big(\sum_{m=1}^{M}c_m\phi_m+b\Big)\Big]\]</div>
With ν shots, the error of a sum of M phases scales as
<div class="tex">\[\delta\Big(\textstyle\sum_m\phi_m\Big)\;\propto\;\frac{\sqrt{M}}{\sqrt{\nu}}\;\;\text{(independent)}\qquad\text{vs}\qquad\propto\;\frac{1}{\sqrt{\nu}}\;\;\text{(entangled)}\]</div>
so the signal-to-noise ratio improves by √M and the shots needed fall by about M. The price is η<sup>M</sup>: an entangled state loses coherence M times faster.
The formula was checked against a full density-matrix simulation of the real circuit (Hadamard, CNOT chain, phase gates, dephasing, inverse chain):
difference below 10⁻¹⁵.</div>
''' + fig("s3_cs2_readout", "<b>Two ways to read the same sensors.</b> (a) Each qubit measured on its own, the bits fed to tuned classical ML. (b) Qubits entangled "
          "first; each adds a trained weight c<sub>m</sub> to its phase; the circuit adds all phases inside the quantum state and one qubit is read.", wide=False) + r'''
''' + F("s3_cs2a", "Case study 2A: independent read-out vs entangled read-out") + r'''
<h3>The rules of a fair contest</h3>
<ul><li><b>Same hardware budget:</b> same number of qubits, same sensing time, same number of shots per survey.</li>
<li><b>Same training data:</b> 4 000 simulated surveys (3 000 train, 1 000 for choosing settings), 10 000 new surveys for the test, 5 repeats.</li>
<li><b>Seven classical models</b>, each tuned on a grid: logistic regression, LDA, linear SVM, RBF-SVM, random forest, gradient boosting, neural network.
They may even train on noise-free data if that helps. The classical side gets M bits per shot; the quantum side only 1 bit.</li></ul>

<h2 id="cs2-results">Part A · The honest results: here quantum wins</h2>
''' + fig("s3_cs2_accuracy", "<b>Quantum ML is more accurate at every budget.</b> Quantum ML (violet) beats the best of seven tuned classical models (orange) in "
          "<b>all [[c2.nwin]] of [[c2.nset]] settings</b>; significant (McNemar p &lt; 0.01) in [[c2.nsig]]. With 16 qubits and 64 shots: [[c2.q16]] % vs [[c2.c16]] %.") + r'''
''' + fig("s3_cs2_shots", "<b>The same accuracy with far fewer measurements.</b> Shots needed to reach 80 % accuracy. The saving grows with the network: "
          "[[c2.r4]]× with 4 qubits, [[c2.r8]]× with 8, [[c2.r16]]× with 16 (about [[c2.s16q]] vs [[c2.s16c]] shots). Fewer shots means a faster, cheaper field survey.", wide=False) + r'''
''' + fig("s3_cs2_weights", "<b>The network learned to cancel the geology.</b> The trained weights flip the two edge sensors (q1, q16): they measure the regional "
          "tilt and subtract it, a gradiometer the network invented on its own. Hand-set weights cannot do this.", wide=False) + r'''
''' + fig("s3_cs2_tilt", "<b>Learning matters when the geology is rough.</b> With a strong regional tilt (1.5) at 16 qubits and 256 shots, hand-set quantum weights "
          "drop to [[c2.th]] %, below classical ML ([[c2.tc]] %); the trained quantum network keeps [[c2.tq]] %. Entanglement gives the sensitivity; learning keeps it useful.") + r'''
''' + fig("s3_cs2_noise", "<b>Where the advantage stops: decoherence (</b><span class=\"hi\" lang=\"hi\">विसंबद्धता</span><b>).</b> At 256 shots, 16 qubits stay ahead only "
          "while each qubit keeps above about [[c2.eta16]] % coherence; 8 qubits up to about [[c2.eta8]] %. Beyond that, classical ML wins. Try it in the "
          "<a href=\"#c-cs2\">C2 explorer</a>.", wide=False) + r'''

<h2 id="cs2-b">Part B · Replicating a published "quantum wins" paper on EuroSAT</h2>
<div class="story">The second half of the coin is a test of a widely cited result. Sebastianelli and colleagues (2022, IEEE JSTARS) reported that a hybrid
quantum CNN classifies EuroSAT satellite images of farmland (''' + hi("remote sensing", "सुदूर संवेदन") + r''', ''' + hi("land-use classification", "भूमि उपयोग वर्गीकरण") + r''')
with <b>92 %</b> accuracy against <b>83 %</b> for a classical CNN. Their code is public, so the network and its training settings could be rebuilt exactly,
run three times, and extended with the controls the paper did not have.</div>
<div class="lens"><b>The method</b>A small CNN squeezes each 64 × 64 image to 8 numbers, mapped to angles; a 4-qubit circuit
(''' + hi("hybrid quantum-classical", "संकर क्वांटम-शास्त्रीय") + r''') turns them into 16 probabilities; a last layer picks one of 10 classes:
<div class="tex">\[\boldsymbol\theta=\pi\tanh(W\mathbf{z}+\mathbf{b})\in\mathbb{R}^{8},\qquad p_k=\big|\langle k|\,U(\boldsymbol\theta)\,H^{\otimes 4}\,|0000\rangle\big|^2,\;k=0,\dots,15\]</div>
U(θ) = RY(θ<sub>0…3</sub>), six CNOTs, RY(θ<sub>4…7</sub>). The hybrid has [[c2.params_q]] trainable weights, the authors' classical CNN [[c2.params_c]].</div>
''' + F("s3_cs2b", "Case study 2B: the hybrid network, the claim and the controls") + r'''
<div class="box warn"><div class="box-title">Reading the code: the two sides were not trained alike</div><ul>
<li>Quantum model: the Adam optimiser. Classical baseline: plain SGD with learning rate 0.0002, which needs about 100 epochs just to reach 83 %.</li>
<li>The images used to decide when to stop training were the same images used for the test.</li>
<li>The code trains for 25 epochs; the paper text says 50. Both were run.</li></ul>
This is common, not fraud. But it decides who "wins", so the <b>same classical CNN was also trained the same way as the quantum one</b>.</div>
''' + fig("s3_cs2_replica", "<b>The replica, 3 repeats each.</b> Classical recipe reproduced ([[c2.sgd]] %). The quantum 92 % was <b>not reproduced</b> "
          "([[c2.q50]] ± [[c2.q50sd]] % at 50 epochs; [[c2.q25]] % at 25). The same classical CNN trained like the quantum one reaches [[c2.adam50]] %; "
          "an ordinary modern CNN with batch norm ([[c2.params_strong]] weights) [[c2.strong]] %.") + r'''
''' + fig("s3_cs2_curves", "<b>The classical recipe was just slow.</b> Orange (authors' classical recipe) creeps up over 100 epochs. With the same optimiser as "
          "the quantum model, the same CNN (teal) stays above the hybrid (violet) for most of training and finishes ahead.") + r'''
<div class="box stat"><div class="box-title">Where the quantum layer does well, and where it does not</div><ul>
<li>The circuit is a well-behaved layer: replace it by a naive softmax layer of the same shape and accuracy falls to [[c2.twin]] %.</li>
<li>It is not better than a classical CNN: the authors' CNN trained the same way beats the hybrid in all 3 repeats (by [[c2.pmin]] to [[c2.pmax]] points, McNemar p &lt; 0.03).</li>
<li>A modern CNN reaches [[c2.strong]] %, above the paper's quantum 92 %, on a laptop. The images are classical data: the same lesson as Case study 1.</li></ul></div>
<h3 id="cs2-limits">Limitations</h3>
<ul><li>Part A is a simulation with an idealised noise model (local dephasing, modelled conservatively as η<sup>M</sup>); field vibration, sensor drift and
the engineering of distributing entanglement over a kilometre are not modelled.</li>
<li>The classical side reads independent sensors; a purpose-built classical gradiometer design is a further baseline worth adding.</li>
<li>Part B used three repeats per model; the full EuroSAT replication in the slides is not a re-run of every variant in the paper.</li></ul>
<div class="box try" id="cs2-change"><div class="box-title">What would change the verdict</div><ul>
<li>Part A: a laboratory or field demonstration of an entangled gravimeter network holding more than about [[c2.eta16]] % coherence per qubit at 16 qubits;
until then the advantage is a design target, not a field result.</li>
<li>Part B: a hybrid model that beats the same classical network trained the same way, over several seeds, with a validation set separate from the test set.</li></ul></div>
</section>''')


def part_loop():
    rows = [
        ("Hands-on A · QAOA", "farm plan: 2 plots × 3 crops as a 6-variable QUBO", "|+⟩<sup>⊗6</sup>; p cost + mixer layers, 2p angles", "⟨H<sub>C</sub>⟩, then 4096 samples; COBYLA",
         "best plan most likely; brute force over 64 plans is instant"),
        ("Hands-on C · VQE", "H₂ and N₂ Hamiltonians (15 and 419 Pauli terms)", "Hartree–Fock bit-string; excitation gates (1 and 117 angles)", "⟨H⟩; gradient descent",
         "H₂ exact; N₂ 97.2 % of the correlation energy, 3.58 mHa error"),
        ("Hands-on B · VQC", "200 rows, rice or jute, 4 features", "R<sub>Y</sub> angles; 2 entangling layers, 25 parameters", "mean ⟨Z⟩; squared error; Adam",
         "0.883, below random forest 0.938 and logistic regression 0.903"),
        ("CS1 · quantum reservoir", "daily ET₀ at 6 Vidarbha sites; Niño-3.4", "input by resetting one qubit; <b>fixed</b> random Ising dynamics, nothing quantum is trained",
         "⟨Z<sub>i</sub>⟩, ⟨Z<sub>i</sub>Z<sub>j</sub>⟩ as features; ridge regression in closed form (no loop)", "best on [[c1.qrc_wins]] of 21 tasks, [[c1.qrc_place]]th of 11"),
        ("CS1 · VQR", "same series", "data re-uploading; trainable rotations + CNOTs", "⟨Z<sub>i</sub>⟩ + linear head; gradient training",
         "[[c1.vqr_place]]th of 11; nominally best on 2 of 21 tasks, not significant"),
        ("CS2A · quantum sensors", "simulated gravity phases on 4–16 sensor qubits: <b>data born quantum</b>", "encoding is the physics itself; trainable weights c<sub>m</sub>, b",
         "one bit per shot, majority vote; Adam", "<b>wins</b> [[c2.nwin]] of [[c2.nset]] settings, up to [[c2.r16]]× fewer shots; simulation only"),
        ("CS2B · hybrid QNN", "EuroSAT images, 10 classes", "CNN → 8 numbers → 4-qubit circuit", "16 probabilities (800 shots) → dense layer; Adam",
         "[[c2.q50]] %, not the published 92 %; same CNN trained alike [[c2.adam50]] %"),
        ("CS3 · QCNN", "EuroSAT and bean-leaf images → 8 PCA numbers", "R<sub>Y</sub> angles; 8-qubit QCNN, 51 parameters", "probability of one qubit; cross-entropy; Nesterov",
         "beats a 26-weight CNN on [[c3.b26]] of 6; logistic regression wins all 6"),
        ("CS4 · QCNN", "potato field photos → EfficientNet features → 8 PCA numbers", "same QCNN", "same",
         "beats a 26-weight CNN on [[c4.b26]] of 6; logistic regression wins all [[c4.lr]]; 7 classes [[c4.sq]] % vs [[c4.sft]] %"),
    ]
    body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td><td>{d}</td><td>{r}</td></tr>" for a, b, c, d, r in rows)
    return T(r'''
<section class="part s3" id="loop"><div class="part-head"><span class="tag">One idea behind all of them</span><h1>Every study on the hybrid loop of a variational quantum model</h1></div>
<p>QAOA, VQE and the VQC of the hands-ons, and the quantum models of the four case studies, are all the same loop
(''' + hi("hybrid quantum-classical", "संकर क्वांटम-शास्त्रीय") + r'''): a quantum computer prepares a state and measures it; an ordinary computer
turns the measurements into a cost and chooses new angles. Reading each study box by box shows what the quantum circuit was asked to do, and why it won or lost.
Theory notes: <a href="assets/notes_Variational_Quantum_Models.pdf" target="_blank" rel="noopener">QUBO, QAOA, VQE and VQC (PDF, 16 pages)</a> ·
<a href="assets/notes_Variational_Quantum_Models.docx" download>Word version</a> · companion notebook: <a href="#nb-loop">below</a>.</p>
''' + fig("s3_loop", "<b>The hybrid loop of a variational quantum model.</b> Boxes 2–4 run on the quantum computer (here a simulator), box 5 on an ordinary "
              "computer; the loop repeats until the cost stops improving.") + r'''
<table class="plain wide"><thead><tr><th>Study</th><th>Box 1 · input</th><th>Boxes 2–3 · encoding and trainable circuit</th><th>Boxes 4–5 · measure and optimiser</th><th>Result</th></tr></thead>
<tbody>''' + body + r'''</tbody></table>
<div class="box interp"><div class="box-title">Three lessons from the table</div><ol>
<li><b>Box 1 decides whether quantum can win.</b> The only clear win came when the data was born quantum (Case study 2A). On weather series, crop features and
photographs a tuned classical model matched or beat every variational quantum model.</li>
<li><b>Box 2 is the bottleneck for classical data.</b> Every image study first squeezed the picture into 8 numbers with a classical method, because 8 qubits
take 8 angles. Most of the useful work was then done classically, and a linear model on the same 8 numbers was enough.</li>
<li><b>Box 5 must be compared fairly.</b> Two "quantum wins" shrank once the classical side was trained as carefully (Case studies 2B, 3 and 4). The real strength
of the QCNN is reliability: with the same tiny number of weights it never collapsed to one class.</li></ol></div>
<p class="small">Note: the quantum reservoir of Case study 1 is not variational in the strict sense (its circuit is fixed and only the read-out is trained); the
variational regressor of the same study is the true variational model.</p>
</section>''')


def part_cs4():
    tasks = V_TASKS4
    rows = "".join(f"<tr><td>{e(t)}</td><td class='num'><b>{V[f'c4.t{i}.q']}</b></td><td class='num'>{V[f'c4.t{i}.c26']}</td><td class='num'>{V[f'c4.t{i}.c44']}</td>"
                   f"<td class='num'>{V[f'c4.t{i}.lr']}</td><td class='num'>{V[f'c4.t{i}.probe']}</td><td class='num'>{V[f'c4.t{i}.big']}</td></tr>"
                   for i, t in enumerate(tasks))
    table = ('<table class="plain wide"><thead><tr><th>Task (balanced accuracy, %, mean of 10 repeats)</th><th>QCNN, 51</th><th>CNN, 26</th><th>CNN, 44</th>'
             f'<th>Logistic regression, 9</th><th>Linear probe, 1 280 features</th><th>Ordinary CNN, photo (3 repeats)</th></tr></thead><tbody>{rows}</tbody></table>')
    return T(r'''
<section class="part s3" id="cs4"><div class="part-head"><span class="tag">Case study 4 · real field photos</span><h1>Can a quantum CNN recognise potato leaf diseases in field photos?</h1></div>
<p class="small">Hindi: <span class="hi" lang="hi">क्या क्वांटम CNN खेत की तस्वीरों में आलू के रोग पहचान सकता है?</span> · slides: <a href="assets/s3_CS4_QCNN_Potato_Disease_slides.pdf" target="_blank" rel="noopener">CS4 deck (PDF)</a> ·
<a href="assets/s3_CS4_QCNN_Potato_Disease_Report.pdf" target="_blank" rel="noopener">full report (PDF, 11 pages)</a> · notebook: <a href="#nb-cs4">below</a></p>

<h2 id="cs4-story">The field question</h2>
<div class="story">Late blight (<i>Phytophthora infestans</i>), the disease behind the Irish famine, can destroy a potato field within days in cool, wet weather.
An extension worker with a smartphone wants a first answer on the spot: is this leaf healthy, and if not, is it late blight, a fungal spot, bacterial wilt,
a virus, insects or nematodes? Shabrina and colleagues (2024, <i>Data in Brief</i>) published [[c4.files]] such photos from potato farms in Central Java,
labelled by plant pathologists into seven classes, taken in the field with real backgrounds, not on a lab table. Case study 3 used clean satellite tiles and
lab-style bean photos; this is the harder, real-world version of the same question.</div>

<h2 id="cs4-data">First, clean the data</h2>
''' + fig("s3_cs4_photos", "<b>The photos.</b> Three random photos per class after cleaning. Backgrounds, distance, light and angle all vary: these are field photos, "
          "not lab images.") + r'''
<div class="box warn"><div class="box-title">What a careful look at the published dataset found</div><ul>
<li><b>[[c4.conf]] files are copies of the same 6 photos filed in two different classes</b> (a photo cannot be both fungal and pest). All of them were removed.</li>
<li><b>[[c4.same]] photos appear twice in the same class</b>, most of them in late blight; one copy of each was kept.</li>
<li>Pairs of photos of the same leaf taken seconds apart were found by image similarity and checked by eye; they form [[c4.groups]] groups that are always kept
on the same side of every train/test split.</li></ul>
That leaves <b>[[c4.kept]] photos</b>. Without this step a copy of a test photo can sit in the training set and every model looks better than it is.</div>
''' + fig("s3_cs4_conflict", "<b>The same photo, two labels.</b> The six photos that sit in two classes of the published dataset (identical files). Above each: the two folders.") + r'''

<h2 id="cs4-method">The method</h2>
<div class="lens"><b>In plain words</b>Exactly the quantum CNN of Case study 3 (8 qubits, 51 weights). A photo has 1 500 × 1 500 × 3 numbers, the QCNN takes 8, so
the photo is first described by a classical, frozen <b>EfficientNet-B0</b> network (1 280 numbers) and then squeezed to 8 by PCA. Six yes/no field questions
(healthy vs diseased, late blight vs healthy, late blight vs fungal, bacterial wilt vs virus, insects vs fungal, nematode vs healthy) and one 7-class task, where
seven QCNNs vote (one per class). Every model sees the same 8 numbers, the same photos and the same grouped splits; 10 repeats; paired Wilcoxon tests with
Holm correction. Because the classes are unequal, the score is <b>balanced accuracy</b> (the average of the per-class recalls; guessing gives 50 % on two
classes and 14.3 % on seven).</div>
''' + F("s3_cs4", "Case study 4: from a field photo to a fair QCNN-vs-CNN contest") + r'''

<h2 id="cs4-results">The honest results</h2>
''' + fig("s3_cs4_two", "<b>Result 1: six yes/no questions.</b> On the 8 EfficientNet numbers the QCNN (violet) is ahead of the equally small 26-weight CNN on all "
          "[[c4.b26]] tasks, significantly (Holm) on [[c4.sig26]], by up to [[c4.g26]] points. Against the 44-weight CNN no difference is significant (late blight vs fungal "
          "+[[c4.lbf]] points, Holm p = [[c4.lbfp]]). Logistic regression on the same 8 numbers (grey) beats the QCNN on all [[c4.lr]] tasks (Holm p ≤ [[c4.lrp]]).") + r'''
''' + table + r'''
<h3 id="cs4-wins">Why the QCNN wins against tiny CNNs: it never collapses</h3>
<p>Out of [[c4.runs]] runs on the 8 EfficientNet numbers, the 26-weight CNN got stuck at a single class in <b>[[c4.st26]]</b>, the 44-weight CNN in <b>[[c4.st44]]</b>,
the QCNN in <b>[[c4.stq]]</b>. As in Case study 3 the quantum model's edge is reliability, not extra power. On raw pixels (8 PCA numbers of the image itself) every
small model was close to guessing on most tasks: the features, not the circuit, carry the information.</p>
''' + fig("s3_cs4_seven", "<b>Result 2: all seven classes.</b> Seven QCNNs voting reach [[c4.sq]] % balanced accuracy ([[c4.sqpix]] % on pixels, [[c4.sq16]] % with 16 numbers); "
          "an equally small 51-weight CNN [[c4.s51]] %, a 331-weight CNN [[c4.s331]] %, logistic regression [[c4.slr]] %. Models that see more of the photo do far better: "
          "linear probe on all 1 280 features [[c4.sprobe]] %, an ordinary CNN from scratch [[c4.ssmall]] %, a fine-tuned EfficientNet-B0 <b>[[c4.sft]] %</b>.") + r'''
<div class="box stat"><div class="box-title">How does [[c4.sft]] % compare with the dataset paper?</div>
The dataset authors reported [[c4.paper]] % accuracy for a fine-tuned EfficientNetV2B3 on one 90/10 split of the uncleaned data. Here the fine-tuned EfficientNet-B0
reached [[c4.sftacc]] % accuracy ([[c4.sft]] % balanced) over five grouped splits of the cleaned data. The numbers are not directly comparable (different
training recipe, and our test sets contain no copies of training photos), but an ordinary classical pipeline clearly does well on this dataset.</div>
''' + fig("s3_cs4_confusion", "<b>Where the best classical model still errs.</b> Confusion matrix of the fine-tuned EfficientNet-B0 (pooled over five test sets, rows sum "
          "to 100 %). Late blight is sometimes called fungal, fungal is sometimes called insect damage.", wide=False) + r'''
''' + fig("s3_cs4_few", "<b>Result 3: very few labelled photos.</b> On late blight vs fungal the QCNN stays ahead of the 44-weight CNN at every training size; on healthy "
          "vs late blight they are level. Logistic regression is ahead of the QCNN at every size on both tasks, even with 10 photos per class.") + r'''
<h3 id="cs4-limits">Limitations</h3>
<ul><li>Simulated, noise-free circuits; no quantum hardware.</li>
<li>The quantum model never saw the photo: a classical network did the seeing, and PCA kept 8 of its 1 280 numbers. This is the same bottleneck as Case study 3.</li>
<li>The ordinary CNN and the fine-tuned EfficientNet were run with fewer repeats (3–5) than the small models (10), as references, not in the head-to-head.</li>
<li>One dataset, one region (Central Java), photos of one season.</li></ul>
<div class="box try" id="cs4-change"><div class="box-title">What would change the verdict</div><ul>
<li>A quantum model that takes in far more of the photo (more qubits, or a better encoding) and then beats logistic regression and a fine-tuned CNN on the same splits.</li>
<li>A test on quantum data, where the QCNN was designed to work.</li></ul></div>
<div class="box interp"><div class="box-title">Take-home</div>On real potato field photos the QCNN is the most <b>reliable</b> of the tiny models, but a plain
logistic regression on the same 8 numbers is more accurate, and a fine-tuned classical network that sees the whole photo reaches [[c4.sft]] %. For farmers today,
the useful model is the classical one; the dataset cleaning matters as much as the model.</div>
</section>''')


def stuck_table():
    tasks = V_TASKS
    head = "".join(f"<th>{e(t.replace('EuroSAT: ', '').replace('iBean: ', 'bean '))}</th>" for t in tasks)
    rows = ""
    for lab, name in [("CNN-26", "Classical CNN, 26 weights"), ("CNN-44", "Classical CNN, 44 weights"), ("QCNN-51", "Quantum CNN, 51 weights")]:
        rows += f"<tr><td>{name}</td>" + "".join(f'<td class="num">{V[f"c3.stuck.{lab}.{i}"]}</td>' for i in range(len(tasks))) + "</tr>"
    return (f'<table class="plain wide"><thead><tr><th>Runs (of 10) stuck at one class</th>{head}</tr></thead><tbody>{rows}</tbody></table>')


def acc_table():
    tasks = V_TASKS
    rows = ""
    for i, t in enumerate(tasks):
        rows += (f"<tr><td>{e(t)}</td><td class='num'><b>{V[f'c3.t{i}.q']}</b></td><td class='num'>{V[f'c3.t{i}.c26']}</td><td class='num'>{V[f'c3.t{i}.c44']}</td>"
                 f"<td class='num'>{V[f'c3.t{i}.lr']}</td><td class='num'>{V[f'c3.t{i}.big']}</td><td class='num'>{V[f'c3.t{i}.maj']}</td></tr>")
    return ('<table class="plain wide"><thead><tr><th>Task (mean test accuracy, %, 10 repeats)</th><th>QCNN, 51</th><th>CNN, 26</th><th>CNN, 44</th>'
            f'<th>Logistic regression, 9</th><th>Ordinary CNN, full image</th><th>Larger class</th></tr></thead><tbody>{rows}</tbody></table>')


def part_cs3():
    return T(r'''
<section class="part s3" id="cs3"><div class="part-head"><span class="tag">Case study 3 · real images</span><h1>Can a quantum CNN classify crop images better than a classical CNN?</h1></div>
<p class="small">Hindi: <span class="hi" lang="hi">क्या क्वांटम CNN फसल की तस्वीरें बेहतर पहचान सकता है?</span> · slides: <a href="assets/s3_CS3_QCNN_Crop_Images_slides.pdf" target="_blank" rel="noopener">CS3 deck (PDF)</a> ·
<a href="assets/s3_CS3_QCNN_Crop_Images_Report.pdf" target="_blank" rel="noopener">full report (PDF, 12 pages)</a> · notebook: <a href="#nb-cs3">below</a></p>

<h2 id="cs3-story">The field question</h2>
<div class="story">A plant pathologist in a bean-growing district photographs leaves and wants a quick first sorting: healthy or diseased, angular leaf spot
or rust. A remote-sensing team wants to tell annual crops from pasture or forest in Sentinel-2 tiles. A widely cited paper (Hur, Kim &amp; Park 2022) reported
that a ''' + hi("quantum CNN", "क्वांटम CNN") + r''' "performed noticeably better than CNN" with a similar number of parameters, on handwritten digits and
clothing images. The speaker rebuilt it from the authors' public code, <b>reproduced</b> it, and then asked whether it holds for crop images.</div>

<h2 id="cs3-method">The method</h2>
<div class="lens"><b>In plain words</b>A classical CNN slides one small filter over an image and then pools, so it needs few weights. A quantum CNN does the
same with qubits: one small two-qubit circuit is applied to every neighbouring pair, then half of the qubits are dropped, three times, until one qubit is
measured. It was proposed for <b>quantum data</b> (phases of matter), where it is provably efficient and has no barren plateaus. With 8 qubits it can take
only <b>8 numbers</b> per image, so each image is first shrunk to 8 numbers by principal component analysis (PCA).</div>
<div class="lens"><b>The maths</b>''' + hi("Feature encoding", "विशेषता कूटन") + r''' by angles, then three rounds of convolution U (one shared SU(4) block, 15 parameters)
and pooling V (controlled rotations, 2 parameters):
<div class="tex">\[|\psi(\mathbf{x})\rangle=\bigotimes_{j=1}^{8}R_Y(x_j)\,|0\rangle,\qquad
|\psi_{\text{out}}\rangle=V_3U_3\,V_2U_2\,V_1U_1\,|\psi(\mathbf{x})\rangle,\qquad \hat y=P(\text{read-out qubit}=1)\]</div>
<div class="tex">\[\#\text{weights}=3\times15+3\times2=51\quad(\text{QCNN})\qquad\text{vs}\qquad 26\text{ or }44\;(\text{tiny 1-D CNN, 2 or 3 filters})\qquad 9\;(\text{logistic regression})\]</div>
The simulator (batched state vectors in PyTorch) matches PennyLane to 2.5 × 10⁻⁶. Every model sees the <b>same 8 PCA numbers</b>, the same training images
and the same test images; same budget (200 steps, batch 25); 10 repeats with new random splits; paired Wilcoxon tests.</div>
''' + fig("s3_cs3_circuit", "<b>The quantum CNN tested (8 qubits).</b> Image features enter as qubit rotations; three rounds of convolution (U) and pooling (V) "
          "shrink 8 qubits to 1, which is measured. Only 12 to 51 trainable numbers. Rebuilt gate for gate from the authors' public code.", wide=False) + r'''
''' + F("s3_cs3", "Case study 3: QCNN pipeline and its rivals") + r'''
''' + fig("s3_cs3_images", "<b>The crop images.</b> EuroSAT: Sentinel-2 satellite tiles, 64 × 64 pixels (2 000–3 000 per class). iBean: field photos of bean "
          "leaves from Uganda (about 1 300). Six yes/no tasks.") + r'''
<div class="box warn"><div class="box-title">Reading the authors' code</div>The classical CNN is deliberately <b>tiny</b> (2 or 3 filters, 26 or 44 weights) to match
the QCNN's 12–51, and both are trained for only 200 steps of 25 images. A small bug: the CNN's Adam optimiser is re-created at every step, so it never
builds momentum. Everything was run twice, "paper" (as published) and "fixed" (bug removed); the bug turned out to matter little.</div>

<h2 id="cs3-results">The honest results</h2>
''' + fig("s3_cs3_repro", "<b>Result 1: the paper reproduces.</b> QCNN [[c3.mn]] % (MNIST 0/1) and [[c3.fa]] % (Fashion T-shirt/trouser), never failing. Tiny CNNs: "
          "most runs fine, but some get stuck guessing one class (MNIST, 26 weights: [[c3.c26mn]] ± [[c3.c26sd]] %). The grey bar: logistic regression with "
          "9 weights scores [[c3.lrmn]] % and [[c3.lrfa]] %.") + r'''
''' + fig("s3_cs3_small", "<b>Result 2: on crop images, QCNN vs equally small CNNs.</b> The QCNN beats the 26-weight CNN on [[c3.b26]] of 6 tasks, significantly on both "
          "bean-disease tasks (bean spot vs rust: [[c3.rq]] vs [[c3.rc]] %, better in [[c3.rw]] of 10 repeats, p = [[c3.rp]]; healthy vs diseased p = [[c3.hp]]). "
          "Against the 44-weight CNN it is level, except crop vs forest, where the CNN wins.") + r'''
<h3 id="cs3-wins">Why the QCNN wins here: it always trains</h3>
''' + stuck_table() + r'''
<p>A network with only 26 weights and ReLU units often dies at the start. The QCNN has no dead units: its outputs are smooth rotations. On the satellite tasks a tiny
CNN that does train is as good or better. The QCNN's advantage is <b>reliability</b>, not extra power. (Annual vs permanent crop: every model, quantum or not,
is stuck at the larger class most of the time; 8 PCA numbers carry no signal for that pair.)</p>
''' + fig("s3_cs3_main", "<b>Result 3: the full picture.</b> Each dot is one repeat. Logistic regression on the same 8 numbers (grey) scores higher than the QCNN on "
          "all six tasks (significantly on [[c3.lrsig]]). The ordinary CNN on the full image (green, [[c3.params]] weights) reaches [[c3.smin]]–[[c3.smax]] %.") + r'''
''' + acc_table() + r'''
''' + fig("s3_cs3_few", "<b>Result 4: very few labelled images.</b> Even with 20 images the ordinary CNN (green) is ahead of the QCNN (violet). The QCNN beats the "
          "44-weight CNN significantly only for bean spot vs rust at 100 images (+8.4 points).") + r'''
''' + fig("s3_cs3_long", "<b>Result 5: train five times longer.</b> With 1 000 steps the QCNN barely changes; the 44-weight CNN does (pasture vs herbaceous "
          "vegetation [[c3.lp]] %, bean healthy vs diseased [[c3.lh]] %). Only on bean spot vs rust do they stay level ([[c3.lrq]] vs [[c3.lrc]] %).") + r'''
<h3 id="cs3-limits">Limitations</h3>
<ul><li>Simulated, noise-free circuits; on hardware, shot noise and gate errors would be added on top.</li>
<li>The real limit is the <b>bottleneck</b>: 8 qubits can take only 8 numbers (or 256 amplitudes) of an image. Fed as amplitudes of a 16 × 16 grey picture the
QCNN reached only 51–67 %.</li>
<li>Six binary tasks from two datasets; multi-class crop mapping was not tried.</li></ul>
<div class="box try" id="cs3-change"><div class="box-title">What would change the verdict</div><ul>
<li>A QCNN that beats logistic regression and an ordinary CNN given the <b>same information</b>, not only a deliberately crippled CNN.</li>
<li>Quantum data as input, for example states coming straight from quantum sensors (Case study 2), which is the setting the QCNN was designed for.</li>
<li>More qubits that remove the 8-number bottleneck while the model still trains reliably.</li></ul></div>
<div class="box interp"><div class="box-title">Take-home</div>"Quantum beats classical with the same number of parameters" is true here, but narrow: it compares two
deliberately small models. Always add the simple baseline (logistic regression) and a normal model; both beat the QCNN on every crop task.</div>
</section>''')


def part_explore():
    return T(r'''
<section class="part s3" id="explore"><div class="part-head"><span class="tag">Part C</span><h1>Interactive explorers</h1></div>
<p class="part-sub">These run in your browser without Python. Every number comes from the speaker's result files (docs/assets/s3_data.js, written by scripts/s3_export.py).</p>

<h2 id="c-cs1">C1 · Case study 1: the ranking and any of the 21 tasks</h2>
<p>Left: mean rank of the 11 models over the 21 tasks. The shaded band runs from the best model to the best + the Nemenyi critical difference
([[c1.cd]]): models whose bar ends inside it are not significantly different from random forest. Right: choose a task and a measure.</p>
<div class="ex-row"><label>task <select id="c1-task"></select></label>
<label>measure <select id="c1-metric"><option value="skill">skill vs persistence</option><option value="rmse">RMSE</option></select></label></div>
<div class="grid2"><div id="c1a" class="plot"></div><div id="c1b" class="plot"></div></div>
<p class="info" id="c1-info"></p>

<h2 id="c-cs2">C2 · Case study 2A: shots, network size and coherence (simulation)</h2>
<p>Choose the number of sensor qubits to see accuracy against the shot budget (thin grey lines: each of the seven tuned classical models). Then move the
coherence slider: the entangled network decoheres as η<sup>M</sup>, so the largest network is the first to lose its edge. (The coherence sweep was run at
256 shots with four of the classical models: logistic regression, RBF-SVM, random forest and the neural network; "best classical" is the best of these four by mean accuracy.)</p>
<div class="ex-row"><label>sensor qubits <select id="c2-m"><option value="4">4</option><option value="8">8</option><option value="16" selected>16</option></select></label></div>
<div id="c2a" class="plot"></div>
<p class="info" id="c2a-info"></p>
<div class="ex-row"><label>coherence per qubit <input id="c2-eta" type="range" min="0" step="1"></label> <b id="c2-eta-val"></b></div>
<div class="grid2"><div id="c2b" class="plot"></div><div id="c2c" class="plot"></div></div>
<p class="info" id="c2b-info"></p>

<h2 id="c-cs3">C3 · Case study 3: the quantum CNN against its rivals, task by task</h2>
<p>Bars: mean ± SD; dots: the individual repeats (same random split for every model in a repeat). The dashed red line is what a model gets by always
guessing the larger class; dots on that line are runs that got stuck.</p>
<div class="ex-row"><label>task <select id="c3-task"></select></label></div>
<div id="c3a" class="plot tall"></div>
<p class="info" id="c3-info"></p>
<div id="c3b" class="plot"></div>
</section>''')


# ------------------------------------------------------------------------------------------------ notebooks on the page
NB_PAGES = [
    ("nb-cs1", "CS1_Quantum_Reservoir_Vidarbha", "Case study 1 · Quantum reservoir on Vidarbha ET₀ and Niño-3.4",
     "Downloads NASA POWER and NOAA data, computes FAO-56 ET₀, simulates the 6-qubit reservoir in NumPy and compares it with persistence, ridge, random forest "
     "and an echo state network (seed 0); its opening cell also names an LSTM, which the code does not run. Because SVR, boosting and MLP are left out, the reservoir can look better here than in the full study. Executed for this page on the course Python environment; a few minutes in Colab, most of it the data download."),
    ("nb-cs2a", "CS2_PartA_Quantum_Sensor_Network", "Case study 2 · Part A · Entangled quantum-sensor network (simulation)",
     "Simulation library, the circuit check, the fair contest at 16 qubits, the learned weights and the decoherence limit. NumPy, SciPy and scikit-learn only."),
    ("nb-cs2b", "CS2_PartB_EuroSAT_Replica", "Case study 2 · Part B · EuroSAT replica of Sebastianelli et al. (2022)",
     "Rebuilds the hybrid network and its classical twin in PyTorch with an exact 4-qubit simulator, trains them on EuroSAT and plots the learning curves."),
    ("nb-cs3", "CS3_QCNN_vs_CNN_Crop_Images", "Case study 3 · Quantum CNN vs classical CNN on crop images",
     "The full study: simulator checked against PennyLane, experiments E1–E4 with 10 repeats, figures and tables. The three helper modules are written by "
     "%%writefile cells, so the notebook needs no upload."),
    ("nb-cs4", "CS4_QCNN_vs_CNN_Potato_Disease", "Case study 4 · Quantum CNN vs classical CNN on potato leaf disease photos",
     "The full study: download with hash check, data cleaning (duplicate and double-labelled photos), frozen EfficientNet-B0 features, QCNN and tiny CNNs on "
     "six yes/no tasks and seven classes, logistic regression, linear probe, and (with a GPU) an ordinary CNN and a fine-tuned EfficientNet-B0. Four helper "
     "modules are written by %%writefile cells. On a free Colab CPU set N_SEEDS = 3; choose a GPU runtime for the reference networks."),
    ("nb-loop", "Notes_Hybrid_Loop_QUBO_QAOA_VQE_VQC", "Companion · One hybrid loop, three algorithms: QUBO + QAOA, VQE and VQC",
     "Writes the hybrid loop once as a Python function and runs it on the farm QUBO with QAOA (6 qubits), on H₂ with VQE (4 qubits) and on rice vs jute "
     "with a VQC (4 qubits), with three exercises. PennyLane only; about one minute on a free Colab CPU. Goes with the theory notes (PDF)."),
]


def extract_images(h, tag):
    """Move base64 PNGs of saved outputs into files (smaller page, lazy loading)."""
    def rep(m):
        data = base64.b64decode(m.group(1))
        name = f"s3_nb_{tag}_{hashlib.sha1(data).hexdigest()[:10]}.png"
        (DOCS / "assets" / "fig" / name).write_bytes(data)
        return f'src="assets/fig/{name}"'
    return re.sub(r'src="data:image/png;base64,([^"]+)"', rep, h)


def render_nb(nbid, file):
    nb = json.loads((ROOT / "notebooks" / f"{file}_INSTRUCTOR.ipynb").read_text(encoding="utf-8"))
    toc, parts = [], []
    for c in nb["cells"][1:]:
        src = "".join(c["source"])
        if c["cell_type"] == "markdown":
            parts.append(render_md(src, nbid, toc))
            continue
        h = render_code(src, c.get("outputs", []), nbid, 0, "heavy")
        h = re.sub(r'<span class="badge heavy-b">.*?</span>',
                   '<span class="badge colab-run">Runs in Colab · output saved when the notebook was executed</span>', h, count=1)
        n_lines = src.count("\n") + 1
        if n_lines > 45:
            first = e(src.splitlines()[0][:90])
            h = h.replace('<pre class="static">', f'<details class="longcode"><summary>Show the code ({n_lines} lines): <code>{first}</code></summary><pre class="static">', 1)
            h = h.replace("</code></pre>", "</code></pre></details>", 1)
        parts.append(h)
    return extract_images("\n".join(parts), nbid.replace("nb-", ""))


def part_notebooks():
    nbinfo = json.loads((ROOT / "results" / "s3_notebooks.json").read_text())
    out = ['<section class="part s3" id="notebooks"><div class="part-head"><span class="tag">Notebooks</span><h1>Run the case studies yourself in Google Colab</h1></div>',
           '<p>Each notebook opens in Colab with no upload: data come from public servers (NASA POWER, NOAA, Zenodo, Hugging Face) and missing libraries are '
           'installed by the first cell. The <b>participant copy</b> has no outputs; the <b>instructor copy</b> carries the saved outputs shown below. '
           'Click a notebook to unfold it.</p>',
           '<div class="box teach"><div class="box-title">For the trainer</div>In a 90-minute slot, run Case study 1 live (a few minutes in Colab, '
           'most of it the data download) and show the saved outputs of the others. Case study 3 needs about 40 minutes on a free Colab CPU even with '
           '<code>N_SEEDS = 3</code>: set it as homework.</div>']
    for nbid, file, title, intro in NB_PAGES:
        size = (nbinfo[file]["instructor_bytes"] if file in nbinfo else (ROOT / "notebooks" / f"{file}_INSTRUCTOR.ipynb").stat().st_size) / 1e6
        out.append(f'''<h2 id="{nbid}">{e(title)}</h2><p>{e(intro)}</p>
<div class="nb-actions"><a class="btn colab" href="{COLAB}{file}_STUDENT.ipynb" target="_blank" rel="noopener">Open in Colab (participant copy)</a>
<a class="btn ghost" href="{COLAB}{file}_INSTRUCTOR.ipynb" target="_blank" rel="noopener">Open in Colab (with outputs)</a>
<a class="btn ghost" href="notebooks/{file}_STUDENT.ipynb" download>Download .ipynb</a></div>
<details class="nbdet"><summary>Show the notebook with its saved outputs ({size:.1f} MB instructor copy)</summary><div class="nbbody">{render_nb(nbid, file)}</div></details>''')
    out.append("</section>")
    return "\n".join(out)


REFERENCES = '''
<li>Allen R.G., Pereira L.S., Raes D., Smith M. (1998) <em>Crop evapotranspiration: guidelines for computing crop water requirements</em>. FAO Irrigation and Drainage Paper 56. FAO, Rome.</li>
<li>Bowles J., Ahmed S., Schuld M. (2024) Better than classical? The subtle art of benchmarking quantum machine learning models. arXiv:2403.07059.</li>
<li>Cerezo M., Arrasmith A., Babbush R., et al. (2021) Variational quantum algorithms. <em>Nature Reviews Physics</em> 3: 625–644.</li>
<li>Cong I., Choi S., Lukin M.D. (2019) Quantum convolutional neural networks. <em>Nature Physics</em> 15: 1273–1278.</li>
<li>Cooke A.-K., Champollion C., Le Moigne N. (2021) First evaluation of an absolute quantum gravimeter (AQG#B01) for future field experiments. <em>Geoscientific Instrumentation, Methods and Data Systems</em> 10: 65–79.</li>
<li>Farhi E., Goldstone J., Gutmann S. (2014) A quantum approximate optimization algorithm. arXiv:1411.4028.</li>
<li>Degen C.L., Reinhard F., Cappellaro P. (2017) Quantum sensing. <em>Reviews of Modern Physics</em> 89: 035002.</li>
<li>Demšar J. (2006) Statistical comparisons of classifiers over multiple data sets. <em>Journal of Machine Learning Research</em> 7: 1–30.</li>
<li>Diebold F.X., Mariano R.S. (1995) Comparing predictive accuracy. <em>Journal of Business &amp; Economic Statistics</em> 13: 253–263.</li>
<li>Fujii K., Nakajima K. (2017) Harnessing disordered-ensemble quantum dynamics for machine learning. <em>Physical Review Applied</em> 8: 024030.</li>
<li>Giovannetti V., Lloyd S., Maccone L. (2004) Quantum-enhanced measurements: beating the standard quantum limit. <em>Science</em> 306: 1330–1336.</li>
<li>Harvey D., Leybourne S., Newbold P. (1997) Testing the equality of prediction mean squared errors. <em>International Journal of Forecasting</em> 13: 281–291.</li>
<li>Helber P., Bischke B., Dengel A., Borth D. (2019) EuroSAT: a novel dataset and deep learning benchmark for land use and land cover classification. <em>IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing</em> 12: 2217–2226.</li>
<li>Hochreiter S., Schmidhuber J. (1997) Long short-term memory. <em>Neural Computation</em> 9: 1735–1780.</li>
<li>Huang H.-Y. et al. (2022) Quantum advantage in learning from experiments. <em>Science</em> 376: 1182–1186.</li>
<li>Hur T., Kim L., Park D.K. (2022) Quantum convolutional neural network for classical data classification. <em>Quantum Machine Intelligence</em> 4: 3. Code: github.com/takh04/QCNN.</li>
<li>Jaeger H., Haas H. (2004) Harnessing nonlinearity: predicting chaotic systems and saving energy in wireless communication. <em>Science</em> 304: 78–80.</li>
<li>Makerere AI Lab (2020) iBean: bean disease dataset (healthy, angular leaf spot, bean rust). github.com/AI-Lab-Makerere/ibean.</li>
<li>Martínez-Peña R., Giorgi G.L., Nokkala J., Soriano M.C., Zambrini R. (2021) Dynamical phase transitions in quantum reservoir computing. <em>Physical Review Letters</em> 127: 100502.</li>
<li>McClean J.R., Boixo S., Smelyanskiy V.N., Babbush R., Neven H. (2018) Barren plateaus in quantum neural network training landscapes. <em>Nature Communications</em> 9: 4812.</li>
<li>Nakajima K., Fujii K., Negoro M., Mitarai K., Kitagawa M. (2019) Boosting computational power through spatial multiplexing in quantum reservoir computing. <em>Physical Review Applied</em> 11: 034021.</li>
<li>Peruzzo A., McClean J., Shadbolt P., et al. (2014) A variational eigenvalue solver on a photonic quantum processor. <em>Nature Communications</em> 5: 4213.</li>
<li>Pesah A., Cerezo M., Wang S., Volkoff T., Sornborger A.T., Coles P.J. (2021) Absence of barren plateaus in quantum convolutional neural networks. <em>Physical Review X</em> 11: 041011.</li>
<li>Sebastianelli A., Zaidenberg D.A., Spiller D., Le Saux B., Ullo S.L. (2022) On circuit-based hybrid quantum neural networks for remote sensing imagery classification. <em>IEEE Journal of Selected Topics in Applied Earth Observations and Remote Sensing</em> 15: 565–580. Code: github.com/ESA-PhiLab/QNN4EO.</li>
<li>Shabrina N.H., Indarti S., Maharani R., et al. (2024) A novel dataset of potato leaf disease in uncontrolled environment. <em>Data in Brief</em> 52: 109955. Data: Mendeley Data doi:10.17632/ptz377bwb8.1.</li>
<li>Stray B. et al. (2022) Quantum sensing for gravity cartography. <em>Nature</em> 602: 590–594.</li>
<li>Tan M., Le Q.V. (2019) EfficientNet: rethinking model scaling for convolutional neural networks. <em>Proceedings of the 36th International Conference on Machine Learning</em>, PMLR 97: 6105–6114.</li>
<li>Xia Y., Li W., Zhuang Q., Zhang Z. (2021) Quantum-enhanced data classification with a variational entangled sensor network. <em>Physical Review X</em> 11: 021047.</li>
<li>Zhuang Q., Zhang Z. (2019) Physical-layer supervised learning assisted by an entangled sensor network. <em>Physical Review X</em> 9: 041023.</li>
<li>Data: NASA POWER (power.larc.nasa.gov; MERRA-2 based); NOAA PSL Niño-3.4 anomaly (psl.noaa.gov); EuroSAT RGB (Zenodo record 7711810); iBean and MNIST/Fashion-MNIST via Hugging Face.</li>
'''


def part_downloads():
    rows = "".join(
        f'<tr><td>{e(t)}</td><td><a href="notebooks/{f}_STUDENT.ipynb" download>participant</a> · <a href="notebooks/{f}_INSTRUCTOR.ipynb" download>with outputs</a></td>'
        f'<td><a href="{COLAB}{f}_STUDENT.ipynb" target="_blank" rel="noopener">Open in Colab</a></td></tr>' for _, f, t, _ in NB_PAGES)
    pdfs = [("s3_CS1_Quantum_Reservoir_slides.pdf", "Case study 1 slides: quantum reservoir vs ten models on Vidarbha ET₀ and Niño-3.4 (17 slides)"),
            ("s3_CS2_Where_QML_Wins_slides.pdf", "Case study 2 slides: entangled quantum sensors (simulation) and the EuroSAT replication"),
            ("s3_CS2_Presenter_Guide.pdf", "Case study 2 presenter's guide: every slide explained, board work, likely questions (19 pages)"),
            ("s3_CS3_QCNN_Crop_Images_slides.pdf", "Case study 3 slides: quantum CNN vs classical CNN on crop images"),
            ("s3_CS3_QCNN_Crop_Images_Report.pdf", "Case study 3 full report with methods, tables and references (12 pages)"),
            ("s3_CS4_QCNN_Potato_Disease_slides.pdf", "Case study 4 slides: quantum CNN vs classical CNN on potato leaf disease photos (12 slides)"),
            ("s3_CS4_QCNN_Potato_Disease_Report.pdf", "Case study 4 full report: data cleaning, methods, tables and references (11 pages)"),
            ("notes_Variational_Quantum_Models.pdf", "Theory notes: QUBO, QAOA, VQE and VQC, and every case study on the hybrid loop (16 pages)"),
            ("notes_Variational_Quantum_Models.docx", "The same theory notes as an editable Word file")]
    prow = "".join(f'<tr><td><a href="assets/{f}" target="_blank" rel="noopener">{f.replace("s3_", "").replace("notes_", "")}</a></td><td>{e(d)}</td></tr>' for f, d in pdfs)
    return f'''<section class="part s3" id="downloads"><div class="part-head"><span class="tag">Part D</span><h1>Downloads and references</h1></div>
<h2>Notebooks</h2><table class="plain wide"><thead><tr><th>Notebook</th><th>Download</th><th>Colab</th></tr></thead><tbody>{rows}</tbody></table>
<h2>Slides, guides, reports and notes</h2><table class="plain wide"><thead><tr><th>File</th><th>Contents</th></tr></thead><tbody>{prow}</tbody></table>
<p class="small">The Case study 1 research manuscript is an unpublished draft and is not distributed here; the page summarises its results from the
study's result files. Numbers on this page: <code>results/s3_keys.json</code> (written by <code>scripts/s3_export.py</code> from the speaker's result files).</p>
<h2>References</h2><ul class="refs">{REFERENCES}</ul></section>'''


# ------------------------------------------------------------------------------------------------------------ frame
def side_nav():
    a = [f'<nav id="side"><a class="brand" href="index.html"><img src="assets/avyagraha_logo_white.png" alt="Avyagraha">'
         f'<b>Case studies<br><span>{e(META["short"])}</span></b></a>', '<a class="nbh" href="#top">Overview</a>',
         '<a href="#howtoread">How to read a quantum claim</a>', '<a href="#compare">Four studies side by side</a>', '<a href="#loop">Every study on the hybrid loop</a>',
         '<div class="grp">Case study 1 · Vidarbha</div>', '<a class="nbh" href="#cs1">Quantum reservoir forecasting</a>',
         '<a href="#cs1-story">The farm question</a>', '<a href="#cs1-method">Method</a>', '<a href="#cs1-results">Results</a>',
         '<a href="#cs1-wins">Where quantum wins</a>', '<a href="#cs1-limits">Limitations</a>', '<a href="#cs1-change">What would change it</a>',
         '<div class="grp">Case study 2 · Where QML wins</div>', '<a class="nbh" href="#cs2">Quantum sensors for groundwater</a>',
         '<a href="#cs2-story">The other side of the coin</a>', '<a href="#cs2-method">A · Method</a>', '<a href="#cs2-results">A · Results</a>',
         '<a href="#cs2-b">B · EuroSAT replica</a>', '<a href="#cs2-limits">Limitations</a>', '<a href="#cs2-change">What would change it</a>',
         '<div class="grp">Case study 3 · Quantum CNN</div>', '<a class="nbh" href="#cs3">QCNN vs CNN on crop images</a>',
         '<a href="#cs3-story">The field question</a>', '<a href="#cs3-method">Method</a>', '<a href="#cs3-results">Results</a>',
         '<a href="#cs3-wins">Why it wins: it always trains</a>', '<a href="#cs3-limits">Limitations</a>', '<a href="#cs3-change">What would change it</a>',
         '<div class="grp">Case study 4 · Potato disease</div>', '<a class="nbh" href="#cs4">QCNN vs CNN on field photos</a>',
         '<a href="#cs4-story">The field question</a>', '<a href="#cs4-data">Cleaning the data</a>', '<a href="#cs4-method">Method</a>',
         '<a href="#cs4-results">Results</a>', '<a href="#cs4-wins">Why it never collapses</a>', '<a href="#cs4-limits">Limitations</a>',
         '<a href="#cs4-change">What would change it</a>',
         '<div class="grp">Part C · Explorers</div>', '<a href="#c-cs1">C1 · Ranking and tasks</a>', '<a href="#c-cs2">C2 · Shots and coherence</a>',
         '<a href="#c-cs3">C3 · QCNN vs rivals</a>',
         '<div class="grp">Notebooks (Colab)</div>'] + [f'<a href="#{i}">{e(t.split(" · ", 1)[0] + (" · Part " + t.split("Part ")[1][0] if "Part " in t else "")).replace("Companion", "Companion · hybrid loop")}</a>' for i, _, t, _ in NB_PAGES] + [
         '<div class="grp">Part D</div>', '<a href="#downloads">Downloads &amp; references</a>',
         '<div class="grp">More</div>', '<a href="index.html">Course home</a>', '<a href="story.html">The story</a>',
         '<a href="basics.html">Session 1 · Building blocks</a>', '<a href="handson.html">Session 2 · QML in practice</a>',
         '<a href="cases.html">Case studies</a>', '<a href="quiz.html">Quiz</a>',
         f'<a href="{S.SITE}" target="_blank" rel="noopener">Avyagraha · aviqlabs.com</a></nav>']
    return "".join(a)


def glance():
    tiles = [("[[c1.qrc_wins]] of 21", "forecasting tasks won by the quantum reservoir on real Vidarbha ET₀ and Niño-3.4 data; mean rank [[c1.qrc_rank]], [[c1.qrc_place]]th of 11 (Case study 1)"),
             ("[[c1.esn_w]] of 21", "tasks on which the quantum reservoir beats its classical twin, the echo state network; it ties an LSTM with [[c1.ratio]]× fewer trained weights"),
             ("[[c2.nwin]] of [[c2.nset]]", "simulated settings in which an entangled quantum-sensor network beats the best of 7 tuned classical models (16 qubits, 64 shots: [[c2.q16]] % vs [[c2.c16]] %)"),
             ("[[c2.r16]]×", "fewer shots for 80 % accuracy with 16 entangled sensors, but only above about [[c2.eta16]] % coherence per qubit; no such network exists yet"),
             ("92 → [[c2.q50]] %", "published hybrid quantum CNN on EuroSAT, not reproduced; the same classical CNN trained alike: [[c2.adam50]] %, a modern CNN [[c2.strong]] % (Case study 2B)"),
             ("[[c3.b26]] of 6 · 0 of 6", "crop tasks where the quantum CNN beats an equally tiny 26-weight CNN · where it beats a 9-weight logistic regression (Case study 3)"),
             ("[[c4.sq]] → [[c4.sft]] %", "seven potato diseases in field photos: seven voting quantum CNNs vs a fine-tuned classical EfficientNet; the QCNN never collapsed, the tiny CNNs did in [[c4.st26]] of [[c4.runs]] runs (Case study 4)")]
    return T('<div class="glance">' + "".join(f'<div class="stat-tile"><div class="num">{a}</div><div class="lbl">{b}</div></div>' for a, b in tiles) + "</div>")


def build():
    from s3_assets import main as assets
    from s3_export import export
    from s3_quiz import main as quiz
    K = export()
    assets()
    quiz()
    global V_TASKS
    V_TASKS = K["cs3"]["tasks"]
    global V_TASKS4
    V_TASKS4 = K["cs4"]["tasks"]
    set_values(K)
    hero = f'''<header class="hero" id="top"><div class="wrap">
 <div class="hero-top"><a href="{S.SITE}" target="_blank" rel="noopener"><img src="assets/avyagraha_logo_white.png" alt="Avyagraha" class="hero-logo"></a>
 <div><div class="kicker">{S.PROGRAMME}</div>
 <h1>Case studies · {e(META["title"])}</h1>
 <div class="hi-sub"><span class="hi" lang="hi">{META["hi"]}</span></div></div></div>
 <p class="lead">Four finished studies by the speaker put published and popular "quantum beats classical" claims to a fair test on agriculture and climate
 problems: forecasting crop-water demand and El Niño in Vidarbha, finding an aquifer with quantum gravity sensors, recognising crops and bean diseases in
 images, and recognising potato leaf diseases in real field photos. Each comes with its data, figures, statistics and a Colab notebook, and each ends with an honest verdict: where quantum won, why, and what beat it.</p>
 <div class="person">{S.AUTHOR}<small>{S.ROLE}, {S.FIRM} · <a href="{S.SITE}" target="_blank" rel="noopener">www.aviqlabs.com</a></small></div>
 <div class="cta"><a class="btn" href="#howtoread">How to read a claim</a><a class="btn" href="#cs1">Case study 1</a><a class="btn" href="#cs2">Case study 2</a>
 <a class="btn" href="#cs3">Case study 3</a><a class="btn" href="#cs4">Case study 4</a><a class="btn ghost" href="#loop">The hybrid loop</a><a class="btn ghost" href="#explore">Explorers</a><a class="btn ghost" href="#notebooks">Notebooks</a>
 <a class="btn ghost" href="quiz.html">Quiz</a></div>
</div></header>'''
    howto = ('<div class="howto"><strong>How to use this page.</strong> Start with the checklist and the side-by-side table, then read one case study at a time: '
             'each opens with the farm or climate question as a story, explains the method in plain words and in maths, walks through the pipeline in an '
             'interactive flowchart (click a box, or press <b>Next ▶</b>), shows the speaker\'s figures (click to enlarge) and ends with the honest result, '
             'its limitations and what would change the verdict. <b>Part C</b> lets you explore the real numbers; the <b>notebooks</b> re-run each study in '
             'Google Colab. Key terms are given in English and Hindi.</div>')
    body = (f'{hero}<div class="wrap">{STYLE}{howto}{glance()}{part_intro()}{part_compare()}{part_loop()}{part_cs1()}{part_cs2()}{part_cs3()}{part_cs4()}'
            f'{part_explore()}{part_notebooks()}{part_downloads()}</div>')
    head_css = (f'<link rel="stylesheet" href="{KATEX}katex.min.css">'
                '<style>.hi-sub{font-size:20px;margin-top:4px}.hi-sub .hi{color:#E6DDF5}</style>')
    scripts = (f'<script src="assets/plotly.min.js"></script>\n<script src="assets/flowchart.js"></script>\n'
               f'<script src="assets/s3_data.js"></script>\n<script src="assets/s3_flows.js"></script>\n<script src="assets/s3_explorer.js"></script>\n'
               f'<script defer src="{KATEX}katex.min.js"></script>\n<script defer src="{KATEX}contrib/auto-render.min.js"></script>\n'
               '<script>window.addEventListener("load",function(){if(!window.renderMathInElement)return;document.querySelectorAll(".s3 .tex,.s3 .tex-inline")'
               '.forEach(function(el){renderMathInElement(el,{delimiters:[{left:"\\\\[",right:"\\\\]",display:true},{left:"\\\\(",right:"\\\\)",display:false}],'
               'throwOnError:false});});});</script>\n')
    out = page_shell(f"Case studies · {META['title']} · GHRCE VAANI · Avyagraha",
                     "Four honest quantum-vs-classical head-to-heads on agriculture and climate data: quantum reservoir forecasting of Vidarbha ET0 and El Niño, "
                     "an entangled quantum-sensor network for groundwater, a quantum CNN on crop images and on potato leaf-disease field photos.",
                     side_nav(), head_css + body, "", scripts)
    left = re.findall(r"\[\[[\w.]+\]\]", out)
    assert not left, left
    (DOCS / META["page"]).write_text(out, encoding="utf-8")
    print(f"docs/{META['page']}: {len(out) / 1e6:.2f} MB")


V_TASKS = []
V_TASKS4 = []

if __name__ == "__main__":
    build()
