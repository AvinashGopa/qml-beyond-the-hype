"""Companion notebook to the theory notes "Variational Quantum Models: QUBO, QAOA, VQE and VQC".

    ../.venv/bin/python scripts/notes_notebook.py

Writes notebooks/Notes_Hybrid_Loop_QUBO_QAOA_VQE_VQC_{INSTRUCTOR,STUDENT}.ipynb.
One function, hybrid_loop(), is written once and then reused for QAOA (farm QUBO), VQE (H2) and a VQC (rice vs jute),
so participants see that the three algorithms differ only in what goes into the five boxes of the loop.
The INSTRUCTOR copy is executed here on the Jupyter kernel qvaani-venv; the STUDENT copy has the outputs cleared and
three exercise cells. Numbers printed by this notebook come from its own run (PennyLane, Adam), so they can differ a
little from the hands-on notebooks (Qiskit + COBYLA for QAOA).
"""
import copy
import json
import sys
import tempfile
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "common"))
import shared as S  # noqa: E402
from nbbuild import footer  # noqa: E402

FILE = "Notes_Hybrid_Loop_QUBO_QAOA_VQE_VQC"
NOTES_PDF = S.PAGES + "assets/notes_Variational_Quantum_Models.pdf"

M = nbf.v4.new_markdown_cell
C = nbf.v4.new_code_cell


def header(role):
    return (f'<a href="{S.SITE}"><img src="{S.LOGO_URL}" width="170" align="right" alt="Avyagraha"></a>\n\n'
            "# One hybrid loop, three algorithms: QUBO + QAOA, VQE and VQC in Python\n"
            f"**{S.TOPIC}** · companion notebook to the theory notes\n\n{S.PROGRAMME_MD}\n\n"
            f"**{S.AUTHOR}** · {S.ROLE} · **{S.FIRM}** · [www.aviqlabs.com]({S.SITE})\n\n"
            f"[Theory notes (PDF)]({NOTES_PDF}) · [Case studies page]({S.PAGES}cases.html#loop) · [Hands-ons]({S.PAGES}handson.html)\n\n"
            "Every variational quantum model is the same loop: **(1) input → (2) encode → (3) trainable circuit U(θ) → (4) measure → "
            "(5) classical optimiser → back to (3)**. This notebook writes that loop **once**, as a Python function, and then runs it on\n"
            "* a farm plan written as a **QUBO** and solved with **QAOA** (6 qubits),\n"
            "* the hydrogen molecule with **VQE** (4 qubits), and\n"
            "* rice vs jute from four weather/soil numbers with a **VQC** (4 qubits).\n\n"
            "Everything runs on a simulator in a few minutes on a free Colab CPU. The farm profits are illustrative teaching numbers.\n\n"
            + ("**Participant copy:** outputs cleared. Run the cells from top to bottom (Shift + Enter); the three ✏️ exercises are at the end."
               if role == "STUDENT" else "**Instructor copy:** all cells executed; exercise answers are in the last cells."))


CELLS = [
    ("M", "## 0. Set-up\nColab does not have PennyLane, so the first cell installs it (about 30 s)."),
    ("C", '''import importlib, subprocess, sys
if importlib.util.find_spec("pennylane") is None:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "pennylane"], check=True)
import itertools, time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import pennylane as qml
from pennylane import numpy as pnp
print("PennyLane", qml.__version__)'''),
    ("M", """## 1. The hybrid loop, written once
Box 5 of the loop is an ordinary optimiser. It only needs a **cost function** `cost(theta)` that runs boxes 2–4 (prepare, apply U(θ), measure)
and returns one number. Everything quantum hides inside `cost`; the loop itself is plain Python."""),
    ("C", '''def hybrid_loop(cost, theta0, steps=100, lr=0.1, optimiser="adam", verbose=True):
    """Boxes 5 -> 3 -> 4 -> 5 ...: repeat 'measure the cost, update the angles'. Returns best angles and the cost history."""
    opt = qml.AdamOptimizer(lr) if optimiser == "adam" else qml.GradientDescentOptimizer(lr)
    theta = pnp.array(theta0, requires_grad=True)
    history = [float(cost(theta))]
    for step in range(steps):
        theta, c = opt.step_and_cost(cost, theta)          # the gradient comes from the circuit (parameter shift on hardware)
        history.append(float(cost(theta)))
    if verbose:
        print(f"start cost {history[0]:.5f}  ->  final cost {history[-1]:.5f}  after {steps} steps")
    return theta, history'''),
    ("M", """## 2. Box 1 for QAOA: a farm plan as a QUBO
Two plots must each grow exactly one of soybean, cotton or tur; the two plots share 10 units of water.
Variable `x[p*3 + c] = 1` means crop *c* on plot *p*: 6 yes/no decisions = 6 qubits.

$$f(x)=-\\sum \\text{profit}\\,x \\;+\\; A\\sum_p\\Big(\\sum_c x_{p,c}-1\\Big)^2 \\;+\\; B\\!\\!\\sum_{\\text{pairs over budget}}\\!\\! x_{1,c}\\,x_{2,c'}$$"""),
    ("C", '''CROPS = ["Soybean", "Cotton", "Tur"]
PROFIT = np.array([[42, 60, 38],      # plot 1 (irrigated), Rs thousand -- illustrative
                   [34, 50, 36]])     # plot 2 (rainfed)
WATER = np.array([4, 7, 3]); BUDGET = 10
N = 6

def build_qubo(A=100, B=100):
    Q = np.zeros((N, N)); const = 0.0
    for p in range(2):
        for c in range(3):
            Q[3*p + c, 3*p + c] += -PROFIT[p, c] - A          # -profit, and -A from A(sum x - 1)^2 (x^2 = x)
            for c2 in range(c + 1, 3):
                Q[3*p + c, 3*p + c2] += 2 * A                 # +2A x x'
        const += A
    for c1 in range(3):
        for c2 in range(3):
            if WATER[c1] + WATER[c2] > BUDGET:
                Q[c1, 3 + c2] += B                            # forbidden water-hungry pair
    return Q, const

def energy(Q, const, x):
    x = np.asarray(x); return float(x @ Q @ x + const)

def plan(x):
    return " | ".join("+".join(CROPS[c] for c in range(3) if x[3*p + c]) or "-" for p in range(2))

def feasible(x):
    x = np.asarray(x)
    if x[:3].sum() != 1 or x[3:].sum() != 1: return False
    return WATER[x[:3].argmax()] + WATER[x[3:].argmax()] <= BUDGET

Q, const = build_qubo()
rows = [dict(x="".join(map(str, b)), plan=plan(b), energy=energy(Q, const, b), feasible=feasible(b)) for b in itertools.product([0, 1], repeat=N)]
bf = pd.DataFrame(rows).sort_values("energy").reset_index(drop=True)
print("plans that obey every rule:", bf.feasible.sum(), "of", len(bf))
bf.head(6)'''),
    ("M", """### From QUBO to an Ising Hamiltonian
A qubit is measured as $z=\\pm1$, not $x\\in\\{0,1\\}$. Substitute $x_i=(1-z_i)/2$; every QUBO becomes
$H_C=\\sum_i h_iZ_i+\\sum_{i<j}J_{ij}Z_iZ_j+\\text{offset}$. The check below compares the two for all 64 plans."""),
    ("C", '''def qubo_to_ising(Q, const):
    h = np.zeros(N); J = {}; offset = const
    for i in range(N):
        offset += Q[i, i] / 2; h[i] -= Q[i, i] / 2
        for j in range(i + 1, N):
            q = Q[i, j] + Q[j, i]
            if q:
                offset += q / 4; h[i] -= q / 4; h[j] -= q / 4; J[(i, j)] = q / 4
    return h, J, offset

SCALE = 100.0                                    # divide energies by 100: nicer angles for the optimiser
h, J, offset = qubo_to_ising(Q / SCALE, const / SCALE)
H_C = qml.Hamiltonian(list(h) + list(J.values()),
                      [qml.PauliZ(i) for i in range(N)] + [qml.PauliZ(i) @ qml.PauliZ(j) for (i, j) in J])
z_of = lambda b: 1 - 2 * np.array(b)
diff = max(abs(SCALE * (sum(h[i] * z_of(b)[i] for i in range(N)) + sum(v * z_of(b)[i] * z_of(b)[j] for (i, j), v in J.items()) + offset)
               - energy(Q, const, b)) for b in itertools.product([0, 1], repeat=N))
print(f"{len(h)} Z terms + {len(J)} ZZ terms, offset {offset:.2f}; largest QUBO-vs-Ising difference over 64 plans: {diff:.1e}")
print("best plan:", bf.plan[0], " energy", bf.energy[0], " -> <H_C> at the optimum =", bf.energy[0] / SCALE - offset)'''),
    ("M", """## 3. QAOA in the loop (boxes 2–4)
Box 2: $|+\\rangle^{\\otimes 6}$ (every plan equally likely). Box 3: $p$ layers of cost $e^{-i\\gamma H_C}$ and mixer $e^{-i\\beta\\sum X}$.
Box 4: measure $\\langle H_C\\rangle$. Box 5: `hybrid_loop`, from 6 random starts; keep the best."""),
    ("C", '''dev6 = qml.device("default.qubit", wires=N)

def qaoa_layers(params, p):
    gammas, betas = params[:p], params[p:]
    for w in range(N):
        qml.Hadamard(wires=w)                                   # box 2
    for k in range(p):                                          # box 3
        for i in range(N):
            qml.RZ(2 * gammas[k] * h[i], wires=i)
        for (i, j), v in J.items():
            qml.IsingZZ(2 * gammas[k] * v, wires=[i, j])
        for w in range(N):
            qml.RX(2 * betas[k], wires=w)

def make_qaoa(p):
    @qml.qnode(dev6)
    def cost(params):
        qaoa_layers(params, p); return qml.expval(H_C)          # box 4
    @qml.qnode(dev6)
    def probs(params):
        qaoa_layers(params, p); return qml.probs(wires=range(N))
    return cost, probs

best_idx = int(bf.x[0], 2)
feas_idx = [int(x, 2) for x in bf.x[bf.feasible]]
rng = np.random.default_rng(7)
qaoa_rows, qaoa_hist = [], {}
for p in (1, 2, 3):
    cost, probs = make_qaoa(p)
    runs = [hybrid_loop(cost, np.concatenate([rng.uniform(0, np.pi, p), rng.uniform(0, np.pi / 2, p)]), steps=120, lr=0.05, verbose=False)
            for _ in range(6)]
    theta, hist = min(runs, key=lambda r: r[1][-1])
    pr = probs(theta)
    qaoa_hist[p] = hist
    qaoa_rows.append(dict(p=p, angles=2 * p, cost=round(hist[-1], 3), P_best=round(float(pr[best_idx]), 3),
                          P_feasible=round(float(pr[feas_idx].sum()), 3), most_likely=plan([int(b) for b in format(int(np.argmax(pr)), "06b")])))
qaoa = pd.DataFrame(qaoa_rows)
print("random guessing: P_best = 1/64 = 0.016, P_feasible = 6/64 = 0.094;  lowest possible cost =", round(bf.energy[0] / SCALE - offset, 2))
qaoa'''),
    ("C", '''cost, probs = make_qaoa(3)
shots = qml.device("default.qubit", wires=N, shots=4096, seed=2026)
@qml.qnode(shots)
def sample(params):
    qaoa_layers(params, 3); return qml.counts(wires=range(N))
theta3 = min([hybrid_loop(cost, np.concatenate([rng.uniform(0, np.pi, 3), rng.uniform(0, np.pi / 2, 3)]), steps=120, lr=0.05, verbose=False)
              for _ in range(6)], key=lambda r: r[1][-1])[0]
counts = sample(theta3)
top = sorted(counts.items(), key=lambda kv: -kv[1])[:8]
print("8 most frequent bit-strings in 4096 shots (p = 3):")
for b, n in top:
    x = [int(ch) for ch in b]
    print(f"  {b}  {plan(x):22s} {n:5d}   {'obeys the rules' if feasible(x) else 'breaks a rule'}")
good = [(energy(Q, const, [int(ch) for ch in b]), b) for b in counts if feasible([int(ch) for ch in b])]
print("best rule-abiding plan among the samples:", plan([int(ch) for ch in min(good)[1]]), "  profit Rs", -min(good)[0], "thousand")'''),
    ("M", """## 4. VQE in the loop: the hydrogen molecule
Box 1: the H$_2$ Hamiltonian (STO-3G basis, bond 0.7414 Å) as a sum of Pauli strings. Box 2: the Hartree–Fock state |1100⟩.
Box 3: one double-excitation gate, $\\cos\\tfrac{\\theta}{2}|1100\\rangle-\\sin\\tfrac{\\theta}{2}|0011\\rangle$. Box 4: $\\langle H\\rangle$.
The variational principle guarantees $\\langle H\\rangle_\\theta\\ge E_0$, so lowering the cost can only approach the true energy."""),
    ("C", '''symbols = ["H", "H"]
coords = np.array([[0.0, 0.0, -0.7414 / 2], [0.0, 0.0, 0.7414 / 2]]) / 0.529177210903     # Angstrom -> bohr
H_mol, nq = qml.qchem.molecular_hamiltonian(qml.qchem.Molecule(symbols, coords))
hf = qml.qchem.hf_state(electrons=2, orbitals=nq)
print("qubits:", nq, "  Pauli terms:", len(H_mol), "  Hartree-Fock bit-string:", hf)
dev4 = qml.device("default.qubit", wires=nq)

@qml.qnode(dev4)
def vqe_cost(theta):
    qml.BasisState(hf, wires=range(nq))                     # box 2
    qml.DoubleExcitation(theta[0], wires=[0, 1, 2, 3])      # box 3
    return qml.expval(H_mol)                                # box 4

theta_v, hist_v = hybrid_loop(vqe_cost, [0.0], steps=40, lr=0.4, optimiser="gd")
E_exact = float(np.linalg.eigvalsh(qml.matrix(H_mol, wire_order=range(nq))).min())
print(f"Hartree-Fock {hist_v[0]:.6f} Ha   VQE {hist_v[-1]:.6f} Ha (theta = {float(theta_v[0]):.3f})   exact {E_exact:.6f} Ha")
print(f"VQE error {1000 * (hist_v[-1] - E_exact):.4f} mHa (chemical accuracy = 1.6 mHa); correlation energy {1000 * (E_exact - hist_v[0]):.2f} mHa")'''),
    ("M", """## 5. VQC in the loop: rice or jute?
Box 1: 200 rows of the Crop Recommendation dataset (temperature, humidity, pH, rainfall). Box 2: one $R_Y(x_k)$ per qubit.
Box 3: two `StronglyEntanglingLayers` (24 angles) + a bias. Box 4: the average $\\langle Z\\rangle$, positive = rice.
Box 5: the same `hybrid_loop`, now on the mean squared error over a mini-batch. A logistic regression on the same four numbers is the yardstick."""),
    ("C", f'''from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
df = pd.read_csv("{S.DATA_URL}Crop_recommendation.csv")
df = df[df.label.isin(["rice", "jute"])]
X = df[["temperature", "humidity", "ph", "rainfall"]].values; y = np.where(df.label == "rice", 1, -1)
Xtr, Xte, ytr, yte = train_test_split(X, y, train_size=80, stratify=y, random_state=0)
sc = MinMaxScaler((0, np.pi)).fit(Xtr); Atr, Ate = sc.transform(Xtr), np.clip(sc.transform(Xte), 0, np.pi)   # fit on train only

@qml.qnode(dev4)
def vqc(weights, x):
    qml.AngleEmbedding(x, wires=range(4), rotation="Y")                          # box 2
    qml.StronglyEntanglingLayers(weights, wires=range(4))                       # box 3
    return qml.expval(qml.Hamiltonian([0.25] * 4, [qml.PauliZ(i) for i in range(4)]))   # box 4

shape = qml.StronglyEntanglingLayers.shape(n_layers=2, n_wires=4)
rng_v = np.random.default_rng(0)
theta0 = np.concatenate([rng_v.uniform(0, 2 * np.pi, np.prod(shape)), [0.0]])       # 24 angles + 1 bias = 25
predict = lambda th, A: pnp.stack([vqc(pnp.reshape(th[:-1], shape), a) + th[-1] for a in A])
t0 = time.time(); theta = pnp.array(theta0, requires_grad=True); opt = qml.AdamOptimizer(0.1); hist_c = []
for epoch in range(30):                                                          # box 5: same idea, mini-batches of 10
    for b in np.array_split(rng_v.permutation(len(Atr)), 8):
        theta = opt.step(lambda th: pnp.mean((predict(th, Atr[b]) - ytr[b]) ** 2), theta)
    hist_c.append(float(pnp.mean((predict(theta, Atr) - ytr) ** 2)))
acc_vqc = float(np.mean(np.sign(predict(theta, Ate)) == yte))
acc_lr = make_pipeline(StandardScaler(), LogisticRegression()).fit(Xtr, ytr).score(Xte, yte)
print(f"VQC (25 parameters) test accuracy {{acc_vqc:.3f}}   logistic regression (5 parameters) {{acc_lr:.3f}}   [{{time.time() - t0:.0f}} s]")'''),
    ("M", """## 6. The same loop, three times
The plot shows box 5 at work in each problem; the table lists what went into each box."""),
    ("C", '''fig, axs = plt.subplots(1, 3, figsize=(13, 3.4))
for p, hst in qaoa_hist.items():
    axs[0].plot(hst, label=f"p = {p}")
axs[0].axhline(bf.energy[0] / SCALE - offset, ls="--", c="k", lw=0.8, label="best plan"); axs[0].set_title("QAOA: <H_C>"); axs[0].legend(fontsize=8)
axs[1].plot(hist_v, c="C4"); axs[1].axhline(E_exact, ls="--", c="k", lw=0.8, label="exact"); axs[1].set_title("VQE: <H> (hartree)"); axs[1].legend(fontsize=8)
axs[2].plot(range(1, 31), hist_c, c="C2"); axs[2].set_title("VQC: mean squared error"); axs[2].set_xlabel("epoch")
for a in axs[:2]: a.set_xlabel("optimiser step")
plt.tight_layout(); plt.show()
pd.DataFrame({
    "1. input": ["farm QUBO, 6 yes/no decisions", "H2 molecule, %d Pauli terms" % len(H_mol), "200 rows, 4 features"],
    "2. encode": ["|+>^6", "Hartree-Fock |1100>", "RY(x_k) per qubit"],
    "3. circuit": ["p cost + mixer layers (2p angles)", "1 double excitation", "2 entangling layers (24 angles + bias)"],
    "4. measure": ["<H_C>, then samples", "<H>", "mean <Z>"],
    "5. optimiser": ["Adam, 6 starts", "gradient descent", "Adam, mini-batches"],
    "result": [f"P(best) = {qaoa.P_best.iloc[-1]} at p = 3", f"error {1000 * (hist_v[-1] - E_exact):.4f} mHa",
               f"test acc {acc_vqc:.3f} (log. reg. {acc_lr:.3f})"]}, index=["QAOA", "VQE", "VQC"])'''),
    ("M", """**Reading it honestly.** Brute force solves the 64-plan farm instantly; the exact H$_2$ energy comes from a 16 × 16 matrix; logistic regression
classifies rice vs jute as well as or better than the VQC. These examples teach the **workflow** of the loop, not a quantum advantage. The case studies on
the course site test where, if anywhere, the advantage appears."""),
    ("M", "## 7. Exercises ✏️"),
    ("X", '''# ✏️ Exercise 1: weaken the penalties to A = B = 10 and rebuild the brute-force table. Is the lowest-energy plan still allowed?
Q10, c10 = build_qubo(A=___, B=___)
low = min(itertools.product([0, 1], repeat=N), key=lambda b: energy(Q10, c10, b))
print(plan(low), energy(Q10, c10, low), "obeys the rules:", feasible(low))''',
     '''# ✏️ Exercise 1 (answer)
Q10, c10 = build_qubo(A=10, B=10)
low = min(itertools.product([0, 1], repeat=N), key=lambda b: energy(Q10, c10, b))
print(plan(low), energy(Q10, c10, low), "obeys the rules:", feasible(low))'''),
    ("X", '''# ✏️ Exercise 2: H2 at a stretched bond of 2.0 Angstrom. How large is the correlation energy now, and does one parameter still reach the exact energy?
d = ___
H2s, _ = qml.qchem.molecular_hamiltonian(qml.qchem.Molecule(symbols, np.array([[0, 0, -d / 2], [0, 0, d / 2]]) / 0.529177210903))
@qml.qnode(dev4)
def stretched(theta):
    qml.BasisState(hf, wires=range(4)); qml.DoubleExcitation(theta[0], wires=[0, 1, 2, 3]); return qml.expval(H2s)
th, hs = hybrid_loop(stretched, [0.0], steps=60, lr=0.4, optimiser="gd")
Ex = float(np.linalg.eigvalsh(qml.matrix(H2s, wire_order=range(4))).min())
print(f"correlation {1000 * (Ex - hs[0]):.1f} mHa, VQE error {1000 * (hs[-1] - Ex):.4f} mHa")''',
     '''# ✏️ Exercise 2 (answer)
d = 2.0
H2s, _ = qml.qchem.molecular_hamiltonian(qml.qchem.Molecule(symbols, np.array([[0, 0, -d / 2], [0, 0, d / 2]]) / 0.529177210903))
@qml.qnode(dev4)
def stretched(theta):
    qml.BasisState(hf, wires=range(4)); qml.DoubleExcitation(theta[0], wires=[0, 1, 2, 3]); return qml.expval(H2s)
th, hs = hybrid_loop(stretched, [0.0], steps=60, lr=0.4, optimiser="gd")
Ex = float(np.linalg.eigvalsh(qml.matrix(H2s, wire_order=range(4))).min())
print(f"correlation {1000 * (Ex - hs[0]):.1f} mHa, VQE error {1000 * (hs[-1] - Ex):.4f} mHa")'''),
    ("X", '''# ✏️ Exercise 3: the standard error of <Z> from S shots is sqrt((1 - <Z>^2) / S). How many shots give SE = 0.01 when <Z> = 0.2?
Z = 0.2
S_needed = ___
print(S_needed, "shots;  check SE =", np.sqrt((1 - Z ** 2) / S_needed))''',
     '''# ✏️ Exercise 3 (answer)
Z = 0.2
S_needed = int(np.ceil((1 - Z ** 2) / 0.01 ** 2))
print(S_needed, "shots;  check SE =", np.sqrt((1 - Z ** 2) / S_needed))'''),
]


def build(role):
    nb = nbf.v4.new_notebook()
    nb.metadata = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                   "language_info": {"name": "python"}, "colab": {"provenance": []}}
    cells = [M(header(role))]
    for item in CELLS:
        if item[0] == "M":
            cells.append(M(item[1]))
        elif item[0] == "C":
            cells.append(C(item[1]))
        else:                                    # exercise: blank for students, answer for instructors
            cells.append(C(item[1] if role == "STUDENT" else item[2]))
    cells.append(M(footer()))
    nb.cells = cells
    return nb


def main():
    from nbconvert.preprocessors import ExecutePreprocessor
    out = ROOT / "notebooks"
    inst = build("INSTRUCTOR")
    with tempfile.TemporaryDirectory() as d:
        ExecutePreprocessor(timeout=1800, kernel_name="qvaani-venv").preprocess(inst, {"metadata": {"path": d}})
    errs = [o for c in inst.cells if c.cell_type == "code" for o in c.outputs if o.output_type == "error"]
    assert not errs, errs[0]
    for c in inst.cells:
        if c.cell_type == "code":
            c.outputs = [o for o in c.outputs if not (o.output_type == "stream" and o.name == "stderr")]
    st = build("STUDENT")
    for nb, role in ((inst, "INSTRUCTOR"), (st, "STUDENT")):
        nb.nbformat, nb.nbformat_minor = 4, 4
        for c in nb.cells:
            c.pop("id", None)
        p = out / f"{FILE}_{role}.ipynb"
        nbf.write(nb, p)
        txt = p.read_text(encoding="utf-8")
        assert "/Users/" not in txt and "/var/folders" not in txt, role
    texts = "\n".join("".join(o.get("text", "")) for c in inst.cells if c.cell_type == "code" for o in c.outputs if o.output_type == "stream")
    print(texts)
    (ROOT / "results" / "notes_notebook.txt").write_text(texts, encoding="utf-8")


if __name__ == "__main__":
    main()
