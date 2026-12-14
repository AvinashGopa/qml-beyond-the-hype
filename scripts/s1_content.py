"""Session 1 · Building blocks: practical notebooks (Part B). Every non-Qiskit cell runs in the browser (Pyodide).

NB1  Qubits from scratch: a tiny state-vector simulator in NumPy          (≈ 30 min)
NB2  A quantum classifier from scratch: rice vs jute with a NumPy VQC     (≈ 40 min)

The speaker's measured numbers (lecture_results.json of the L1 lecture, handsonB_results.json of Hands-on B) are read
here at build time and written into the code as literals, so the notebooks stay self-contained in Colab.
Build:  python common/nbbuild.py s1      (kernel qvaani-venv)
"""
import json
from pathlib import Path

from shared import C, COLAB, FLOW, HEAVY, I, M, SETUP, TEACH, X

ROOT = Path(__file__).resolve().parents[1]
_CACHE = ROOT / "results" / "s1_speaker_numbers.json"


def _speaker():
    """The speaker's own results files (read-only), cached in results/ so a rebuild works without the parent folder."""
    q = ROOT.parent
    try:
        lec = json.loads((q / "L1_Lecture_QML_Agri_Climate" / "results" / "lecture_results.json").read_text())
        hb = json.loads((q / "HB_VQC_Crop_Classifier" / "results" / "handsonB_results.json").read_text())
        out = {"lecture": lec, "hb": {k: hb[k] for k in ("summary", "shots_effect_seed0", "kernel_block_means",
                                                         "vqc_n_params", "repeated_splits")}}
        _CACHE.parent.mkdir(exist_ok=True)
        _CACHE.write_text(json.dumps(out, indent=1))
        return out
    except FileNotFoundError:
        return json.loads(_CACHE.read_text())


SPK = _speaker()
LEC, HB = SPK["lecture"], SPK["hb"]
_SD_Q = {int(n): round(v, 4) for n, v in LEC["shots_sd_observed"].items()}
_C3 = LEC["three_circuits_1000_shots"]
_BP = {int(n): float(f"{v:.3g}") for n, v in LEC["barren_plateau_var"].items()}
_HBS = {k: (round(v["mean"], 3), round(v["sd"], 3)) for k, v in HB["summary"].items()}
_HBSHOT = {k: round(v["mean"], 3) for k, v in HB["shots_effect_seed0"].items()}

META = {"ho": "s1", "label": "Session 1", "title": "Quantum building blocks and a quantum classifier from scratch",
        "page": "basics.html",
        "data_note": "Notebook 1 needs no data: every number comes from the simulator you write. Notebook 2 uses the public "
                     "*Crop Recommendation* dataset (Ingle 2020, Kaggle; `Crop_recommendation.csv`), the same 100 rice + 100 jute "
                     "rows and four features (temperature, humidity, ph, rainfall) as Hands-on B. It is a teaching dataset, not "
                     "plot-level field data. All quantum results are **exact simulations on a classical computer**, not hardware."}

NOTEBOOKS, KEYS, CHECKS = {}, {}, {}

# ====================================================================================================== NB1
NOTEBOOKS["1"] = dict(
    file="S1_NB1_Qubits_From_Scratch", title="Qubits from scratch: a state-vector simulator in NumPy",
    parts="≈ 30 min · kets, gates, measurement, interference, entanglement, shot noise, memory",
    intro="""
A quantum computer is hard to picture until you have built one yourself, at least on paper. In this notebook you write a
**complete simulator of small quantum circuits in about 30 lines of NumPy**: a qubit is a vector of two complex numbers, a
gate is a 2 × 2 matrix, two qubits are joined by the Kronecker product, and a measurement is a random draw. With it you
re-run the three one-line circuits of the lecture (superposition, interference, entanglement), repeat the speaker's
shot-noise experiment, and see why 50 qubits cannot be simulated this way. Every cell runs here in your browser.
""",
    cells=[
        SETUP("\nnp.set_printoptions(precision=4, suppress=True)"),
        FLOW("sim_nb", "How our simulator works: state, gates, probabilities, shots"),
        M("## 1 · A qubit is two numbers"),
        M("""
A classical **bit** (बिट) is a switch: 0 or 1. A **qubit** (क्यूबिट) is described by two **amplitudes** (आयाम) $\\alpha$ and
$\\beta$, written $|\\psi\\rangle = \\alpha|0\\rangle + \\beta|1\\rangle$. In code that is simply a vector of two complex numbers.
Reading the qubit gives 0 with probability $|\\alpha|^2$ and 1 with probability $|\\beta|^2$, so the squares must add up to 1.
Below, a qubit that will read 1 thirty per cent of the time, like a farmer who sows tur on 3 of every 10 plots.
"""),
        C('''
ket0 = np.array([1, 0], dtype=complex)        # |0>
ket1 = np.array([0, 1], dtype=complex)        # |1>

alpha, beta = np.sqrt(0.7), np.sqrt(0.3)      # amplitudes, NOT probabilities
psi = alpha * ket0 + beta * ket1

def show(state):
    """Table of basis states, amplitudes and probabilities of a state vector (qubit 0 is the LEFT bit)."""
    n = int(np.log2(len(state)))
    return pd.DataFrame({"basis state": ["|" + format(i, f"0{n}b") + "⟩" for i in range(len(state))],
                         "amplitude": [f"{a.real:+.4f} {a.imag:+.4f}i" for a in state],
                         "probability": np.round(np.abs(state) ** 2, 4)})

print("state vector:", psi)
print("sum of probabilities:", round(float(np.sum(np.abs(psi) ** 2)), 12))
show(psi)
'''),
        I("""
The state is just the vector [{{a_psi}}, {{b_psi}}]. The probabilities are the **squares** of the amplitudes, 0.7 and 0.3,
and they add up to {{norm_psi}}. Nothing here is mysterious yet: the quantum part begins when amplitudes are **negative or
complex** and can cancel (section 4).
"""),
        M("## 2 · Gates are matrices"),
        M("""
A **quantum gate** (क्वांटम गेट) is a 2 × 2 complex matrix $U$ that keeps the total probability at 1 (a *unitary*:
$U^\\dagger U = I$). Applying the gate is one matrix-vector product, `U @ psi`. The five gates of this session:

| gate | what it does |
|---|---|
| X | NOT gate: swaps the amplitudes of 0 and 1 |
| H (Hadamard) | turns 0 into an equal mix of 0 and 1 |
| RY(θ) | tilts the state by angle θ on the Bloch sphere: $P(1) = \\sin^2(\\theta/2)$ |
| RZ(φ) | turns the state about the vertical axis: changes the **phase**, not the probabilities |
| CNOT | two-qubit gate: flips the second qubit when the first is 1 (section 5) |
"""),
        C('''
X = np.array([[0, 1], [1, 0]], dtype=complex)
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
I2 = np.eye(2, dtype=complex)

def RY(theta):
    c, s = np.cos(theta / 2), np.sin(theta / 2)
    return np.array([[c, -s], [s, c]], dtype=complex)

def RZ(phi):
    return np.array([[np.exp(-0.5j * phi), 0], [0, np.exp(0.5j * phi)]], dtype=complex)

def is_unitary(U):
    return np.allclose(U.conj().T @ U, np.eye(len(U)))

print("X|0> =", X @ ket0, "   H|0> =", H @ ket0)
print("unitary?  X:", is_unitary(X), " H:", is_unitary(H), " RY(1.2):", is_unitary(RY(1.2)), " RZ(0.7):", is_unitary(RZ(0.7)))

# RY tilts |0> towards |1>: compare the simulated P(1) with the formula sin^2(theta/2)
theta_p03 = 2 * np.arcsin(np.sqrt(0.3))                 # the angle that gives P(1) = 0.3
angles = np.radians([0, 45, 90, 135, 180]).tolist() + [theta_p03]
ry_table = pd.DataFrame({"theta (degrees)": np.round(np.degrees(angles), 1),
                         "P(1) simulated": [abs((RY(t) @ ket0)[1]) ** 2 for t in angles],
                         "sin^2(theta/2)": [np.sin(t / 2) ** 2 for t in angles]})
ry_table.round(4)
'''),
        I("""
All four gates are unitary. RY behaves exactly as the Bloch-sphere picture says: 90° gives P(1) = 0.5, 180° turns |0⟩ into
|1⟩, and the angle **{{theta_p03_deg}}°** gives P(1) = 0.3 (the setting of the speaker's shot experiment). The simulated column
and the formula agree to {{ry_max_diff}}: the formula *is* what the matrix does.
"""),
        M("## 3 · Measurement is sampling"),
        M("""
**Measurement** (मापन) gives one random outcome, with the probabilities above, and destroys the superposition. One run of a
circuit is called a **shot** (शॉट). To learn the probabilities we run many shots and count, exactly as a survey estimates
a proportion from a sample (**sampling**, प्रतिचयन). Our `measure` function does that with NumPy's random generator, seeded so
that everyone gets the same numbers.
"""),
        C('''
rng = np.random.default_rng(2026)

def measure(state, shots, rng=rng):
    """Sample `shots` outcomes from |amplitude|^2 and return the counts per bit string."""
    n = int(np.log2(len(state)))
    p = np.abs(state) ** 2
    outcomes = rng.choice(len(state), size=shots, p=p / p.sum())
    counts = np.bincount(outcomes, minlength=len(state))
    return {format(i, f"0{n}b"): int(c) for i, c in enumerate(counts) if c > 0}

plus = H @ ket0                                  # superposition: (|0> + |1>)/sqrt(2)
counts_H = measure(plus, 1000)
print("H|0>, exact probabilities:", np.round(np.abs(plus) ** 2, 4))
print("H|0>, 1000 shots:", counts_H)
se_count = np.sqrt(1000 * 0.5 * 0.5)
print(f"expected 500 ± {se_count:.1f} (one standard error) of each")
'''),
        I("""
The exact probabilities are 0.5 and 0.5, but 1000 shots gave **{{h0}} zeros and {{h1}} ones**. That is sampling noise, not an
error: the standard error of a count of 1000 fair draws is {{se_count}}, so anything within about ±30 of 500 is normal. The
speaker's Qiskit run of the same circuit gave {{spk_h0}} and {{spk_h1}}: {{h_same_note}}. Change the seed and the counts change.
"""),
        M("## 4 · Interference: two H gates cancel"),
        M("""
Apply H twice. If H were a coin toss, the result would still be 50:50. It is not: the two routes to 1 carry amplitudes
$+\\tfrac12$ and $-\\tfrac12$ and **cancel**. This is **interference** (व्यतिकरण), the real engine of quantum algorithms.
We follow the two routes by hand, then let the matrices do it.
"""),
        C('''
# route by route: H|0> = (|0> + |1>)/sqrt2 ;  H|1> = (|0> - |1>)/sqrt2
a = H @ ket0
route_via_0 = a[0] * (H @ ket0)                  # went to 0 first, then H again
route_via_1 = a[1] * (H @ ket1)                  # went to 1 first, then H again
print("amplitude reaching |1> via 0:", np.round(route_via_0[1], 4), "  via 1:", np.round(route_via_1[1], 4))
print("total amplitude of |1>:", np.round(route_via_0[1] + route_via_1[1], 4))

HH = H @ H
print("H @ H =\\n", HH.real.round(4))
counts_HH = measure(HH @ ket0, 1000)
print("H, H on |0>, 1000 shots:", counts_HH)

# a phase is invisible to one measurement, but not to interference
print("P(1) of H|0> and of RZ(pi)H|0>:", np.round(abs((H @ ket0)[1]) ** 2, 4), np.round(abs((RZ(np.pi) @ H @ ket0)[1]) ** 2, 4))
print("P(1) after H, RZ(pi), H:", np.round(abs((H @ RZ(np.pi) @ H @ ket0)[1]) ** 2, 4))
'''),
        I("""
The two routes to |1⟩ arrive with **{{route0}}** and **{{route1}}**: they add to {{route_sum}}, so H·H is the identity
matrix and all **{{hh0}} of 1000 shots read 0** (the speaker's Qiskit run: {{spk_hh0}} of 1000). The last two lines show why
phase matters: RZ(π) does not change the 50:50 probabilities of H|0⟩ at all, yet after a second H the qubit reads 1 with
probability {{phase_p1}}. Probabilities can only add; amplitudes can cancel. A quantum algorithm is useful only when it
arranges such cancellations so that wrong answers vanish; measuring a superposition alone gives one random answer.
"""),
        X("Exercise 1 · A qubit with P(1) = 0.64",
          "Use the lecture's question: if α = 0.6 (real and positive), what must β be? Build the state, check that it is "
          "normalised, and measure it 1000 times.",
          '''
alpha_x = 0.6
beta_x = ____                       # hint: alpha^2 + beta^2 = 1
state_x = alpha_x * ket0 + beta_x * ket1
print("sum of probabilities:", np.sum(np.abs(state_x) ** 2))
print(measure(state_x, 1000))
''', '''
alpha_x = 0.6
beta_x = np.sqrt(1 - alpha_x ** 2)  # 0.8, because 0.36 + 0.64 = 1
state_x = alpha_x * ket0 + beta_x * ket1
print("sum of probabilities:", np.sum(np.abs(state_x) ** 2))
print(measure(state_x, 1000))       # about 360 zeros and 640 ones
'''),
        M("## 5 · Two qubits: the Kronecker product, CNOT and a Bell state"),
        M("""
Two qubits need **four** amplitudes, one for each of 00, 01, 10, 11. The joint state of two separate qubits is their
**Kronecker product** `np.kron(a, b)`, and a gate on one qubit becomes `np.kron(gate, I)` (first qubit) or `np.kron(I, gate)`
(second qubit). Here qubit 0 is the **left** bit. CNOT flips the right bit when the left bit is 1. H followed by CNOT gives
the **Bell state** $(|00\\rangle + |11\\rangle)/\\sqrt2$: **entanglement** (क्वांटम उलझाव).
"""),
        C('''
CNOT = np.array([[1, 0, 0, 0],
                 [0, 1, 0, 0],
                 [0, 0, 0, 1],
                 [0, 0, 1, 0]], dtype=complex)        # |10> -> |11>, |11> -> |10>

ket00 = np.kron(ket0, ket0)
bell = CNOT @ np.kron(H, I2) @ ket00                  # H on qubit 0, then CNOT (control 0, target 1)
display(show(bell))

counts_bell = measure(bell, 1000)
print("Bell state, 1000 shots:", counts_bell)

# each qubit alone looks like a fair coin, yet the two always agree
p_bell = np.abs(bell) ** 2
shots = rng.choice(4, size=1000, p=p_bell / p_bell.sum())
left, right = shots // 2, shots % 2
print(f"left qubit reads 1 in {left.mean():.1%} of shots, right qubit in {right.mean():.1%}; they agree in {np.mean(left == right):.0%}")
'''),
        M("""
Is the Bell state just two coins glued together? If it were a **product** of two one-qubit states, `np.kron(a, b)`, then
the 2 × 2 table of its amplitudes (rows = left bit, columns = right bit) would have only **one** non-zero singular value
(rank 1). An entangled state has more than one. This is the *Schmidt* test, done with one SVD.
"""),
        C('''
def schmidt_values(two_qubit_state):
    """Singular values of the 2 x 2 amplitude table: one non-zero value = product state, two = entangled."""
    return np.linalg.svd(two_qubit_state.reshape(2, 2), compute_uv=False)

product = np.kron(RY(1.0) @ ket0, H @ ket0)
print("product state :", schmidt_values(product).round(4))
print("Bell state    :", schmidt_values(bell).round(4))
'''),
        I("""
The Bell state has amplitude {{bell_amp}} on |00⟩ and on |11⟩ and **exactly zero** on |01⟩ and |10⟩. In 1000 shots it gave
**{{bell00}} × 00 and {{bell11}} × 11**, and never 01 or 10 (the speaker's Qiskit run: {{spk_b00}} and {{spk_b11}}). Each qubit
alone reads 1 about half the time, yet the two always agree. The SVD makes the difference precise: a product state has one
non-zero Schmidt value, the Bell state has two equal ones ({{bell_schmidt}}), so it cannot be written as "qubit A in some state
and qubit B in some state". This correlation cannot send a message: each side alone sees only a fair coin.
"""),
        X("Exercise 2 · The other Bell state",
          "Put an X gate on the **right** qubit before the CNOT (keep the H on the left qubit). Which two outcomes appear now?",
          '''
other = CNOT @ np.kron(I2, ____) @ np.kron(H, I2) @ ket00
display(show(other))
print(measure(other, 1000))
''', '''
other = CNOT @ np.kron(I2, X) @ np.kron(H, I2) @ ket00
display(show(other))
print(measure(other, 1000))    # only 01 and 10: the two qubits now always DISAGREE, still entangled
'''),
        M("## 6 · Shot noise: repeating the speaker's experiment"),
        M("""
How many shots are enough? Set RY so that P(1) = 0.3, estimate it from n shots, and repeat 40 times for each n. The
spread of the 40 estimates should follow the survey formula $\\mathrm{SE} = \\sqrt{p(1-p)/n}$. The speaker ran exactly this
experiment with Qiskit's sampler; its observed standard deviations are in the last column.
"""),
        C(f'''
p_true = 0.3
state_p = RY(2 * np.arcsin(np.sqrt(p_true))) @ ket0
speaker_qiskit_sd = {_SD_Q}      # lecture_results.json (Qiskit StatevectorSampler, 40 repeats)

rows = []
for n in [10, 30, 100, 300, 1000, 3000, 10000]:
    estimates = [measure(state_p, n).get("1", 0) / n for _ in range(40)]
    rows.append(dict(shots=n, mean_estimate=np.mean(estimates), sd_ours=np.std(estimates, ddof=1),
                     se_formula=np.sqrt(p_true * (1 - p_true) / n), sd_speaker_qiskit=speaker_qiskit_sd[n]))
shot_table = pd.DataFrame(rows).set_index("shots")
display(shot_table.round(4))

fig, ax = plt.subplots(figsize=(6.5, 3.6))
ax.loglog(shot_table.index, shot_table.se_formula, "-", color="0.4", label="formula sqrt(p(1-p)/n)")
ax.loglog(shot_table.index, shot_table.sd_ours, "o", color="#1F5C8B", label="our NumPy simulator")
ax.loglog(shot_table.index, shot_table.sd_speaker_qiskit, "s", mfc="none", color="#C0632B", label="speaker's Qiskit run")
ax.set_xlabel("shots n"); ax.set_ylabel("SD of the estimate of P(1)"); ax.legend()
plt.show()
'''),
        I("""
Both simulators follow the formula. At 100 shots the spread is {{sd100_ours}} here, {{sd100_spk}} in the speaker's Qiskit run, and
{{se100}} by the formula; at 10 000 shots it is {{sd10k_ours}}, {{sd10k_spk}} and {{se10k}}. Our observed SD stays within
{{sd_ratio_min}}–{{sd_ratio_max}} times the formula at every n (40 repeats estimate an SD only to about ±11 %). Because the error
falls as 1/√n, **halving it needs four times the shots**; for an SE of 0.01 at p ≈ 0.5 you need 2500 shots. Every quantum
output is an estimate of this kind: report the shot count and the uncertainty.
"""),
        X("Exercise 3 · Shots for a target error",
          "How many shots give SE = 0.01 when p = 0.5? Compute n from the formula, then check it with 40 repeats.",
          '''
p, target_se = 0.5, 0.01
n_needed = int(____)                      # rearrange SE = sqrt(p(1-p)/n)
half = H @ ket0
est = [measure(half, n_needed).get("1", 0) / n_needed for _ in range(40)]
print(n_needed, "shots -> observed SD", round(np.std(est, ddof=1), 4))
''', '''
p, target_se = 0.5, 0.01
n_needed = int(p * (1 - p) / target_se ** 2)   # 2500
half = H @ ket0
est = [measure(half, n_needed).get("1", 0) / n_needed for _ in range(40)]
print(n_needed, "shots -> observed SD", round(np.std(est, ddof=1), 4))
'''),
        M("## 7 · Why we cannot simply simulate big quantum computers"),
        M("""
Our simulator stores all $2^n$ complex amplitudes, 16 bytes each (NumPy's `complex128`). Every extra qubit **doubles** the
memory. We measure the real size of a state vector up to 20 qubits and extend the formula $16 \\times 2^n$ bytes to 50.
"""),
        C('''
def human(nbytes):
    for unit in ["B", "KB", "MB", "GB", "TB", "PB"]:
        if nbytes < 1000:
            return f"{nbytes:.1f} {unit}"
        nbytes /= 1000
    return f"{nbytes:.1f} EB"

measured = {n: np.zeros(2 ** n, dtype=complex).nbytes for n in (1, 2, 4, 10, 16, 20)}
print("measured NumPy sizes:", {n: human(b) for n, b in measured.items()})
print("formula 16 * 2**n holds:", all(b == 16 * 2 ** n for n, b in measured.items()))
memory = pd.DataFrame({"qubits": [10, 20, 30, 40, 50],
                       "bytes": [16 * 2 ** n for n in (10, 20, 30, 40, 50)]})
memory["memory"] = memory.bytes.apply(human)
memory
'''),
        I("""
The formula matches NumPy exactly. Ten qubits need {{mem10}}, twenty {{mem20}}, thirty {{mem30}} (a workstation), forty
{{mem40}} (a supercomputer) and fifty **{{mem50}}**, beyond any machine. The 4 and 6 qubits of the hands-on sessions are tiny:
a laptop simulates them exactly, which is why everything in this course runs in a browser. Clever simulators (tensor
networks) can handle some larger circuits with special structure, which is why claims of quantum advantage are often
challenged by better classical simulations.
"""),
        X("Exercise 4 · A gate on any qubit",
          "Write `on(gate, q, n)`, the 2ⁿ × 2ⁿ matrix that applies a one-qubit gate to qubit q of n qubits (qubit 0 = left). "
          "Use it to put H on every qubit of |000⟩. What should the 8 probabilities be?",
          '''
def on(gate, q, n):
    mats = [gate if k == q else I2 for k in range(n)]
    out = mats[0]
    for m in mats[1:]:
        out = ____                     # Kronecker product of out and m
    return out

state3 = np.zeros(8, dtype=complex); state3[0] = 1
for q in range(3):
    state3 = on(H, q, 3) @ state3
show(state3)
''', '''
def on(gate, q, n):
    mats = [gate if k == q else I2 for k in range(n)]
    out = mats[0]
    for m in mats[1:]:
        out = np.kron(out, m)
    return out

state3 = np.zeros(8, dtype=complex); state3[0] = 1
for q in range(3):
    state3 = on(H, q, 3) @ state3
show(state3)          # every one of the 8 bit strings has probability 1/8 = 0.125
'''),
        M("## 8 · Check: the same Bell circuit in Qiskit"),
        M("""
The industry tool for the same job is **Qiskit**. It does not run in the browser, so the next cell runs in Colab or
Jupyter; its output was saved when this notebook was built. Note that Qiskit numbers qubits from the **right** of a bit
string (qubit 0 is the rightmost bit), the opposite of our convention; the Bell state is symmetric, so here both agree.
"""),
        COLAB("!pip -q install qiskit"),
        HEAVY('''
from qiskit import QuantumCircuit, __version__ as qiskit_version
from qiskit.quantum_info import Statevector
from qiskit.primitives import StatevectorSampler

qc = QuantumCircuit(2)
qc.h(0)
qc.cx(0, 1)
print(qc.draw(output="text"))
sv = Statevector(qc).data
print("Qiskit", qiskit_version, "amplitudes:", np.round(sv, 4))
print("our NumPy amplitudes:  ", np.round(bell, 4))
qiskit_agrees = bool(np.allclose(sv, bell))
print("same state:", qiskit_agrees)
qc.measure_all()
counts_qiskit = StatevectorSampler(seed=2026).run([qc], shots=1000).result()[0].data.meas.get_counts()
print("Qiskit sampler, 1000 shots:", dict(sorted(counts_qiskit.items())))
'''),
        I("""
Qiskit's state vector equals ours ({{qiskit_agrees}}), and its sampler again gives only 00 and 11 ({{qiskit_counts_txt}}). Your 30 lines of NumPy
are a correct (small) quantum simulator. What you have built, and what it means:

- a qubit is a vector of **amplitudes**; a gate is a **unitary matrix**; a measurement is a **random sample**;
- **interference** (H·H) and **entanglement** (the Bell state) are visible directly in the vector;
- every output is an **estimate** with a standard error √(p(1−p)/n);
- the memory doubles with every qubit: {{mem50}} for 50 qubits.

**Limitations.** This is an exact, noise-free simulation. Real hardware adds noise at every gate, and its shots cost time
and money. Notebook 2 uses the same ideas to build and train a small quantum classifier.
"""),
        TEACH("""
Pause at section 4 and ask the room to predict the counts of H, H before running the cell (most will say 50:50). In
section 5 ask: "the left qubit reads 1; what does the right one read?" If time is short, skip Exercise 4 and the Qiskit cell.
"""),
    ],
)

KEYS["1"] = {
    "a_psi": "round(float(psi[0].real), 4)", "b_psi": "round(float(psi[1].real), 4)",
    "norm_psi": "round(float(np.sum(np.abs(psi) ** 2)), 6)",
    "theta_p03_deg": "round(float(np.degrees(theta_p03)), 1)",
    "ry_max_diff": "f'{float(np.max(np.abs(ry_table.iloc[:, 1] - ry_table.iloc[:, 2]))):.0e}'",
    "h0": "counts_H.get('0', 0)", "h1": "counts_H.get('1', 0)", "se_count": "round(float(se_count), 1)",
    "spk_h0": f"{_C3['H'].get('0', 0)}", "spk_h1": f"{_C3['H'].get('1', 0)}", "spk_hh0": f"{_C3['H-H'].get('0', 0)}",
    "spk_b00": f"{_C3['Bell'].get('00', 0)}", "spk_b11": f"{_C3['Bell'].get('11', 0)}",
    "route0": "f'{route_via_0[1].real:+.2f}'", "route1": "f'{route_via_1[1].real:+.2f}'",
    "route_sum": "round(abs(route_via_0[1] + route_via_1[1]), 6)", "hh0": "counts_HH.get('0', 0)",
    "phase_p1": "round(float(abs((H @ RZ(np.pi) @ H @ ket0)[1]) ** 2), 4)",
    "bell_amp": "round(float(bell[0].real), 4)", "bell00": "counts_bell.get('00', 0)", "bell11": "counts_bell.get('11', 0)",
    "bell_schmidt": "', '.join(f'{v:.4f}' for v in schmidt_values(bell))",
    "left_p1": "round(100 * float(left.mean()), 1)", "agree_pct": "round(100 * float(np.mean(left == right)), 1)",
    "sd100_ours": "round(float(shot_table.loc[100, 'sd_ours']), 3)", "sd100_spk": "round(float(shot_table.loc[100, 'sd_speaker_qiskit']), 3)",
    "se100": "round(float(shot_table.loc[100, 'se_formula']), 3)",
    "sd10k_ours": "round(float(shot_table.loc[10000, 'sd_ours']), 4)", "sd10k_spk": "round(float(shot_table.loc[10000, 'sd_speaker_qiskit']), 4)",
    "se10k": "round(float(shot_table.loc[10000, 'se_formula']), 4)",
    "sd_ratio_min": "round(float((shot_table.sd_ours / shot_table.se_formula).min()), 2)",
    "sd_ratio_max": "round(float((shot_table.sd_ours / shot_table.se_formula).max()), 2)",
    "mem10": "memory.memory.iloc[0]", "mem20": "memory.memory.iloc[1]", "mem30": "memory.memory.iloc[2]",
    "mem40": "memory.memory.iloc[3]", "mem50": "memory.memory.iloc[4]",
    "qiskit_agrees": "'yes' if qiskit_agrees else 'NO'",
    "qiskit_counts": "json.dumps(dict(sorted(counts_qiskit.items())))",
    "qiskit_counts_txt": "', '.join(f'{k}: {v}' for k, v in sorted(counts_qiskit.items()))",
    "h_same_note": f"'exactly the same counts, because both draw from NumPy\\'s random generator started from seed 2026' if (counts_H.get('0', 0), counts_H.get('1', 0)) == ({_C3['H'].get('0', 0)}, {_C3['H'].get('1', 0)}) else 'a different sample of the same size, as expected'",
    # exported for the page (Part C), not shown in the notebook
    "shot_json": "shot_table.reset_index().round(5).to_json(orient='records')",
    "bell_counts_json": "json.dumps(counts_bell)",
}
CHECKS["1"] = [
    "abs(np.sum(np.abs(psi) ** 2) - 1) < 1e-12",
    "all(is_unitary(U) for U in (X, H, RY(1.2), RZ(0.7)))",
    "np.max(np.abs(ry_table.iloc[:, 1] - ry_table.iloc[:, 2])) < 1e-12",
    "abs(np.degrees(theta_p03) - 66.4) < 0.1",
    "abs(counts_H.get('0', 0) - 500) < 3 * se_count",
    "np.allclose(HH, np.eye(2)) and counts_HH == {'0': 1000}",
    "abs(route_via_0[1] - 0.5) < 1e-12 and abs(route_via_1[1] + 0.5) < 1e-12",
    "abs(abs((H @ RZ(np.pi) @ H @ ket0)[1]) ** 2 - 1) < 1e-12 and abs(abs((RZ(np.pi) @ H @ ket0)[1]) ** 2 - 0.5) < 1e-12",
    "set(counts_bell) == {'00', '11'} and abs(counts_bell['00'] - 500) < 50",
    "np.mean(left == right) == 1.0 and 0.44 < left.mean() < 0.56",
    "np.sum(schmidt_values(product) > 1e-9) == 1 and np.allclose(schmidt_values(bell), [2 ** -0.5, 2 ** -0.5])",
    "((shot_table.sd_ours / shot_table.se_formula).between(0.65, 1.4)).all()",
    "((shot_table.sd_speaker_qiskit / shot_table.se_formula).between(0.65, 1.4)).all()",
    "all(b == 16 * 2 ** n for n, b in measured.items()) and memory.memory.iloc[4] == '18.0 PB'",
    "qiskit_agrees and set(counts_qiskit) == {'00', '11'}",
]

# ====================================================================================================== NB2
NOTEBOOKS["2"] = dict(
    file="S1_NB2_Quantum_Classifier_From_Scratch", title="A quantum classifier from scratch: rice or jute?",
    parts="≈ 40 min · angle encoding, a 4-qubit VQC in NumPy, parameter-shift training, honest baselines, ablation, barren plateaus",
    intro="""
A farmer in the Ganga–Brahmaputra plains can grow **rice** (धान) or **jute** (पटसन) in the rainy season; both like heat, humidity
and water. Given a field's temperature, humidity, soil pH and rainfall, which crop does it resemble? Hands-on B answered
this with PennyLane. Here you build the **same kind of variational quantum classifier (वर्गीकारक) from scratch in NumPy**:
encode the four features as qubit rotations, add trainable rotations and a ring of CNOT gates, read ⟨Z⟩, and train it with
the **parameter-shift rule**. Then you test it honestly: the same five splits as Hands-on B, three tuned classical
**baselines** (आधार-रेखा), mean ± SD, and an ablation without the CNOTs. Everything is an exact simulation and runs in your
browser in well under a minute.
""",
    cells=[
        SETUP("\nimport time\nfrom sklearn.model_selection import train_test_split\nfrom sklearn.preprocessing import MinMaxScaler, StandardScaler\n"
              "from sklearn.pipeline import make_pipeline\nfrom sklearn.linear_model import LogisticRegression\nfrom sklearn.svm import SVC\n"
              "from sklearn.ensemble import RandomForestClassifier\nfrom sklearn.metrics import accuracy_score\n"
              "np.set_printoptions(precision=4, suppress=True)"),
        FLOW("vqc_nb", "This notebook: from four field numbers to an honest comparison"),
        M("## 1 · The data: 100 rice and 100 jute fields"),
        M("""
We use exactly the rows of Hands-on B: the 100 rice and 100 jute rows of the public *Crop Recommendation* dataset, and four
features: temperature (°C), relative humidity (%), soil pH and rainfall (mm). Label +1 = rice, −1 = jute.
"""),
        C('''
df = pd.read_csv(data_path("Crop_recommendation.csv"))
FEATURES = ["temperature", "humidity", "ph", "rainfall"]
d = df[df.label.isin(["rice", "jute"])].reset_index(drop=True)
X = d[FEATURES].values.astype(float)
y = np.where(d.label == "rice", 1, -1)            # +1 = rice, -1 = jute
print("full dataset:", df.shape, "| rice/jute rows:", len(d), dict(d.label.value_counts()))
display(d.groupby("label")[FEATURES].mean().round(2))

fig, ax = plt.subplots(figsize=(6.5, 3.8))
for lab, col in (("rice", "#1F5C8B"), ("jute", "#C0632B")):
    s = d[d.label == lab]
    ax.scatter(s.rainfall, s.humidity, s=16, c=col, label=lab, alpha=0.75)
ax.set_xlabel("rainfall (mm)"); ax.set_ylabel("humidity (%)"); ax.legend()
plt.show()
'''),
        I("""
Rice fields get more rain on average ({{rain_rice}} mm vs {{rain_jute}} mm for jute) and are a little more humid; temperature
and pH differ less. The two clouds overlap between about {{overlap_lo}} mm (the driest rice field) and {{overlap_hi}} mm (the wettest jute field), so no model should be perfect.
"""),
        M("## 2 · Splits and scaling, exactly as in Hands-on B"),
        M("""
80 fields for training, 120 for testing, stratified, with `random_state` = 0 to 4 for the five splits. Each feature is
scaled to an **angle** between 0 and π with a scaler fitted on the **training rows only** (fitting it on all rows would let
test information leak into training); test values outside the training range are clipped.
"""),
        C('''
def split_scale(seed):
    Xtr_raw, Xte_raw, ytr, yte = train_test_split(X, y, train_size=80, stratify=y, random_state=seed)
    scaler = MinMaxScaler(feature_range=(0, np.pi)).fit(Xtr_raw)       # training rows only
    return scaler.transform(Xtr_raw), np.clip(scaler.transform(Xte_raw), 0, np.pi), ytr, yte, scaler

Xtr, Xte, ytr, yte, scaler0 = split_scale(0)
print("train:", Xtr.shape, "test:", Xte.shape, "| first training field as angles:", Xtr[0].round(3))
'''),
        M("## 3 · A 4-qubit simulator that handles a whole batch of fields at once"),
        M("""
In Notebook 1 a gate on one qubit of n was a big Kronecker-product matrix. Here we use a faster equivalent: reshape the
$2^n$ amplitudes so that the axis of qubit q has length 2, and mix only along that axis. We also keep **one state per
field** in the rows of an array, so one call simulates the circuit for 80 fields (or for 80 fields × 34 shifted parameter
sets, section 5). A CNOT only moves amplitudes around, so it is a **permutation** of the 16 positions.
"""),
        C('''
N_QUBITS = 4

def apply_1q(psi, q, m00, m01, m10, m11):
    """Apply the 2x2 gate [[m00, m01], [m10, m11]] to qubit q (0 = left bit) of every row of psi (rows x 2**n).
    Each entry may be one number, or one number per row."""
    rows, dim = psi.shape
    n = int(np.log2(dim))
    p = psi.reshape(rows, 2 ** q, 2, 2 ** (n - 1 - q))
    a0, a1 = p[:, :, 0, :], p[:, :, 1, :]
    col = lambda v: np.reshape(v, (-1, 1, 1)) if np.ndim(v) else v
    return np.stack([col(m00) * a0 + col(m01) * a1, col(m10) * a0 + col(m11) * a1], axis=2).reshape(rows, dim)

def ry(psi, q, theta):
    c, s = np.cos(np.asarray(theta) / 2), np.sin(np.asarray(theta) / 2)
    return apply_1q(psi, q, c, -s, s, c)

def rz(psi, q, phi):
    e = np.exp(-0.5j * np.asarray(phi))
    return apply_1q(psi, q, e, 0, 0, np.conj(e))

def cnot_perm(control, target, n=N_QUBITS):
    """CNOT as a permutation of basis positions: flip the target bit where the control bit is 1."""
    idx = np.arange(2 ** n)
    return idx ^ (((idx >> (n - 1 - control)) & 1) << (n - 1 - target))

RING = [cnot_perm(q, (q + 1) % N_QUBITS) for q in range(N_QUBITS)]     # CNOT 0->1, 1->2, 2->3, 3->0
BITS = (np.arange(2 ** N_QUBITS)[:, None] >> (N_QUBITS - 1 - np.arange(N_QUBITS))) & 1
Z_AVG = (1 - 2 * BITS).mean(axis=1)              # average of Z over the 4 qubits, for each basis state

def encode(Xa):
    """Angle encoding: start in |0000> and apply RY(x_k) to qubit k."""
    psi = np.zeros((len(Xa), 2 ** N_QUBITS), dtype=complex)
    psi[:, 0] = 1
    for q in range(N_QUBITS):
        psi = ry(psi, q, Xa[:, q])
    return psi

# checks: (1) after encoding alone, <Z> of qubit k is cos(x_k);  (2) the batched gate equals Notebook 1's kron matrix
psi_e = encode(Xtr[:5])
z_each = (np.abs(psi_e) ** 2) @ (1 - 2 * BITS)
print("<Z_k> after encoding:", z_each[0].round(4), "  cos(x):", np.cos(Xtr[0]).round(4))
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
big = np.kron(np.kron(np.eye(2), H), np.eye(4))  # H on qubit 1 of 4, the Notebook 1 way
print("batched gate == kron matrix:", np.allclose(apply_1q(psi_e, 1, *H.ravel()), psi_e @ big.T))
'''),
        I("""
Two checks pass. After angle encoding, qubit k reads ⟨Z⟩ = cos(xₖ) (difference {{enc_diff}}), as the lecture says: a low feature
value points the qubit near |0⟩, a high one near |1⟩. And the reshape trick gives exactly the result of the Kronecker
matrix of Notebook 1, without ever building a 16 × 16 matrix.
"""),
        M("## 4 · The variational quantum classifier"),
        M("""
The model: encode the 4 features → **2 trainable layers**, each with RZ(φ) and RY(θ) on every qubit followed by the CNOT
ring → read the average ⟨Z⟩ of the 4 qubits (a number between −1 and +1) → add a bias b. Positive means rice, negative means
jute. Parameters: 2 layers × 4 qubits × 2 angles = 16, plus the bias = **17**. (Hands-on B used PennyLane's
`StronglyEntanglingLayers` with 3 angles per qubit: 25 parameters.) This is a **variational circuit** (परिवर्तनशील परिपथ).
"""),
        C('''
LAYERS = 2

def circuit_out(psi0, theta, entangle=True):
    """Average <Z> after the trainable layers. theta: (layers, 4, 2) shared by all rows, or (rows, layers, 4, 2)."""
    th = np.broadcast_to(theta, (psi0.shape[0],) + np.shape(theta)[-3:])
    psi = psi0
    for l in range(th.shape[1]):
        for q in range(N_QUBITS):
            psi = rz(psi, q, th[:, l, q, 0])
            psi = ry(psi, q, th[:, l, q, 1])
        if entangle:
            for perm in RING:
                psi = psi[:, perm]
    return (np.abs(psi) ** 2) @ Z_AVG

def predict(theta, b, Xa, entangle=True):
    return circuit_out(encode(Xa), theta, entangle) + b

rng0 = np.random.default_rng(0)
theta_demo = rng0.uniform(0, 2 * np.pi, (LAYERS, N_QUBITS, 2))
print("parameters:", theta_demo.size + 1)
print("untrained outputs for 5 fields:", predict(theta_demo, 0.0, Xtr[:5]).round(3), " labels:", ytr[:5])
'''),
        M("## 5 · Gradients by the parameter-shift rule"),
        M("""
To train we need the slope of the output with respect to every angle. For a rotation gate the exact derivative comes from
**two more runs of the same circuit**, with that angle shifted by $\\pm\\pi/2$:
$\\partial f/\\partial\\theta = [f(\\theta + \\pi/2) - f(\\theta - \\pi/2)]/2$. Check it on $f(\\theta) = \\cos\\theta$:
$[\\cos(\\theta + \\pi/2) - \\cos(\\theta - \\pi/2)]/2 = -\\sin\\theta$. Unlike a finite difference it is not an approximation,
and it needs only circuit runs, so it works on real hardware. We compare it with a finite difference on our circuit.
"""),
        C('''
def output_gradient(psi0, theta, entangle=True):
    """d<Z>/d(angle) for every row of psi0 and every angle, by the parameter-shift rule (all shifts in one batch)."""
    n_par, rows = theta.size, psi0.shape[0]
    shifts = (np.pi / 2) * np.eye(n_par).reshape((n_par,) + theta.shape)
    shifted = np.concatenate([theta + shifts, theta - shifts])            # 2 x 16 parameter sets
    out = circuit_out(np.tile(psi0, (2 * n_par, 1)), np.repeat(shifted, rows, axis=0), entangle).reshape(2 * n_par, rows)
    return ((out[:n_par] - out[n_par:]) / 2).T.reshape((rows,) + theta.shape)

one = encode(Xtr[:1])
g_shift = output_gradient(one, theta_demo)[0]
g_fd = np.zeros_like(theta_demo)
eps = 1e-6
for i in np.ndindex(theta_demo.shape):
    up, dn = theta_demo.copy(), theta_demo.copy()
    up[i] += eps; dn[i] -= eps
    g_fd[i] = (circuit_out(one, up)[0] - circuit_out(one, dn)[0]) / (2 * eps)
ps_fd_diff = np.abs(g_shift - g_fd).max()
print("parameter-shift gradient (layer 1, [RZ, RY] per qubit):\\n", g_shift[0].round(5))
print("largest |parameter shift - finite difference| =", f"{ps_fd_diff:.1e}")
print("circuit runs for one full gradient of one field:", 2 * theta_demo.size)
'''),
        I("""
The two gradients agree to {{ps_fd_diff}}: the finite difference carries its own rounding error of about 10⁻¹⁰, while the
parameter-shift values are exact. One full gradient of the 16 angles for one field costs **{{n_runs}} circuit runs**; on
hardware each run is itself many shots, which is why training on real quantum computers is slow.
"""),
        M("## 6 · Training on split 0 (mean squared error, Adam)"),
        M("""
The loss is the mean squared error between the output and the label (±1), as in Hands-on B. The chain rule turns the
output gradient into a loss gradient: $\\partial L/\\partial\\theta = \\mathrm{mean}[2(\\hat y - y)\\,\\partial \\hat y/\\partial\\theta]$.
We use the **Adam** optimiser written out in five lines, mini-batches of 10 fields, 30 epochs and learning rate 0.1, with
the initial angles drawn uniformly from [0, 2π) using the split's seed: Hands-on B's settings. This is the **hybrid loop**
(संकर क्वांटम-शास्त्रीय चक्र): the circuit evaluates, an ordinary computer updates the angles.
"""),
        C('''
def train_vqc(Xtr, ytr, seed=0, entangle=True, layers=LAYERS, epochs=30, batch=10, lr=0.1, Xte=None, yte=None):
    rng = np.random.default_rng(seed)
    theta = rng.uniform(0, 2 * np.pi, (layers, N_QUBITS, 2))
    b = 0.0
    psi_tr = encode(Xtr)                                   # the encoding does not change during training
    m, v, t = np.zeros(theta.size + 1), np.zeros(theta.size + 1), 0
    history = []
    for epoch in range(epochs):
        order = rng.permutation(len(Xtr))
        for start in range(0, len(Xtr), batch):
            ib = order[start:start + batch]
            resid = circuit_out(psi_tr[ib], theta, entangle) + b - ytr[ib]
            g_theta = (2 * resid[:, None, None, None] * output_gradient(psi_tr[ib], theta, entangle)).mean(axis=0)
            g = np.append(g_theta.ravel(), np.mean(2 * resid))
            t += 1                                          # Adam: running means of the gradient and its square
            m = 0.9 * m + 0.1 * g
            v = 0.999 * v + 0.001 * g ** 2
            step = lr * (m / (1 - 0.9 ** t)) / (np.sqrt(v / (1 - 0.999 ** t)) + 1e-8)
            theta, b = theta - step[:-1].reshape(theta.shape), b - step[-1]
        out_tr = circuit_out(psi_tr, theta, entangle) + b
        row = dict(epoch=epoch + 1, loss=np.mean((out_tr - ytr) ** 2), train_acc=np.mean(np.sign(out_tr) == ytr))
        if Xte is not None:
            row["test_acc"] = np.mean(np.sign(predict(theta, b, Xte, entangle)) == yte)
        history.append(row)
    return theta, b, pd.DataFrame(history)

t0 = time.time()
theta0, b0, hist0 = train_vqc(Xtr, ytr, seed=0, Xte=Xte, yte=yte)
train_seconds = time.time() - t0
print(f"trained in {train_seconds:.1f} s; final loss {hist0.loss.iloc[-1]:.3f}, "
      f"train accuracy {hist0.train_acc.iloc[-1]:.3f}, test accuracy {hist0.test_acc.iloc[-1]:.3f}")

fig, ax = plt.subplots(1, 2, figsize=(10, 3.4))
ax[0].plot(hist0.epoch, hist0.loss, color="#1F5C8B"); ax[0].set_xlabel("epoch"); ax[0].set_ylabel("training loss (MSE)")
ax[1].plot(hist0.epoch, hist0.train_acc, label="train", color="#1F5C8B")
ax[1].plot(hist0.epoch, hist0.test_acc, label="test", color="#C0632B"); ax[1].set_xlabel("epoch"); ax[1].set_ylabel("accuracy")
ax[1].legend()
plt.show()
'''),
        I("""
On split 0 the 17-parameter circuit reaches **{{vqc0_test}} test accuracy** ({{vqc0_train}} on the training fields) after 30
epochs; the loss falls from {{loss_first}} after the first epoch to {{loss_last}}. Training took {{train_seconds}} s here because the
simulation is exact and tiny; Hands-on B's PennyLane model on the same split reached {{hb_vqc0}}. One split is one draw of
80 training fields, so the next section repeats everything five times.
"""),
        TEACH("""
Ask the room what one epoch costs on real hardware: 8 mini-batches × 10 fields × 34 circuit runs = 2720 circuits, each with
hundreds of shots. Then run the next cell.
"""),
        M("## 7 · An honest comparison: five splits, three classical baselines"),
        M("""
The lecture's checklist for a QML paper: compare with **tuned classical baselines on the same features**, repeat over
**several splits**, and report **mean ± SD**. We use Hands-on B's baselines (logistic regression, an RBF-kernel SVM and a
300-tree random forest) and, as an **ablation**, the same VQC with the four CNOTs removed (no entanglement).
"""),
        C(f'''
handsonB = {_HBS}     # Hands-on B (PennyLane): mean and SD of test accuracy over the same 5 splits

rows, t0 = [], time.time()
for seed in range(5):
    Xtr_s, Xte_s, ytr_s, yte_s, _ = split_scale(seed)
    baselines = {{"Logistic regression": make_pipeline(StandardScaler(), LogisticRegression()),
                 "SVM (RBF kernel)": make_pipeline(StandardScaler(), SVC(kernel="rbf")),
                 "Random forest": RandomForestClassifier(n_estimators=300, random_state=seed)}}
    r = {{name: accuracy_score(yte_s, m.fit(Xtr_s, ytr_s).predict(Xte_s)) for name, m in baselines.items()}}
    th, bb, _ = train_vqc(Xtr_s, ytr_s, seed=seed)
    r["VQC (NumPy, 4 qubits)"] = np.mean(np.sign(predict(th, bb, Xte_s)) == yte_s)
    th, bb, _ = train_vqc(Xtr_s, ytr_s, seed=seed, entangle=False)
    r["VQC without CNOTs"] = np.mean(np.sign(predict(th, bb, Xte_s, entangle=False)) == yte_s)
    rows.append(r)
five_seconds = time.time() - t0
per_split = pd.DataFrame(rows).rename_axis("split")
summary = per_split.agg(["mean", "std"]).T.rename(columns={{"std": "sd"}})
same_model_in_B = {{"VQC (NumPy, 4 qubits)": "VQC (4 qubits, 2 layers)", "VQC without CNOTs": "VQC without entanglement"}}
summary["Hands-on B mean"] = [handsonB[same_model_in_B.get(k, k)][0] for k in summary.index]
summary["Hands-on B sd"] = [handsonB[same_model_in_B.get(k, k)][1] for k in summary.index]
print(f"5 splits x (3 baselines + 2 VQCs) in {{five_seconds:.1f}} s")
display(per_split.round(3))
display(summary.round(3))

fig, ax = plt.subplots(figsize=(7.5, 3.4))
names = list(summary.index)[::-1]
ax.barh(names, summary.loc[names, "mean"], xerr=summary.loc[names, "sd"], capsize=3,
        color=["#C0632B" if n.startswith("VQC") else "#1F5C8B" for n in names])
ax.set_xlim(0.6, 1.0); ax.set_xlabel("test accuracy, mean ± SD over 5 splits")
plt.show()
'''),
        I("""
Over the five splits: random forest **{{rf_mean}} ± {{rf_sd}}**, RBF-SVM {{svm_mean}} ± {{svm_sd}}, logistic regression {{lr_mean}} ±
{{lr_sd}}, and our NumPy VQC **{{vqc_mean}} ± {{vqc_sd}}**. The classical numbers are **identical** to Hands-on B's (same rows,
splits and models: RF {{hb_rf}}, SVM {{hb_svm}}, LR {{hb_lr}}), which confirms the set-up. Our VQC is below Hands-on B's
PennyLane VQC ({{hb_vqc}} ± {{hb_vqc_sd}}); it is a different circuit (17 vs {{hb_npar}} parameters) and its result varies more between splits
(per split: {{vqc_splits}}). On split {{worst_split}} it reached only {{vqc_worst}}: training got stuck in a poor region, a
known weakness of variational circuits. The best classical model beats our VQC by {{gap_rf}} points on average.
"""),
        M("## 8 · Ablation: does the entanglement help?"),
        C('''
diff = per_split["VQC (NumPy, 4 qubits)"] - per_split["VQC without CNOTs"]
print("with CNOTs minus without, per split:", diff.round(3).tolist())
print(f"mean difference {diff.mean():+.3f} (SD {diff.std():.3f}); with CNOTs better on {int((diff > 0).sum())} of 5 splits, "
      f"worse on {int((diff < 0).sum())}, equal on {int((diff == 0).sum())}")
'''),
        I("""
Removing the four CNOTs gives {{noent_mean}} ± {{noent_sd}}, against {{vqc_mean}} ± {{vqc_sd}} with them: a mean difference of
**{{ent_diff}}** (with CNOTs better on {{ent_better}} of 5 splits). Five splits cannot separate the two; the entangling gates
did not make the classifier better on this task. Hands-on B found the same ({{hb_noent}} without vs {{hb_vqc}} with), and so did
Bowles, Ahmed and Schuld (2024) on many datasets. Without CNOTs each qubit evolves alone, so the model is in effect four
separate one-qubit circuits, which a classical computer handles trivially.
"""),
        M("## 9 · What did the circuit learn? A decision map over two features"),
        M("""
A 4-feature model cannot be drawn, so we fix temperature and pH at the median of the split-0 training fields and vary
rainfall and humidity over a grid. Colour = the model's output (positive = rice). The trained split-0 VQC is next to the
random forest of the same split. The test fields are drawn on top; remember that their temperature and pH are their own, not
the medians.
"""),
        C('''
rain_grid = np.linspace(X[:, 3].min() - 10, X[:, 3].max() + 10, 41)
hum_grid = np.linspace(X[:, 1].min() - 2, X[:, 1].max() + 2, 41)
RR, HH_ = np.meshgrid(rain_grid, hum_grid)
Xtr_raw0, Xte_raw0, _, _ = train_test_split(X, y, train_size=80, stratify=y, random_state=0)
grid_raw = np.column_stack([np.full(RR.size, np.median(Xtr_raw0[:, 0])), HH_.ravel(),
                            np.full(RR.size, np.median(Xtr_raw0[:, 2])), RR.ravel()])
grid = np.clip(scaler0.transform(grid_raw), 0, np.pi)
vqc_map = predict(theta0, b0, grid).reshape(RR.shape)
rf0 = RandomForestClassifier(n_estimators=300, random_state=0).fit(Xtr, ytr)
rf_map = (2 * rf0.predict_proba(grid)[:, 1] - 1).reshape(RR.shape)     # rescaled to [-1, 1]

fig, axs = plt.subplots(1, 2, figsize=(11, 3.9), sharey=True)
for ax, Z, title in ((axs[0], vqc_map, "VQC output (split 0)"), (axs[1], rf_map, "random forest: 2 P(rice) - 1")):
    cf = ax.contourf(RR, HH_, Z, levels=np.linspace(-1, 1, 21), cmap="RdBu_r")
    ax.contour(RR, HH_, Z, levels=[0], colors="k", linewidths=1.2)
    ax.scatter(Xte_raw0[:, 3], Xte_raw0[:, 1], c=np.where(yte == 1, "#1F5C8B", "#C0632B"), s=12, edgecolor="w", linewidth=0.4)
    ax.set_title(title, fontsize=10); ax.set_xlabel("rainfall (mm)")
axs[0].set_ylabel("humidity (%)")
fig.colorbar(cf, ax=axs, shrink=0.85, label="output (+ rice, - jute)")
plt.show()
rain_cut = rain_grid[np.argmin(np.abs(vqc_map[20]))]
print(f"at median humidity the VQC switches from jute to rice near {rain_cut:.0f} mm of rainfall")
'''),
        I("""
The VQC draws a smooth boundary: with temperature and pH at their medians and humidity in the middle of its range, it
switches from jute to rice near **{{rain_cut}} mm** of rainfall, where the two clouds overlap. The random forest draws
axis-parallel steps. Both models mainly read rainfall; the quantum circuit is a smooth function of the angles (sines and
cosines), not a magic boundary. The interactive version is explorer C3 on the course page.
"""),
        M("## 10 · Why not simply use more qubits? A barren plateau, measured"),
        M("""
Bigger random circuits are much harder to train: the slope of the loss almost vanishes everywhere (a **barren plateau**,
बंजर पठार; McClean et al. 2018). We repeat the speaker's measurement with our own simulator: start every qubit at RY(π/4),
apply 10 layers of a randomly chosen RX, RY or RZ on each qubit followed by a ladder of CZ gates, read the global cost
⟨Z⊗Z⊗…⊗Z⟩, and compute the gradient with respect to the first angle by parameter shift, for 100 random circuits and
starting angles per size.
"""),
        C(f'''
speaker_variance = {_BP}      # lecture_results.json (PennyLane, 100 random circuits per size)

def barren_variance(n, layers=10, samples=100, seed=0):
    rng = np.random.default_rng(seed + n)
    dim = 2 ** n
    bits = (np.arange(dim)[:, None] >> (n - 1 - np.arange(n))) & 1
    cz_ladder = (-1.0) ** (bits[:, :-1] * bits[:, 1:]).sum(axis=1)     # CZ on (0,1), (1,2), ...: a sign per basis state
    parity = (-1.0) ** bits.sum(axis=1)                                 # global cost Z x Z x ... x Z
    gates = rng.integers(0, 3, size=(samples, layers, n))               # 0 = RX, 1 = RY, 2 = RZ
    angles = rng.uniform(0, 2 * np.pi, size=(samples, layers, n))
    angles = np.concatenate([angles, angles])                           # rows: + shift, then - shift
    angles[:samples, 0, 0] += np.pi / 2
    angles[samples:, 0, 0] -= np.pi / 2
    g = np.concatenate([gates, gates])
    psi = np.zeros((2 * samples, dim), dtype=complex); psi[:, 0] = 1
    for q in range(n):
        psi = ry(psi, q, np.pi / 4)
    for l in range(layers):
        for q in range(n):
            c, s = np.cos(angles[:, l, q] / 2), np.sin(angles[:, l, q] / 2)
            k = g[:, l, q]
            m00 = np.where(k == 2, np.exp(-0.5j * angles[:, l, q]), c)
            m11 = np.where(k == 2, np.exp(0.5j * angles[:, l, q]), c)
            m01 = np.where(k == 0, -1j * s, np.where(k == 1, -s, 0))
            m10 = np.where(k == 0, -1j * s, np.where(k == 1, s, 0))
            psi = apply_1q(psi, q, m00, m01, m10, m11)
        psi = psi * cz_ladder
    cost = (np.abs(psi) ** 2) @ parity
    grads = (cost[:samples] - cost[samples:]) / 2
    return float(np.var(grads))

t0 = time.time()
bp = pd.DataFrame({{"qubits": [2, 4, 6, 8, 10]}})
bp["variance (ours, NumPy)"] = [barren_variance(n) for n in bp.qubits]
bp["variance (speaker, PennyLane)"] = [speaker_variance[n] for n in bp.qubits]
slope_ours = np.polyfit(bp.qubits, np.log(bp["variance (ours, NumPy)"]), 1)[0]
slope_spk = np.polyfit(bp.qubits, np.log(bp["variance (speaker, PennyLane)"]), 1)[0]
print(f"computed in {{time.time() - t0:.1f}} s; variance shrinks {{np.exp(-slope_ours):.2f}}x per extra qubit "
      f"(speaker's run: {{np.exp(-slope_spk):.2f}}x)")
display(bp.set_index("qubits"))
fig, ax = plt.subplots(figsize=(6, 3.4))
ax.semilogy(bp.qubits, bp["variance (ours, NumPy)"], "o-", color="#1F5C8B", label="our NumPy simulator")
ax.semilogy(bp.qubits, bp["variance (speaker, PennyLane)"], "s--", mfc="none", color="#C0632B", label="speaker (PennyLane)")
ax.set_xlabel("qubits"); ax.set_ylabel("variance of the gradient"); ax.legend()
plt.show()
'''),
        I("""
Our simulator reproduces the speaker's pattern: the gradient variance falls from {{bp2}} at 2 qubits to {{bp10}} at 10,
shrinking about **{{bp_factor}}× per extra qubit** (the speaker's PennyLane run: {{bp_factor_spk}}×). The two runs use
different random circuits, so the values differ in detail, not in trend. Extended to 50 qubits, the gradient would be far
below the noise of any affordable number of shots. Small circuits such as our 4-qubit VQC do not suffer from this; large,
unstructured ones do, and the structure that avoids it often also makes the circuit easy to simulate classically
(Cerezo et al. 2025).
"""),
        X("Exercise 1 · Shots instead of exact outputs",
          "Real hardware gives ⟨Z⟩ only from shots. Estimate the test outputs of the trained split-0 VQC from a finite "
          "number of shots (draw bit strings with `rng.multinomial`) and see how the accuracy changes. Try 10, 100 and 1000.",
          '''
def predict_shots(theta, b, Xa, shots, rng):
    probs = np.abs(_simulate(theta, Xa)) ** 2
    counts = np.array([rng.multinomial(shots, p / p.sum()) for p in probs])
    return counts @ Z_AVG / shots + b

def _simulate(theta, Xa):                 # final state vectors of the trained circuit
    psi = encode(Xa)
    for l in range(theta.shape[0]):
        for q in range(N_QUBITS):
            psi = ry(rz(psi, q, theta[l, q, 0]), q, theta[l, q, 1])
        for perm in RING:
            psi = psi[:, perm]
    return psi

rng_s = np.random.default_rng(1)
SHOTS = ____                              # try 10, 100, 1000
accs = [np.mean(np.sign(predict_shots(theta0, b0, Xte, SHOTS, rng_s)) == yte) for _ in range(5)]
print(SHOTS, "shots: test accuracy", np.round(accs, 3), "| exact:", hist0.test_acc.iloc[-1].round(3))
''', f'''
def predict_shots(theta, b, Xa, shots, rng):
    probs = np.abs(_simulate(theta, Xa)) ** 2
    counts = np.array([rng.multinomial(shots, p / p.sum()) for p in probs])
    return counts @ Z_AVG / shots + b

def _simulate(theta, Xa):                 # final state vectors of the trained circuit
    psi = encode(Xa)
    for l in range(theta.shape[0]):
        for q in range(N_QUBITS):
            psi = ry(rz(psi, q, theta[l, q, 0]), q, theta[l, q, 1])
        for perm in RING:
            psi = psi[:, perm]
    return psi

rng_s = np.random.default_rng(1)
for SHOTS in (10, 100, 1000):
    accs = [np.mean(np.sign(predict_shots(theta0, b0, Xte, SHOTS, rng_s)) == yte) for _ in range(5)]
    print(SHOTS, "shots: test accuracy", np.round(accs, 3), "| exact:", hist0.test_acc.iloc[-1].round(3))
# Few shots blur the outputs near zero, so fields close to the boundary flip at random. Hands-on B saw the same with its
# PennyLane model: {_HBSHOT}
'''),
        X("Exercise 2 · Restarts on the hardest split",
          "Variational circuits can get stuck. Train the VQC on the worst split three times from different starting angles "
          "(seeds 10, 11, 12) and keep the run with the **lowest training loss**. Never choose by test accuracy: that "
          "would leak the test set into the model choice.",
          '''
Xtr_w, Xte_w, ytr_w, yte_w, _ = split_scale(int(per_split["VQC (NumPy, 4 qubits)"].idxmin()))
runs = []
for s in (10, 11, 12):
    th, bb, h = train_vqc(Xtr_w, ytr_w, seed=s)
    runs.append((h.loss.iloc[-1], th, bb))
best_loss, th_best, b_best = ____(runs, key=lambda r: r[0])     # pick the run with the smallest loss
print("training losses:", [round(r[0], 3) for r in runs])
print("test accuracy of the chosen run:", np.mean(np.sign(predict(th_best, b_best, Xte_w)) == yte_w).round(3))
''', '''
Xtr_w, Xte_w, ytr_w, yte_w, _ = split_scale(int(per_split["VQC (NumPy, 4 qubits)"].idxmin()))
runs = []
for s in (10, 11, 12):
    th, bb, h = train_vqc(Xtr_w, ytr_w, seed=s)
    runs.append((h.loss.iloc[-1], th, bb))
best_loss, th_best, b_best = min(runs, key=lambda r: r[0])     # pick the run with the smallest loss
print("training losses:", [round(r[0], 3) for r in runs])
print("test accuracy of the chosen run:", np.mean(np.sign(predict(th_best, b_best, Xte_w)) == yte_w).round(3))
'''),
        X("Exercise 3 · Is the gap significant? McNemar's test",
          "Compare the VQC and the random forest on the 120 test fields of split 0. Count b = fields the VQC got right and "
          "the forest wrong, and c = the reverse. McNemar's statistic is (b − c)² / (b + c); above 3.84 the difference is "
          "significant at the 5 % level.",
          '''
right_vqc = np.sign(predict(theta0, b0, Xte)) == yte
right_rf = rf0.predict(Xte) == yte
b_ = int(np.sum(right_vqc & ~right_rf))
c_ = int(np.sum(____))                    # forest right, VQC wrong
stat = (b_ - c_) ** 2 / max(b_ + c_, 1)
print(f"b = {b_}, c = {c_}, McNemar statistic = {stat:.2f} ->", "significant" if stat > 3.84 else "not significant")
''', '''
right_vqc = np.sign(predict(theta0, b0, Xte)) == yte
right_rf = rf0.predict(Xte) == yte
b_ = int(np.sum(right_vqc & ~right_rf))
c_ = int(np.sum(right_rf & ~right_vqc))   # forest right, VQC wrong
stat = (b_ - c_) ** 2 / max(b_ + c_, 1)
print(f"b = {b_}, c = {c_}, McNemar statistic = {stat:.2f} ->", "significant" if stat > 3.84 else "not significant")
# One split of 120 fields rarely separates two good models: that is why we repeat over splits.
'''),
        X("Exercise 4 · A classical model with the same number of parameters",
          "The checklist also asks for a classical model of the same size. A small neural network with 3 hidden units has "
          "4·3 + 3 + 3·1 + 1 = 19 parameters, close to our 17. Train it on the five splits and compare.",
          '''
from sklearn.neural_network import MLPClassifier
acc_mlp = []
for seed in range(5):
    Xtr_s, Xte_s, ytr_s, yte_s, _ = split_scale(seed)
    mlp = MLPClassifier(hidden_layer_sizes=(____,), solver="lbfgs", max_iter=2000, random_state=seed)
    acc_mlp.append(accuracy_score(yte_s, mlp.fit(Xtr_s, ytr_s).predict(Xte_s)))
print("tiny MLP:", np.round(acc_mlp, 3), f"mean {np.mean(acc_mlp):.3f} ± {np.std(acc_mlp, ddof=1):.3f}")
''', '''
from sklearn.neural_network import MLPClassifier
acc_mlp = []
for seed in range(5):
    Xtr_s, Xte_s, ytr_s, yte_s, _ = split_scale(seed)
    mlp = MLPClassifier(hidden_layer_sizes=(3,), solver="lbfgs", max_iter=2000, random_state=seed)
    acc_mlp.append(accuracy_score(yte_s, mlp.fit(Xtr_s, ytr_s).predict(Xte_s)))
print("tiny MLP:", np.round(acc_mlp, 3), f"mean {np.mean(acc_mlp):.3f} ± {np.std(acc_mlp, ddof=1):.3f}")
'''),
        M("## 11 · Decision"),
        I("""
**Would we use the quantum classifier for rice or jute?** No. On the same rows, splits and features, the random forest
({{rf_mean}} ± {{rf_sd}}) and the RBF-SVM ({{svm_mean}} ± {{svm_sd}}) are the better tools; our 17-parameter VQC reached
{{vqc_mean}} ± {{vqc_sd}}, and removing its entanglement changed little ({{noent_mean}} ± {{noent_sd}}). This agrees with Hands-on B
(RF {{hb_rf}}, VQC {{hb_vqc}}) and with the wider benchmark literature: on small classical tabular data, today's quantum classifiers
match or trail good classical models.

**What the exercise was for.** You now know every piece of a VQC: angle encoding, rotations, CNOTs, ⟨Z⟩ read-out, the
parameter-shift rule and the hybrid loop, and you can test a quantum model the way a reviewer would.

**Limitations.** Exact simulation without noise or shot error (real hardware would do worse, Exercise 1); one small
teaching dataset with 120 test fields per split; one circuit design with no tuning of layers or learning rate; five splits
give only a rough SD. A fair claim of quantum advantage would need a problem where classical models struggle, with noise,
shots and tuned baselines all reported.
"""),
        TEACH("""
End with the decision question: "would you put this model on a farmer's phone?" Then point to Part C on the course page
(the decision map and the barren-plateau plot) and to the quiz.
"""),
    ],
)

KEYS["2"] = {
    "hb_rf": f"{_HBS['Random forest'][0]}", "hb_svm": f"{_HBS['SVM (RBF kernel)'][0]}",
    "hb_lr": f"{_HBS['Logistic regression'][0]}", "hb_vqc": f"{_HBS['VQC (4 qubits, 2 layers)'][0]}",
    "hb_vqc_sd": f"{_HBS['VQC (4 qubits, 2 layers)'][1]}", "hb_noent": f"{_HBS['VQC without entanglement'][0]}",
    "hb_qk": f"{_HBS['Quantum-kernel SVM'][0]}", "hb_npar": f"{HB['vqc_n_params']}",
    "hb_vqc0": f"{round(HB['repeated_splits'][0]['VQC (4 qubits, 2 layers)'], 3)}",
    "rain_rice": "round(d[d.label == 'rice'].rainfall.mean(), 1)", "overlap_lo": "int(d[d.label == 'rice'].rainfall.min())", "overlap_hi": "int(round(d[d.label == 'jute'].rainfall.max()))", "rain_jute": "round(d[d.label == 'jute'].rainfall.mean(), 1)",
    "enc_diff": "f'{float(np.abs(z_each - np.cos(Xtr[:5])).max()):.0e}'",
    "n_params": "theta_demo.size + 1", "ps_fd_diff": "f'{ps_fd_diff:.0e}'", "n_runs": "2 * theta_demo.size",
    "vqc0_test": "round(float(hist0.test_acc.iloc[-1]), 3)", "vqc0_train": "round(float(hist0.train_acc.iloc[-1]), 3)",
    "loss_first": "round(float(hist0.loss.iloc[0]), 3)", "loss_last": "round(float(hist0.loss.iloc[-1]), 3)",
    "train_seconds": "round(train_seconds, 2)", "five_seconds": "round(five_seconds, 1)",
    "rf_mean": "round(summary.loc['Random forest', 'mean'], 3)", "rf_sd": "round(summary.loc['Random forest', 'sd'], 3)",
    "svm_mean": "round(summary.loc['SVM (RBF kernel)', 'mean'], 3)", "svm_sd": "round(summary.loc['SVM (RBF kernel)', 'sd'], 3)",
    "lr_mean": "round(summary.loc['Logistic regression', 'mean'], 3)", "lr_sd": "round(summary.loc['Logistic regression', 'sd'], 3)",
    "vqc_mean": "round(summary.loc['VQC (NumPy, 4 qubits)', 'mean'], 3)", "vqc_sd": "round(summary.loc['VQC (NumPy, 4 qubits)', 'sd'], 3)",
    "noent_mean": "round(summary.loc['VQC without CNOTs', 'mean'], 3)", "noent_sd": "round(summary.loc['VQC without CNOTs', 'sd'], 3)",
    "vqc_splits": "', '.join(f'{v:.3f}' for v in per_split['VQC (NumPy, 4 qubits)'])",
    "worst_split": "int(per_split['VQC (NumPy, 4 qubits)'].idxmin())",
    "vqc_worst": "round(float(per_split['VQC (NumPy, 4 qubits)'].min()), 3)",
    "gap_rf": "round(100 * (summary.loc['Random forest', 'mean'] - summary.loc['VQC (NumPy, 4 qubits)', 'mean']), 1)",
    "ent_diff": "f'{diff.mean():+.3f}'", "ent_better": "int((diff > 0).sum())",
    "rain_cut": "int(round(rain_cut))",
    "bp2": "f\"{bp['variance (ours, NumPy)'].iloc[0]:.3g}\"", "bp10": "f\"{bp['variance (ours, NumPy)'].iloc[-1]:.2g}\"",
    "bp_factor": "round(float(np.exp(-slope_ours)), 2)", "bp_factor_spk": "round(float(np.exp(-slope_spk)), 2)",
    # exported for the page (glance tiles, Part C)
    "summary_json": "summary[['mean', 'sd']].round(4).reset_index().to_json(orient='records')",
    "per_split_json": "per_split.round(4).to_json(orient='split')",
    "hist0_json": "hist0.round(4).to_json(orient='records')",
    "bp_json": "bp.to_json(orient='records')",
    "map_json": ("json.dumps({'rain': np.round(rain_grid, 2).tolist(), 'hum': np.round(hum_grid, 2).tolist(), "
                 "'vqc': np.round(vqc_map, 4).tolist(), 'rf': np.round(rf_map, 4).tolist(), "
                 "'test': [[round(float(a), 1), round(float(b), 1), int(c)] for a, b, c in zip(Xte_raw0[:, 3], Xte_raw0[:, 1], yte)], "
                 "'temp_med': round(float(np.median(Xtr_raw0[:, 0])), 2), 'ph_med': round(float(np.median(Xtr_raw0[:, 2])), 2)})"),
}
CHECKS["2"] = [
    "len(d) == 200 and (y == 1).sum() == 100",
    "d[d.label == 'rice'].rainfall.mean() > d[d.label == 'jute'].rainfall.mean() + 40",
    "np.abs(z_each - np.cos(Xtr[:5])).max() < 1e-12",
    "np.allclose(apply_1q(psi_e, 1, *H.ravel()), psi_e @ big.T)",
    "theta_demo.size + 1 == 17",
    "ps_fd_diff < 1e-7",
    "hist0.loss.iloc[-1] < hist0.loss.iloc[0]",
    "abs(summary.loc['Random forest', 'mean'] - 0.938) < 0.0005 and abs(summary.loc['SVM (RBF kernel)', 'mean'] - 0.928) < 0.0005",
    "abs(summary.loc['Logistic regression', 'mean'] - 0.903) < 0.0005",
    "summary.loc['Random forest', 'mean'] > summary.loc['VQC (NumPy, 4 qubits)', 'mean']",
    "summary.loc['SVM (RBF kernel)', 'mean'] > summary.loc['VQC (NumPy, 4 qubits)', 'mean']",
    "0.7 < summary.loc['VQC (NumPy, 4 qubits)', 'mean'] < 0.95",
    "abs(diff.mean()) < 2 * diff.std() / np.sqrt(5) + 0.01",
    "per_split['VQC (NumPy, 4 qubits)'].min() < 0.8",
    "100 < rain_cut < 260",
    "bp['variance (ours, NumPy)'].is_monotonic_decreasing and 1.6 < np.exp(-slope_ours) < 2.8",
    "0.03 < bp['variance (ours, NumPy)'].iloc[0] < 0.3",
]
