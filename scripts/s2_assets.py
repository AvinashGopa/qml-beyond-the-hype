"""Session 2 (handson.html) assets: the speaker's figures, animations and guide decks, copied into docs/assets/fig/.

    python scripts/s2_assets.py

PDF figures are rasterised with pdftoppm -r 180 (poppler) into docs/assets/fig/s2_<name>.png.
Read-only use of the source folders ($Q/HA_*, $Q/HB_*, $Q/HC_*).
"""
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT.parent
FIG = ROOT / "docs" / "assets" / "fig"
HO = {"A": Q / "HA_QAOA_Crop_Allocation", "B": Q / "HB_VQC_Crop_Classifier", "C": Q / "HC_VQE_Fertiliser_Chemistry"}
GUIDES = {"A": "HA_QAOA_Crop_Allocation_Guide.pdf", "B": "HB_VQC_Crop_Classifier_Guide.pdf", "C": "HC_VQE_Fertiliser_Chemistry_Guide.pdf"}


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    n = 0
    for key, folder in HO.items():
        for pdf in sorted((folder / "slides" / "figures").glob("*.pdf")):
            out = FIG / f"s2_{pdf.stem}"
            subprocess.run(["pdftoppm", "-r", "180", "-png", "-singlefile", str(pdf), str(out)], check=True)
            n += 1
        for png in sorted((folder / "slides" / "figures").glob("*.png")):
            shutil.copy(png, FIG / f"s2_{png.name}")
            n += 1
        for gif in sorted((folder / "gifs").glob("*.gif")) if (folder / "gifs").exists() else []:
            shutil.copy(gif, FIG / f"s2_{gif.name}")
            n += 1
        shutil.copy(folder / "slides" / GUIDES[key], FIG / f"s2_{GUIDES[key]}")
        n += 1
    print(f"{n} files written to docs/assets/fig/")


if __name__ == "__main__":
    main()
