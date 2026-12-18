"""Case studies page (s3): Colab copies of the speaker's five case-study notebooks (CS1, CS2 A and B, CS3, CS4).

    python scripts/s3_notebooks.py            (add --no-exec to reuse the saved CS1 outputs)

For each notebook in $Q (read-only):
  * add the Avyagraha header cell (logo, title, author line, link to cases.html#csN) and the course footer
    (common/nbbuild.py footer()), keep the speaker's cells unchanged;
  * CS1 has no saved outputs: it is executed here on the Jupyter kernel qvaani-venv (it downloads NASA POWER
    and NOAA data; about 30 s), stderr warnings dropped;
  * scrub local paths (/Users/..., /var/folders/...) from sources and outputs;
  * write notebooks/<name>_INSTRUCTOR.ipynb (executed outputs) and notebooks/<name>_STUDENT.ipynb (outputs cleared).
A summary (sizes, executed or not, cells) goes to results/s3_notebooks.json.
"""
import copy
import json
import re
import sys
import tempfile
from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT.parent
sys.path.insert(0, str(ROOT / "common"))
import shared as S  # noqa: E402
from nbbuild import footer  # noqa: E402

PAGE = S.PAGES + "cases.html"
NBS = [
    dict(key="cs1", file="CS1_Quantum_Reservoir_Vidarbha", src=Q / "CS_Quantum_Reservoir_Vidarbha/notebook/CS_Quantum_Reservoir_Colab.ipynb",
         title="Case study 1 · A quantum reservoir computer for crop-water demand (ET₀) and El Niño",
         data="NASA POWER daily weather for Nagpur (2001–2025) and the NOAA Niño-3.4 index, both downloaded by the notebook from their public "
              "servers (no upload, no login).",
         note="**About this short version.** It runs one site (Nagpur) and Niño-3.4 with seed 0 and compares the quantum reservoir with "
              "persistence, ridge regression, random forest and an echo state network. The LSTM, SVR, gradient boosting, MLP and the "
              "variational quantum regressor of the full 11-model, 21-task study are not run here (the opening cell lists an LSTM, but "
              "the code leaves it out to keep the run short). Runtime on Colab: a few minutes; most of it is the data download.",
         execute=True),
    dict(key="cs2", file="CS2_PartA_Quantum_Sensor_Network", src=Q / "CS2_Where_QML_Wins/notebook/CS2_PartA_Quantum_Sensor_Network_Colab.ipynb",
         title="Case study 2 · Part A: an entangled quantum-sensor network finds the aquifer (simulation)",
         data="Simulated surveys made by the notebook itself (no download). The quantum sensors are simulated: no entangled gravimeter "
              "network exists yet.",
         note="Runs on a standard Colab CPU with NumPy, SciPy and scikit-learn (all preinstalled).", execute=False),
    dict(key="cs2", file="CS2_PartB_EuroSAT_Replica", src=Q / "CS2_Where_QML_Wins/notebook/CS2_PartB_EuroSAT_Replica_Colab.ipynb",
         title="Case study 2 · Part B: replicating a hybrid quantum CNN on EuroSAT satellite images",
         data="EuroSAT RGB (Helber et al. 2019), 27 000 Sentinel-2 tiles, downloaded by the notebook from the public Zenodo record "
              "7711810 (about 90 MB, no login).",
         note="Uses PyTorch (preinstalled on Colab); the 4-qubit circuit is simulated exactly in PyTorch. About 15 minutes on a Colab CPU.",
         execute=False),
    dict(key="cs3", file="CS3_QCNN_vs_CNN_Crop_Images", src=Q / "CS3_QCNN_Crop_Images/notebook/CS3_QCNN_vs_CNN_Crop_Images.ipynb",
         title="Case study 3 · Quantum CNN vs classical CNN on crop images",
         data="MNIST and Fashion-MNIST (reproduction), EuroSAT RGB and iBean bean-leaf photos, all downloaded by the notebook from public "
              "Hugging Face parquet mirrors and Zenodo (no login). The helper modules qcnn_lib.py, qcnn_data.py and qcnn_experiments.py are "
              "written by the notebook itself (%%writefile cells), so nothing has to be uploaded.",
         note="The first cell installs PennyLane and pyarrow on Colab. The saved outputs took about 100 minutes on a 10-core laptop; "
              "on a free Colab CPU set `N_SEEDS = 3` (about 40 minutes).", execute=False),
    dict(key="cs4", file="CS4_QCNN_vs_CNN_Potato_Disease", src=Q / "CS4_QCNN_Potato_Disease/notebook/CS4_QCNN_vs_CNN_Potato_Disease.ipynb",
         title="Case study 4 · Quantum CNN vs classical CNN on potato leaf disease photos",
         data="Potato Leaf Disease Dataset in Uncontrolled Environment (Shabrina et al. 2024, Data in Brief 52:109955; Mendeley Data "
              "doi:10.17632/ptz377bwb8.1, CC BY 4.0): 3 076 field photos, 7 classes, downloaded by the notebook from the public Mendeley "
              "API with a hash check (about 730 MB, no login). The four helper modules are written by the notebook itself (%%writefile cells).",
         note="The first cell installs PennyLane on Colab. The quantum and small-model part took 9 minutes on a 10-core laptop; on a free "
              "Colab CPU set `N_SEEDS = 3`. The reference networks (an ordinary CNN and a fine-tuned EfficientNet-B0) run only when a GPU "
              "is present: choose Runtime → Change runtime type → GPU.", execute=False),
]
HOME = str(Path.home())


def header(spec, role):
    return (f'<a href="{S.SITE}"><img src="{S.LOGO_URL}" width="170" align="right" alt="Avyagraha"></a>\n\n'
            f"# {spec['title']}\n"
            f"**{S.TOPIC}** · Case studies: beyond the hype, tested\n\n{S.PROGRAMME_MD}\n\n"
            f"**{S.AUTHOR}** · {S.ROLE} · **{S.FIRM}** · [www.aviqlabs.com]({S.SITE})\n\n"
            f"[Course web page for this case study: story, method, figures and interactive results]({PAGE}#{spec['key']}) · "
            f"[Quiz]({S.PAGES}quiz.html)\n\n"
            f"**Data:** {spec['data']}\n\n{spec['note']}\n\n"
            + ("**Participant copy:** outputs cleared. Run the cells from top to bottom (Shift + Enter), or Runtime → Run all."
               if role == "STUDENT" else "**Instructor copy:** all cells executed; the outputs are the ones discussed on the course web page."))


def scrub(text):
    text = text.replace(str(Q) + "/", "").replace(str(Q), "…").replace(HOME, "~")
    text = re.sub(r"/var/folders/[^\s:'\"]+", "<tmp>", text)
    return text


def scrub_nb(nb):
    for c in nb.cells:
        c.source = scrub(c.source)
        for o in c.get("outputs", []):
            if "text" in o:
                o["text"] = scrub(o["text"] if isinstance(o["text"], str) else "".join(o["text"]))
            for mime in ("text/plain", "text/html", "text/markdown"):
                if "data" in o and mime in o["data"]:
                    v = o["data"][mime]
                    o["data"][mime] = scrub(v if isinstance(v, str) else "".join(v))
    return nb


def strip_title(src):
    """The speaker's first cell starts with its own title and author lines: the header cell replaces them."""
    keep = [ln for ln in src.splitlines() if not (ln.startswith("# ") or ln.startswith("### *Beyond") or ln.startswith("### Case study")
                                                  or ln.startswith("Prepared by"))]
    return "\n".join(keep).strip("\n")


def execute(nb):
    from nbconvert.preprocessors import ExecutePreprocessor
    with tempfile.TemporaryDirectory() as d:
        ExecutePreprocessor(timeout=1800, kernel_name="qvaani-venv").preprocess(nb, {"metadata": {"path": d}})
    for c in nb.cells:
        if c.cell_type == "code":
            c.outputs = [o for o in c.outputs if not (o.output_type == "stream" and o.name == "stderr")]
            bad = [o for o in c.outputs if o.output_type == "error"]
            if bad:
                raise RuntimeError(f"error while executing: {bad[0]['ename']}: {bad[0]['evalue']}")
    return nb


def main(do_exec=True):
    out = ROOT / "notebooks"
    out.mkdir(exist_ok=True)
    report = {}
    for spec in NBS:
        src = nbf.read(spec["src"], as_version=4)
        inst_path = out / f"{spec['file']}_INSTRUCTOR.ipynb"
        body = copy.deepcopy(src.cells)
        body[0].source = strip_title(body[0].source)
        nb = nbf.v4.new_notebook()
        nb.metadata = {"kernelspec": {"name": "python3", "display_name": "Python 3", "language": "python"},
                       "language_info": {"name": "python"}, "colab": {"provenance": []}}
        nb.cells = [nbf.v4.new_markdown_cell(header(spec, "INSTRUCTOR"))] + body + [nbf.v4.new_markdown_cell(footer())]
        executed_here = False
        if spec["execute"]:
            if do_exec or not inst_path.exists():
                nb = execute(nb)
                executed_here = True
            else:                                   # reuse outputs saved by an earlier run
                old = nbf.read(inst_path, as_version=4)
                for c_new, c_old in zip(nb.cells, old.cells):
                    if c_new.cell_type == "code":
                        c_new.outputs, c_new.execution_count = c_old.outputs, c_old.execution_count
        nb = scrub_nb(nb)
        nb.nbformat, nb.nbformat_minor = 4, 4          # plain v4.4: no cell ids needed
        for c in nb.cells:
            c.pop("id", None)
        nbf.write(nb, inst_path)
        st = copy.deepcopy(nb)
        st.cells[0].source = header(spec, "STUDENT")
        for c in st.cells:
            if c.cell_type == "code":
                c.outputs, c.execution_count = [], None
        nbf.write(st, out / f"{spec['file']}_STUDENT.ipynb")
        txt = inst_path.read_text(encoding="utf-8") + (out / f"{spec['file']}_STUDENT.ipynb").read_text(encoding="utf-8")
        assert "/Users/" not in txt and "avinashgopa/" not in txt and "/var/folders" not in txt, spec["file"]
        n_err = sum(o.get("output_type") == "error" for c in nb.cells if c.cell_type == "code" for o in c.outputs)
        n_out = sum(bool(c.outputs) for c in nb.cells if c.cell_type == "code")
        n_code = sum(c.cell_type == "code" for c in nb.cells)
        size = inst_path.stat().st_size
        assert size < 4e6, (spec["file"], size)
        report[spec["file"]] = dict(instructor_bytes=size, student_bytes=(out / f"{spec['file']}_STUDENT.ipynb").stat().st_size,
                                    code_cells=n_code, cells_with_output=n_out, errors=n_err,
                                    executed_here=executed_here or (spec["execute"] and not do_exec))
        print(f"{spec['file']}: {size / 1e6:.2f} MB, {n_out}/{n_code} code cells with output, {n_err} errors"
              + (" (executed now on qvaani-venv)" if executed_here else ""))
    (ROOT / "results" / "s3_notebooks.json").write_text(json.dumps(report, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main(do_exec="--no-exec" not in sys.argv)
