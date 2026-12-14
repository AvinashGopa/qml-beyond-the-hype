"""Session 2 (handson.html): Colab copies of the speaker's three finished hands-on notebooks.

    python scripts/s2_notebooks.py

For each hands-on (A QAOA, B VQC, C VQE):
  notebooks/<NAME>_STUDENT.ipynb     = the participant notebook ($Q/<folder>/notebooks/<NAME>.ipynb, fill-in blanks)
  notebooks/<NAME>_INSTRUCTOR.ipynb  = the executed solution notebook ($Q/<folder>/instructor/<NAME>_SOLUTION.ipynb)
with an Avyagraha header cell on top and a footer cell at the bottom (as in common/nbbuild.py); everything else is the speaker's
content unchanged. Local machine paths (home, private, var and tmp folders) are scrubbed from sources and outputs.
The solution notebooks are already fully executed (0 errors), so nothing is re-run here; the script verifies that.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT.parent
sys.path.insert(0, str(ROOT / "common"))
import shared as S  # noqa: E402

HANDS_ON = [
    dict(key="A", anchor="ha", folder="HA_QAOA_Crop_Allocation", name="HA_QAOA_Crop_Allocation",
         title="Solve a crop-allocation problem with QAOA (Qiskit, 6 qubits)",
         needs="Qiskit and pylatexenc (installed by the first code cell if missing, about 30 s)",
         data="no data file: the illustrative profit and water table is typed into the notebook."),
    dict(key="B", anchor="hb", folder="HB_VQC_Crop_Classifier", name="HB_VQC_Crop_Classifier",
         title="Train a variational quantum classifier on crop data: rice or jute (PennyLane, 4 qubits)",
         needs="PennyLane (installed by the first code cell if missing, about 40 s)",
         data="Crop Recommendation dataset (Ingle 2020, Kaggle), read automatically from its public GitHub mirror; no upload needed."),
    dict(key="C", anchor="hc", folder="HC_VQE_Fertiliser_Chemistry", name="HC_VQE_Fertiliser_Chemistry",
         title="Quantum chemistry of nitrogen fertiliser: a first look at VQE (PennyLane, H₂ to N₂ to FeMoco)",
         needs="PennyLane (installed by the first code cell if missing, about 1 min)",
         data="no data file: the molecules are defined by their atom positions."),
]
PATH_RE = re.compile(r"/(?:Users|private|var|tmp)/[^\s'\"\\]*")


def header(h, role):
    page = f"{S.PAGES}handson.html#{h['anchor']}"
    how = ("**How to use:** run the cells from top to bottom (Shift + Enter). Cells marked ✏️ have `___` blanks; the answer is in the "
           "cell's last comment. If you opened this notebook from the course page with *Open in Colab*, you can skip the "
           "*File → Upload notebook* step below."
           if role == "STUDENT" else
           "**Instructor copy:** all blanks filled and every cell executed (outputs saved). Run it again in Colab with *Runtime → Run all*.")
    return (f'<a href="{S.SITE}"><img src="{S.LOGO_URL}" width="170" align="right" alt="Avyagraha"></a>\n\n'
            f"# Session 2 · Hands-on {h['key']} of 3: {h['title']}\n"
            f"**{S.TOPIC}** · Session 2 · Quantum machine learning in practice: optimise, classify, simulate\n\n"
            f"{S.PROGRAMME_MD}\n\n"
            f"**{S.AUTHOR}** · {S.ROLE} · **{S.FIRM}** · [www.aviqlabs.com]({S.SITE})\n\n"
            f"[Course web page: theory, interactive flowcharts and explorers for this hands-on]({page}) · [Quiz]({S.PAGES}quiz.html)\n\n"
            f"**Needs:** {h['needs']}. Everything runs on a classical simulator on the free Colab CPU.  \n"
            f"**Data:** {h['data']}\n\n{how}")


def footer():
    return (f'---\n<a href="{S.SITE}"><img src="{S.LOGO_URL}" width="110" align="left" alt="Avyagraha"></a>\n\n'
            f"**Prepared by {S.AUTHOR}**, {S.ROLE}, **{S.FIRM}**.  \n"
            "Avyagraha works on AI/ML, data analytics and decision-support tools for agriculture and research: "
            "training programmes, consulting, dashboards and AI assistants.  \n"
            f"[www.aviqlabs.com]({S.SITE}) · avinashstat@aviqlabs.com")


def md_cell(text, cid):
    return {"cell_type": "markdown", "id": cid, "metadata": {}, "source": text.splitlines(keepends=True)}


def scrub(nb):
    n = 0
    for c in nb["cells"]:
        src = "".join(c["source"])
        new = PATH_RE.sub("<local path>", src)
        if new != src:
            n += 1
            c["source"] = new.splitlines(keepends=True)
        for o in c.get("outputs", []):
            if "text" in o:
                t = "".join(o["text"]); nt = PATH_RE.sub("<local path>", t)
                if nt != t:
                    n += 1; o["text"] = nt.splitlines(keepends=True)
            for k, v in o.get("data", {}).items():
                if k.startswith("text/"):
                    t = "".join(v) if isinstance(v, list) else v; nt = PATH_RE.sub("<local path>", t)
                    if nt != t:
                        n += 1; o["data"][k] = nt.splitlines(keepends=True)
    return n


def first_code_installs(nb, pkgs):
    code = next(c for c in nb["cells"] if c["cell_type"] == "code")
    src = "".join(code["source"])
    return all(p in src for p in pkgs) and "pip" in src


def build_one(h):
    folder = Q / h["folder"]
    src = {"STUDENT": folder / "notebooks" / f"{h['name']}.ipynb",
           "INSTRUCTOR": folder / "instructor" / f"{h['name']}_SOLUTION.ipynb"}
    info = {}
    for role, path in src.items():
        nb = json.loads(path.read_text(encoding="utf-8"))
        codes = [c for c in nb["cells"] if c["cell_type"] == "code"]
        if role == "INSTRUCTOR":
            errs = [o for c in codes for o in c.get("outputs", []) if o["output_type"] == "error"]
            unexec = [i for i, c in enumerate(codes) if c.get("execution_count") is None]
            assert not errs and not unexec, (h["name"], len(errs), unexec)
        pkgs = ["qiskit", "pylatexenc"] if h["key"] == "A" else ["pennylane"]
        assert first_code_installs(nb, pkgs), f"{h['name']} {role}: first code cell does not install {pkgs}"
        n_scrub = scrub(nb)
        nb["cells"].insert(0, md_cell(header(h, role), f"avyagraha-header-{h['key'].lower()}"))
        nb["cells"].append(md_cell(footer(), f"avyagraha-footer-{h['key'].lower()}"))
        out = ROOT / "notebooks" / f"{h['name']}_{role}.ipynb"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        assert not PATH_RE.search(out.read_text(encoding="utf-8")), out
        info[role] = dict(code_cells=len(codes), scrubbed=n_scrub, kB=round(out.stat().st_size / 1e3))
    return info


def main():
    report = {h["name"]: build_one(h) for h in HANDS_ON}
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "s2_notebooks.json").write_text(json.dumps(report, indent=1))
    for k, v in report.items():
        print(k, v)


if __name__ == "__main__":
    main()
