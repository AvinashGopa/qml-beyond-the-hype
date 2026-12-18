# Beyond the Hype: Exploring the Potential of Quantum Machine Learning for Agriculture and Climate Science

**दिखावे से परे: कृषि एवं जलवायु विज्ञान में क्वांटम मशीन लर्निंग की संभावनाओं का अन्वेषण**

AICTE-VAANI three-day workshop **"Quantum India: Next-Generation Technologies for a Smart Future"**, Dept. of Information Technology,
G H Raisoni College of Engineering, Nagpur, 17–19 December 2026. Session X, Saturday 19 December 2026.

**Dr. Avinash Gopa** · Founder & CEO · **Avyagraha Research and Analytics LLP** · [www.aviqlabs.com](https://www.aviqlabs.com)

**Course website:** https://avinashgopa.github.io/qml-beyond-the-hype/

Why were quantum computers imagined, why did machine learning turn to them, and what will they change? The site tells that story,
explains the building blocks, puts quantum optimisation, classification and chemistry to work on farm problems, and then tests the
claims honestly against tuned classical models in four case studies. Theory notes tie the methods together as one hybrid loop.

## Pages

| Page | What it is |
|---|---|
| [index.html](https://avinashgopa.github.io/qml-beyond-the-hype/) | Course home: plan, three ways in, graphical abstracts, all notebooks in Colab, English–Hindi glossary |
| [story.html](https://avinashgopa.github.io/qml-beyond-the-hype/story.html) | The story: why quantum, why quantum machine learning, and what impact, with interactive widgets and an honest scoreboard |
| [basics.html](https://avinashgopa.github.io/qml-beyond-the-hype/basics.html) | Session 1: qubits, measurement, gates, interference, entanglement, encoding, variational circuits; a simulator and a classifier in NumPy that run in the browser |
| [handson.html](https://avinashgopa.github.io/qml-beyond-the-hype/handson.html) | Session 2: QAOA crop allocation (Qiskit), VQC rice vs jute (PennyLane), VQE fertiliser chemistry (PennyLane) |
| [cases.html](https://avinashgopa.github.io/qml-beyond-the-hype/cases.html) | Case studies: quantum reservoir computing for Vidarbha ET0 and ENSO; where QML wins (quantum sensors) and a EuroSAT replication; QCNN vs CNN on crop images; QCNN vs CNN on potato-disease field photos; the hybrid loop that links QUBO, QAOA, VQE and VQC |
| [quiz.html](https://avinashgopa.github.io/qml-beyond-the-hype/quiz.html) | Simple-to-medium multiple-choice quiz with explanations |

## Notebooks (`notebooks/`)
Each notebook comes as `_STUDENT` (exercises blank) and `_INSTRUCTOR` (solutions, executed outputs). All open in Google Colab from the
website and read their data from public sources or this repository. Notebooks that use Qiskit or PennyLane install them in their first cell.

- `CS4_QCNN_vs_CNN_Potato_Disease`: downloads the public Mendeley potato dataset (about 730 MB, no login). On a Colab CPU, set `N_SEEDS = 3`; the large reference networks (fine-tuned EfficientNet-B0) need a GPU runtime.
- `Notes_Hybrid_Loop_QUBO_QAOA_VQE_VQC`: companion to the theory notes; QUBO by brute force, QAOA, VQE for H<sub>2</sub> and a VQC, each written as one turn of the same hybrid loop. Runs in about a minute on a CPU.

## Theory notes
*The hybrid loop of a variational quantum model: QUBO, QAOA, VQE and VQC* (16 pages, English with Hindi terms): [PDF](https://avinashgopa.github.io/qml-beyond-the-hype/assets/notes_Variational_Quantum_Models.pdf) · [Word](https://avinashgopa.github.io/qml-beyond-the-hype/assets/notes_Variational_Quantum_Models.docx).

## Honesty notes
- Crop-allocation profits in Hands-on A are illustrative teaching numbers.
- Case study 2, Part A, uses **simulated** quantum-sensor data; no such sensor network exists yet.
- Case study 4: the published potato dataset contains photos filed under two different labels and same-class duplicates; these were removed before any train/test split.
- Every number on the pages and in the graphics is read from executed notebooks and results files, not typed by hand.

## Rebuild
```bash
PY=python   # an environment with numpy, pandas, scikit-learn, qiskit, pennylane, nbconvert, mistune, pygments, playwright
$PY common/nbbuild.py s1                                   # execute the in-browser notebooks, fill the numbers
$PY common/sitebuild.py story s1 s2 s3 hub quiz            # write docs/
$PY scripts/graphics/make_all.py                           # 16:9 graphical abstracts
$PY common/test_page.py basics.html --shots                # headless-browser test of a page
```

## Credits and licences
- Course text, code and graphics: Avyagraha Research and Analytics LLP.
- Data: Crop Recommendation dataset (Ingle 2020, Kaggle); NASA POWER; NOAA PSL Niño-3.4; EuroSAT (Helber et al. 2019); beans leaf images (Makerere AI Lab); potato leaf disease in uncontrolled environment (Shabrina et al. 2024, *Data in Brief* 52:109955; Mendeley Data doi:10.17632/ptz377bwb8.1, CC BY 4.0).
- Browser Python runs on [Pyodide](https://pyodide.org); charts use [Plotly](https://plotly.com/javascript/).
