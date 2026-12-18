"""Case studies page (s3): copy the speaker's figures and public PDFs into docs/assets.

    python scripts/s3_assets.py

PNG figures are copied as they are; figures that exist only as PDF are rendered with pdftoppm -r 180.
All go to docs/assets/fig/s3_<case>_<name>.png. Decks, the CS3 report and the CS2 presenter guide go to
docs/assets/s3_*.pdf. The CS1 manuscript (an unpublished paper draft) is deliberately NOT copied.
"""
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
Q = ROOT.parent
FIG = ROOT / "docs" / "assets" / "fig"
C1, C2, C3 = Q / "CS_Quantum_Reservoir_Vidarbha", Q / "CS2_Where_QML_Wins", Q / "CS3_QCNN_Crop_Images"
C4, NOTES = Q / "CS4_QCNN_Potato_Disease", Q / "Notes_QUBO_QAOA_VQE_VQC"
FIGS = {
    "s3_cs1_schematic": C1 / "figures/Fig1_QRC_schematic.png",
    "s3_cs1_data": C1 / "figures/slides/Fig2_data_splits.png",
    "s3_cs1_heatmap": C1 / "figures/Fig4_skill_heatmap.png",
    "s3_cs1_rank": C1 / "figures/slides/S_rank.pdf",
    "s3_cs1_gain": C1 / "figures/slides/S_gain.pdf",
    "s3_cs1_forecast": C1 / "figures/slides/Fig8_forecast_examples.png",
    "s3_cs1_memory": C1 / "figures/slides/Fig3_fading_memory.png",
    "s3_cs1_learning": C1 / "figures/slides/Fig6_learning_curves.png",
    "s3_cs1_noise": C1 / "figures/slides/Fig7_noise_scaling.png",
    "s3_cs2_field": C2 / "figures/src/A1_field.pdf",
    "s3_cs2_readout": C2 / "figures/src/A2_readout.pdf",
    "s3_cs2_accuracy": C2 / "figures/slides/A3_accuracy_vs_shots.png",
    "s3_cs2_shots": C2 / "figures/slides/A4_shots_needed.png",
    "s3_cs2_noise": C2 / "figures/slides/A5_noise_crossover.png",
    "s3_cs2_weights": C2 / "figures/slides/A6_learned_weights.png",
    "s3_cs2_tilt": C2 / "figures/slides/A7_tilt.png",
    "s3_cs2_replica": C2 / "figures/slides/B1_eurosat_replica.png",
    "s3_cs2_curves": C2 / "figures/slides/B2_learning_curves.png",
    "s3_cs3_circuit": C3 / "figures/src/qcnn_circuit.pdf",
    "s3_cs3_images": C3 / "notebook/figures/F1_images.png",
    "s3_cs3_repro": C3 / "figures/slides/S1_reproduction.png",
    "s3_cs3_small": C3 / "figures/slides/S2_qcnn_vs_small_cnn.png",
    "s3_cs3_main": C3 / "notebook/figures/F3_crop_main.png",
    "s3_cs3_few": C3 / "notebook/figures/F4_few_labels.png",
    "s3_cs3_long": C3 / "figures/slides/S3_long_training.png",
    "s3_cs4_photos": C4 / "notebook/figures/F1_photos.png",
    "s3_cs4_conflict": C4 / "notebook/figures/F2_conflicting_labels.png",
    "s3_cs4_two": C4 / "notebook/figures/F3_two_class.png",
    "s3_cs4_seven": C4 / "notebook/figures/F4_seven_class.png",
    "s3_cs4_confusion": C4 / "notebook/figures/F5_confusion_finetuned.png",
    "s3_cs4_few": C4 / "notebook/figures/F6_few_labels.png",
    "s3_loop": NOTES / "figures/fig_hybrid_loop.png",
}
PDFS = {
    "s3_CS1_Quantum_Reservoir_slides.pdf": C1 / "slides/CS_QRC_CaseStudy.pdf",
    "s3_CS2_Where_QML_Wins_slides.pdf": C2 / "slides/CS2_Where_QML_Wins.pdf",
    "s3_CS2_Presenter_Guide.pdf": C2 / "guide/CS2_Presenter_Guide.pdf",
    "s3_CS3_QCNN_Crop_Images_slides.pdf": C3 / "slides/CS3_QCNN_Crop_Images.pdf",
    "s3_CS3_QCNN_Crop_Images_Report.pdf": C3 / "report/CS3_QCNN_Crop_Images_Report.pdf",
    "s3_CS4_QCNN_Potato_Disease_slides.pdf": C4 / "slides/CS4_QCNN_Potato_Disease.pdf",
    "s3_CS4_QCNN_Potato_Disease_Report.pdf": C4 / "report/CS4_QCNN_Potato_Disease_Report.pdf",
    "notes_Variational_Quantum_Models.pdf": NOTES / "Notes_QUBO_QAOA_VQE_VQC.pdf",
    "notes_Variational_Quantum_Models.docx": NOTES / "Notes_QUBO_QAOA_VQE_VQC.docx",
}


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    for name, src in FIGS.items():
        if src.suffix == ".pdf":
            subprocess.run(["pdftoppm", "-r", "180", "-png", "-singlefile", str(src), str(FIG / name)], check=True)
        else:
            shutil.copy(src, FIG / f"{name}.png")
    for name, src in PDFS.items():
        shutil.copy(src, ROOT / "docs" / "assets" / name)
    print(f"{len(FIGS)} figures -> docs/assets/fig/s3_*.png; {len(PDFS)} PDFs -> docs/assets/s3_*.pdf")


if __name__ == "__main__":
    main()
