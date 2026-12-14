"""Session 1 page data: docs/assets/s1_data.js (window.S1_DATA) for the flowcharts, Part A charts and Part C explorers.

Every number comes from the executed notebooks (results/s1_nb1_keys.json, results/s1_nb2_keys.json), from the speaker's
own results files (cached in results/s1_speaker_numbers.json by scripts/s1_content.py), or is computed here with NumPy
(the reference circuit used by the page self-test of the circuit builder).
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    f = ROOT / "results" / name
    return json.loads(f.read_text()) if f.exists() else {}


def reference_circuit():
    """A fixed two-qubit circuit (qubit 0 = left bit) computed with Kronecker products: the JS builder must agree."""
    H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    I2 = np.eye(2)
    RY = lambda t: np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]])
    RZ = lambda p: np.diag([np.exp(-0.5j * p), np.exp(0.5j * p)])
    CX01 = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
    CX10 = np.array([[1, 0, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0], [0, 1, 0, 0]])
    ops = [("H", 0, 0), ("RY", 1, 0.7), ("CX", 0, 0), ("RZ", 0, 1.1), ("H", 1, 0), ("CX", 1, 0)]
    psi = np.array([1, 0, 0, 0], dtype=complex)
    for g, q, a in ops:
        if g == "CX":
            U = CX01 if q == 0 else CX10
        else:
            m = {"H": H, "RY": RY(a), "RZ": RZ(a)}[g]
            U = np.kron(m, I2) if q == 0 else np.kron(I2, m)
        psi = U @ psi
    return {"ops": [[g, q, a] for g, q, a in ops], "re": psi.real.round(12).tolist(), "im": psi.imag.round(12).tolist()}


def build():
    k1, k2 = _load("s1_nb1_keys.json"), _load("s1_nb2_keys.json")
    spk = _load("s1_speaker_numbers.json")
    lec, hb = spk.get("lecture", {}), spk.get("hb", {})
    big = {"shot_json", "bell_counts_json", "summary_json", "per_split_json", "hist0_json", "bp_json", "map_json"}
    k = {key: v for key, v in {**k1, **k2}.items() if key not in big}
    js = lambda d, key, default: json.loads(d[key]) if key in d else default
    data = {
        "k": k,
        "shots": js(k1, "shot_json", []),
        "bell_counts": js(k1, "bell_counts_json", {}),
        "summary": js(k2, "summary_json", []),
        "per_split": js(k2, "per_split_json", {}),
        "hist0": js(k2, "hist0_json", []),
        "bp": js(k2, "bp_json", []),
        "map": js(k2, "map_json", {}),
        "lecture": {key: lec.get(key) for key in ("three_circuits_1000_shots", "shots_sd_observed", "shots_sd_theory",
                                                  "barren_plateau_var", "barren_fit_slope_per_qubit", "statevector_bytes",
                                                  "anim_shots_final_estimate")},
        "hb": {name: v for name, v in hb.get("summary", {}).items()},
        "hb_km": hb.get("kernel_block_means", {}),
        "hb_shots": {s: v["mean"] for s, v in hb.get("shots_effect_seed0", {}).items()},
        "ref_circuit": reference_circuit(),
        "fid": {"0.96": round(0.96 ** 50, 4), "0.99": round(0.99 ** 50, 4), "0.999": round(0.999 ** 50, 4)},
    }
    out = ROOT / "docs" / "assets" / "s1_data.js"
    out.write_text("/* Session 1 data: written by scripts/s1_make_data.py from the executed notebooks and the speaker's results. */\n"
                   "window.S1_DATA = " + json.dumps(data, separators=(",", ":")) + ";\n", encoding="utf-8")
    return data


if __name__ == "__main__":
    d = build()
    print("docs/assets/s1_data.js:", len(json.dumps(d)) // 1024, "KB;", len(d["k"]), "keys")
