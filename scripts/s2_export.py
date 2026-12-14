"""Session 2 (handson.html): export the numbers behind the Part C explorers to docs/assets/s2_data.js.

    "$Q/.venv/bin/python" scripts/s2_export.py      (needs qiskit; numbers checked against the speaker's results JSONs)

Sources (read-only):
  $Q/HA_QAOA_Crop_Allocation/results/handsonA_results.json  + scripts/qaoa_core.py (the speaker's own functions)
  $Q/HB_VQC_Crop_Classifier/results/handsonB_results.json
  $Q/HC_VQE_Fertiliser_Chemistry/results/handsonC_results.json
Computed here (Hands-on A only): the exact probability of every one of the 64 plans for p = 1..4 with the speaker's
optimised angles, and the p = 1 landscape on the speaker's 61 x 41 grid. Parameters are bound by position exactly as in the
speaker's code; Qiskit orders circuit parameters alphabetically (beta before gamma), and the axes here are labelled by what
was actually bound. Checks are written to results/s2_export_checks.json.
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT.parent
HA, HB, HC = Q / "HA_QAOA_Crop_Allocation", Q / "HB_VQC_Crop_Classifier", Q / "HC_VQE_Fertiliser_Chemistry"
sys.path.insert(0, str(HA / "scripts"))


def r(x, n=4):
    return None if x is None else round(float(x), n)


def qaoa_part(A):
    import qaoa_core as qc
    from qiskit.quantum_info import Statevector
    Q_, const = qc.build_qubo()
    H, offset, h, J = qc.qubo_to_ising(Q_, const, scale=100.0)
    plans = []
    for row in sorted(qc.brute_force(Q_, const), key=lambda d: d["x"]):
        plans.append(dict(x=row["x"], plan=row["plan"], energy=row["energy"], feasible=bool(row["feasible"]), profit=row["profit"]))
    xs = [p["x"] for p in plans]
    checks = {}
    # brute force agrees with the speaker's JSON
    top = {d["x"]: d["energy"] for d in A["brute_force_top10"]}
    checks["bruteforce_top10_match"] = all(abs(next(p["energy"] for p in plans if p["x"] == x) - e) < 1e-9 for x, e in top.items())
    checks["n_feasible"] = sum(p["feasible"] for p in plans) == A["n_feasible"]
    depth = []
    for d in A["qaoa_by_depth"]:
        circ = qc.qaoa_circuit(h, J, d["p"])
        names = [p.name for p in circ.parameters]
        probs = Statevector(circ.assign_parameters(d["params"])).probabilities_dict()   # positional, as in the speaker's code
        pr = {x: probs.get(x[::-1], 0.0) for x in xs}            # x = qubit 0 first; Qiskit key = qubit 0 last
        p_opt = pr[A["optimum"]["x"]]
        p_feas = sum(pr[p["x"]] for p in plans if p["feasible"])
        checks[f"p{d['p']}_P_opt"] = abs(p_opt - d["P_opt"]) < 1e-6
        checks[f"p{d['p']}_P_feasible"] = abs(p_feas - d["P_feasible"]) < 1e-6
        betas = [d["params"][i] for i, n in enumerate(names) if n.startswith("beta")]
        gammas = [d["params"][i] for i, n in enumerate(names) if n.startswith("gamma")]
        depth.append(dict(p=d["p"], depth=d["depth"], energy=r(d["energy"]), P_opt=r(d["P_opt"]), P_feasible=r(d["P_feasible"]),
                          opt_count=d["opt_count"], shots=d["shots"], nfev=d["nfev"], best=d["best_sampled_plan"],
                          beta=[r(b) for b in betas], gamma=[r(g) for g in gammas], probs=[r(pr[x], 5) for x in xs]))
    # p = 1 landscape on the speaker's grid: first value (0..pi, 61 points) binds beta[0], second (0..pi/2, 41 points) binds gamma[0]
    c1 = qc.qaoa_circuit(h, J, 1)
    first = np.linspace(0, np.pi, 61)
    second = np.linspace(0, np.pi / 2, 41)
    Z = np.array([[Statevector(c1.assign_parameters([a, b])).expectation_value(H).real for a in first] for b in second])
    k = np.unravel_index(np.argmin(Z), Z.shape)
    lm = A["landscape_p1_min"]
    checks["landscape_min_match"] = abs(Z[k] - lm["value"]) < 1e-9 and abs(first[k[1]] - lm["gamma"]) < 1e-9 and abs(second[k[0]] - lm["beta"]) < 1e-9
    # which name did the positional first value bind to?
    checks["first_value_binds_beta"] = [p.name for p in c1.parameters][0] == "beta[0]"
    land = dict(beta=[r(v) for v in first], gamma=[r(v) for v in second], z=[[r(v, 4) for v in row] for row in Z],
                min=dict(beta=r(first[k[1]]), gamma=r(second[k[0]]), value=r(Z[k])))
    p3 = [dict(qiskit=b, count=c, plan=pl, feasible=f) for b, c, pl, f in A["p3_top8_counts"]]
    return dict(plans=plans, depth=depth, landscape=land, p3_top8=p3, random_P_opt=A["random_guess_P_opt"],
                random_P_feasible=A["n_feasible"] / 64, optimum=A["optimum"], circuit_p1=A["circuit_p1"],
                ising_offset=A["ising_offset"], crops=qc.CROPS, plots=qc.PLOTS, profit=qc.PROFIT.tolist(), water=qc.WATER.tolist(),
                budget=qc.W_BUDGET, qubo_const=const, n_terms=len(A["ising_terms"]), small_penalty=A["small_penalty_top3"]), checks


def vqc_part(B):
    models = list(B["summary"].keys())
    splits = [{m: r(s[m]) for m in models} | {"seed": s["seed"]} for s in B["repeated_splits"]]
    shots = [dict(shots=k, mean=r(v["mean"]), sd=r(v["sd"]), runs=[r(x) for x in v.get("runs", [])]) for k, v in B["shots_effect_seed0"].items()]
    return dict(models=models, summary={m: dict(mean=r(v["mean"]), sd=r(v["sd"])) for m, v in B["summary"].items()},
                splits=splits, history=[dict(epoch=h["epoch"], loss=r(h["loss"]), train=r(h["train_acc"]), test=r(h["test_acc"])) for h in B["seed0_history"]],
                shots=shots, kernel=B["kernel_block_means"], n_params=B["vqc_n_params"], feature_means=B["feature_means"],
                n_rows=B["n_rows"], train_seconds=B["seed0_train_seconds"]), {}


def vqe_part(C):
    curve = [dict(R=d["R"], hf=r(d["hf"], 6), vqe=r(d["vqe"], 6), exact=r(d["exact"], 6), corr_mHa=r(1000 * (d["exact"] - d["hf"]), 2),
                  err_mHa=r(1000 * (d["vqe"] - d["exact"]), 6)) for d in C["h2_curve"]]
    eq, n2 = C["h2_eq"], C["n2"]
    checks = {"max_vqe_error": abs(max(abs(d["vqe"] - d["exact"]) for d in C["h2_curve"]) - C["h2_summary"]["max_vqe_error"]) < 1e-12,
              "corr_at_2p5": abs((C["h2_curve"][-1]["exact"] - C["h2_curve"][-1]["hf"]) - C["h2_summary"]["corr_at_2p5"]) < 1e-12}
    return dict(curve=curve,
                h2=dict(R=eq["R"], qubits=eq["qubits"], terms=eq["pauli_terms"], hf=r(eq["hf"], 6), vqe=r(eq["vqe"], 6), exact=r(eq["exact"], 6),
                        theta=r(eq["theta"]), steps=eq["steps"], err=eq["vqe_error"], corr_mHa=r(1000 * eq["corr"], 2),
                        history=[r(v, 6) for v in eq["vqe_history"]]),
                n2=dict(R=n2["R"], qubits=n2["qubits"], terms=n2["terms"], hf=r(n2["hf"], 5), exact=r(n2["exact"], 5), vqe=r(n2["vqe"], 5),
                        params=n2["vqe_params"], steps=n2["vqe_steps"], singles=n2["singles"], doubles=n2["doubles"],
                        corr_mHa=r(1000 * n2["corr"], 1), recovered=r(n2["corr_recovered"]), err_mHa=r(n2["vqe_error_mHa"], 2),
                        history=[r(v, 5) for v in n2["vqe_history"]]),
                scaling=C["scaling"], max_err=C["h2_summary"]["max_vqe_error"]), checks


def main():
    A = json.loads((HA / "results" / "handsonA_results.json").read_text())
    B = json.loads((HB / "results" / "handsonB_results.json").read_text())
    C = json.loads((HC / "results" / "handsonC_results.json").read_text())
    qa, ca = qaoa_part(A)
    vb, cb = vqc_part(B)
    vc, cc = vqe_part(C)
    data = {"qaoa": qa, "vqc": vb, "vqe": vc}
    checks = {k: bool(v) for k, v in {**{"A_" + k: v for k, v in ca.items()}, **{"B_" + k: v for k, v in cb.items()}, **{"C_" + k: v for k, v in cc.items()}}.items()}
    out = ROOT / "docs" / "assets" / "s2_data.js"
    out.write_text("/* Session 2 explorers: numbers from the speaker's results JSONs (Hands-on A, B, C) and scripts/s2_export.py. */\n"
                   "window.S2_DATA = " + json.dumps(data, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf-8")
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "s2_export_checks.json").write_text(json.dumps(checks, indent=1))
    bad = [k for k, v in checks.items() if not v]
    print(f"docs/assets/s2_data.js: {out.stat().st_size / 1e3:.0f} kB; checks: {len(checks) - len(bad)}/{len(checks)} OK", bad)
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
