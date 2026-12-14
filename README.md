# Beyond the Hype: Exploring the Potential of Quantum Machine Learning for Agriculture and Climate Science

**दिखावे से परे: कृषि एवं जलवायु विज्ञान में क्वांटम मशीन लर्निंग की संभावनाओं का अन्वेषण**

AICTE-VAANI three-day workshop **"Quantum India: Next-Generation Technologies for a Smart Future"**, Dept. of Information Technology,
G H Raisoni College of Engineering, Nagpur, 17–19 December 2026. Session X, Saturday 19 December 2026.

**Dr. Avinash Gopa** · Founder & CEO · **Avyagraha Research and Analytics LLP** · [www.aviqlabs.com](https://www.aviqlabs.com)

**Course website:** https://avinashgopa.github.io/qml-beyond-the-hype/

Why were quantum computers imagined, why did machine learning turn to them, and what will they change? The site tells that story,
explains the building blocks, puts quantum optimisation, classification and chemistry to work on farm problems, and then tests the
claims honestly against tuned classical models in three case studies.

## Pages

| Page | What it is |
|---|---|
| [index.html](https://avinashgopa.github.io/qml-beyond-the-hype/) | Course home: plan, three ways in, graphical abstracts, all notebooks in Colab, English–Hindi glossary |
| [story.html](https://avinashgopa.github.io/qml-beyond-the-hype/story.html) | The story: why quantum, why quantum machine learning, and what impact, with interactive widgets and an honest scoreboard |
| [basics.html](https://avinashgopa.github.io/qml-beyond-the-hype/basics.html) | Session 1: qubits, measurement, gates, interference, entanglement, encoding, variational circuits; a simulator and a classifier in NumPy that run in the browser |
| [handson.html](https://avinashgopa.github.io/qml-beyond-the-hype/handson.html) | Session 2: QAOA crop allocation (Qiskit), VQC rice vs jute (PennyLane), VQE fertiliser chemistry (PennyLane) |
| [cases.html](https://avinashgopa.github.io/qml-beyond-the-hype/cases.html) | Case studies: quantum reservoir computing for Vidarbha ET0 and ENSO; where QML wins (quantum sensors) and a EuroSAT replication; QCNN vs CNN on crop images |
| [quiz.html](https://avinashgopa.github.io/qml-beyond-the-hype/quiz.html) | Simple-to-medium multiple-choice quiz with explanations |

## Notebooks (`notebooks/`)
Each notebook comes as `_STUDENT` (exercises blank) and `_INSTRUCTOR` (solutions, executed outputs). All open in Google Colab from the
website and read their data from public sources or this repository. Notebooks that use Qiskit or PennyLane install them in their first cell.

## Honesty notes
- Crop-allocation profits in Hands-on A are illustrative teaching numbers.
- Case study 2, Part A, uses **simulated** quantum-sensor data; no such sensor network exists yet.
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
- Data: Crop Recommendation dataset (Ingle 2020, Kaggle); NASA POWER; NOAA PSL Niño-3.4; EuroSAT (Helber et al. 2019); beans leaf images (Makerere AI Lab).
- Browser Python runs on [Pyodide](https://pyodide.org); charts use [Plotly](https://plotly.com/javascript/).
