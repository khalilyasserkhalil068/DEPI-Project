"""Phase 5: final one-time evaluation of the selected model on the Test split.

Usage (from the project root):
    python scripts/evaluate_phase5.py --check-only   # verify everything, never loads Test images
    python scripts/evaluate_phase5.py                # run the final Test evaluation (once)
"""

import argparse
import hashlib
import json
import platform
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import sklearn  # noqa: E402
import torch  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    accuracy_score,
    confusion_matrix,
    precision_recall_fscore_support,
)
from torch.utils.data import DataLoader  # noqa: E402

from src.landcover.config import FIGURES_DIR, PROJECT_ROOT, SPLIT_DIR, TABLES_DIR  # noqa: E402
from src.landcover.data.pipeline import (  # noqa: E402
    EuroSATMSDataset,
    load_manifest,
    load_project_config,
)
from src.landcover.models.experiments import load_experiment_checkpoint  # noqa: E402

EXPECTED_TEST_SAMPLES = 4050
SELECTION_SUMMARY = TABLES_DIR / "phase4_selection_summary.json"
METRICS_PATH = TABLES_DIR / "phase5_test_metrics.json"
PREDICTIONS_PATH = TABLES_DIR / "phase5_test_predictions.csv"
CONFUSION_CSV = TABLES_DIR / "phase5_confusion_matrix.csv"
TOP_ERRORS_PATH = TABLES_DIR / "phase5_top_errors.csv"
CONFUSION_PNG = FIGURES_DIR / "phase5_confusion_matrix.png"


def fail(message):
    sys.exit(f"STOP: {message}")


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def portable_name(path_value):
    """class_folder/file_name.tif, independent of where the data lives on disk."""
    path = Path(path_value)
    return f"{path.parent.name}/{path.name}"


def rel(path):
    return Path(path).resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()


def verify_checkpoint(project, summary, checkpoint_path):
    if not checkpoint_path.is_file():
        fail(
            f"Checkpoint not found: {checkpoint_path}\n"
            "Download it from the team's artifacts space and place it at that path."
        )
    model, ckpt = load_experiment_checkpoint(checkpoint_path)
    expected = summary["best_experiment"]
    config = ckpt["model_config"]

    if summary.get("test_split_used") is not False:
        fail("phase4_selection_summary.json does not confirm that Test was unused.")
    if ckpt.get("experiment", {}).get("name") != expected["experiment"]:
        fail(
            f"Checkpoint experiment is {ckpt.get('experiment', {}).get('name')!r}, "
            f"but the selected experiment is {expected['experiment']!r}."
        )
    if config.get("kind") != expected["model"]:
        fail(f"Model kind {config.get('kind')!r} != selected {expected['model']!r}.")
    if config.get("in_channels") != project["image_shape"][0]:
        fail("Checkpoint input channels do not match configs/project.json.")
    if config.get("num_classes") != len(project["classes"]):
        fail("Checkpoint output classes do not match configs/project.json.")
    if ckpt["class_names"] != project["classes"]:
        fail("Class order in checkpoint differs from configs/project.json.")
    if ckpt["bands"] != project["bands"]:
        fail("Band order in checkpoint differs from configs/project.json.")
    stats = np.load(SPLIT_DIR / "normalization_stats.npz")
    if not (
        np.allclose(ckpt["mean"], stats["mean"], rtol=1e-5)
        and np.allclose(ckpt["std"], stats["std"], rtol=1e-5)
    ):
        fail("Normalization stats in the checkpoint differ from data/splits (train-only stats).")
    if ckpt.get("best_epoch") != expected["best_epoch"]:
        fail(f"best_epoch {ckpt.get('best_epoch')} != selection summary {expected['best_epoch']}.")
    saved_f1 = ckpt["best_validation"]["macro_f1"]
    if abs(saved_f1 - expected["validation_macro_f1"]) > 1e-6:
        fail("Validation macro-F1 stored in the checkpoint does not match the selection summary.")

    with torch.inference_mode():  # random input only; no Test data
        out = model(torch.randn(2, project["image_shape"][0], 64, 64))
    if tuple(out.shape) != (2, len(project["classes"])):
        fail(f"Unexpected logits shape {tuple(out.shape)}.")
    return model, ckpt


def verify_test_manifest(project):
    frame = load_manifest("test")  # raises if a listed file is missing
    if len(frame) != EXPECTED_TEST_SAMPLES:
        fail(f"test.csv has {len(frame)} rows, expected {EXPECTED_TEST_SAMPLES}.")
    names = set(frame["Image_Path"].map(portable_name))
    if len(names) != len(frame):
        fail("Duplicate samples inside test.csv.")
    for other in ("train", "validation"):
        overlap = names & set(load_manifest(other)["Image_Path"].map(portable_name))
        if overlap:
            fail(f"Test overlaps with {other}: {len(overlap)} samples.")
    fingerprint = hashlib.sha256(
        "\n".join(
            sorted(f"{portable_name(p)},{label}" for p, label in zip(frame["Image_Path"], frame["Label"]))
        ).encode("utf-8")
    ).hexdigest()
    return frame, fingerprint


def predict(model, frame, mean, std, batch_size):
    dataset = EuroSATMSDataset(frame, mean, std, training=False)
    loader = DataLoader(dataset, batch_size=batch_size, shuffle=False, num_workers=0)
    probabilities = []
    with torch.inference_mode():
        for images, _ in loader:
            probabilities.append(torch.softmax(model(images), dim=1).numpy())
    return np.concatenate(probabilities)


def save_confusion_figure(matrix, class_names):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    normalized = matrix / matrix.sum(axis=1, keepdims=True)
    fig, axis = plt.subplots(figsize=(9, 8))
    image = axis.imshow(normalized, cmap="Blues", vmin=0, vmax=1)
    axis.set_xticks(range(len(class_names)))
    axis.set_yticks(range(len(class_names)))
    axis.set_xticklabels(class_names, rotation=45, ha="right")
    axis.set_yticklabels(class_names)
    axis.set_xlabel("Predicted")
    axis.set_ylabel("True")
    axis.set_title("Phase 5 Test confusion matrix (counts; color = row share)")
    for i in range(len(class_names)):
        for j in range(len(class_names)):
            axis.text(
                j, i, int(matrix[i, j]), ha="center", va="center",
                color="white" if normalized[i, j] > 0.5 else "black", fontsize=8,
            )
    fig.colorbar(image, ax=axis, fraction=0.046)
    CONFUSION_PNG.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(CONFUSION_PNG, dpi=150)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description="Phase 5 final Test evaluation.")
    parser.add_argument("--check-only", action="store_true",
                        help="Verify checkpoint and manifests only; Test images are never loaded.")
    parser.add_argument("--force", action="store_true",
                        help="Allow re-running even though Test predictions already exist.")
    parser.add_argument("--checkpoint", default=None,
                        help="Override checkpoint path (default: the one in the Phase 4 selection summary).")
    parser.add_argument("--batch-size", type=int, default=64)
    args = parser.parse_args()

    project = load_project_config()
    summary = json.loads(SELECTION_SUMMARY.read_text(encoding="utf-8"))
    checkpoint_path = (
        Path(args.checkpoint)
        if args.checkpoint
        else PROJECT_ROOT / summary["best_experiment"]["checkpoint"].replace("\\", "/")
    )

    if PREDICTIONS_PATH.exists() and not args.check_only and not args.force:
        fail(
            "Test predictions already exist. The final evaluation is meant to run once; "
            "use --force only if you must repeat it (and document why)."
        )

    model, ckpt = verify_checkpoint(project, summary, checkpoint_path)
    frame, fingerprint = verify_test_manifest(project)
    checkpoint_sha = sha256_file(checkpoint_path)
    test_csv_sha = sha256_file(SPLIT_DIR / "test.csv")
    selected = summary["best_experiment"]["experiment"]

    print(f"Checkpoint OK: {rel(checkpoint_path)} (experiment {selected}, best epoch {ckpt['best_epoch']})")
    print(f"Checkpoint SHA-256: {checkpoint_sha}")
    print(f"Test manifest OK: {len(frame)} samples, no overlap with train/validation")
    print(f"test.csv SHA-256 (path-dependent): {test_csv_sha}")
    print(f"Test sample-list fingerprint (path-independent): {fingerprint}")
    if args.check_only:
        print("\nAll checks passed. Test images were NOT loaded.")
        return

    classes = project["classes"]
    class_ids = list(range(len(classes)))
    started = time.time()
    probabilities = predict(model, frame, np.asarray(ckpt["mean"], dtype=np.float32),
                            np.asarray(ckpt["std"], dtype=np.float32), args.batch_size)
    if len(probabilities) != len(frame):
        fail("Number of predictions differs from number of Test samples.")
    elapsed = time.time() - started

    predicted_ids = probabilities.argmax(axis=1)
    predictions = pd.DataFrame(
        {
            "sample": frame["Image_Path"].map(portable_name).values,
            "true_label": frame["Label"].values,
            "predicted_label": [classes[i] for i in predicted_ids],
            "confidence": probabilities.max(axis=1),
        }
    )
    predictions["correct"] = predictions["true_label"] == predictions["predicted_label"]
    for index, name in enumerate(classes):
        predictions[f"prob_{name}"] = probabilities[:, index]
    PREDICTIONS_PATH.parent.mkdir(parents=True, exist_ok=True)
    predictions.to_csv(PREDICTIONS_PATH, index=False)

    # Every metric below is derived from the saved predictions file.
    saved = pd.read_csv(PREDICTIONS_PATH)
    to_id = {name: index for index, name in enumerate(classes)}
    y_true = saved["true_label"].map(to_id).to_numpy()
    y_pred = saved["predicted_label"].map(to_id).to_numpy()

    matrix = confusion_matrix(y_true, y_pred, labels=class_ids)
    if int(matrix.sum()) != len(saved):
        fail("Confusion matrix total differs from the number of evaluated samples.")
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=class_ids, zero_division=0
    )
    macro = precision_recall_fscore_support(
        y_true, y_pred, labels=class_ids, average="macro", zero_division=0)[:3]
    weighted = precision_recall_fscore_support(
        y_true, y_pred, labels=class_ids, average="weighted", zero_division=0)[:3]

    pd.DataFrame(matrix, index=classes, columns=classes).rename_axis("true\\predicted").to_csv(CONFUSION_CSV)
    save_confusion_figure(matrix, classes)

    errors = saved[~saved["correct"]].sort_values("confidence", ascending=False)
    errors[["sample", "true_label", "predicted_label", "confidence"]].head(20).to_csv(
        TOP_ERRORS_PATH, index=False)

    pairs = [
        {"true": classes[i], "predicted": classes[j], "count": int(matrix[i, j])}
        for i in class_ids for j in class_ids if i != j and matrix[i, j] > 0
    ]
    pairs.sort(key=lambda item: -item["count"])

    metrics = {
        "evaluated_samples": int(len(saved)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_average": {"precision": float(macro[0]), "recall": float(macro[1]), "f1": float(macro[2])},
        "weighted_average": {"precision": float(weighted[0]), "recall": float(weighted[1]), "f1": float(weighted[2])},
        "per_class": {
            name: {
                "precision": float(precision[i]), "recall": float(recall[i]),
                "f1": float(f1[i]), "support": int(support[i]),
            }
            for i, name in enumerate(classes)
        },
        "misclassified": int((~saved["correct"]).sum()),
        "top_confusions": pairs[:10],
        "checkpoint": {
            "path": rel(checkpoint_path), "sha256": checkpoint_sha, "experiment": selected,
            "model_kind": ckpt["model_config"]["kind"], "best_epoch": ckpt["best_epoch"],
            "validation_macro_f1": ckpt["best_validation"]["macro_f1"],
        },
        "test_manifest": {
            "rows": int(len(frame)), "test_csv_sha256_path_dependent": test_csv_sha,
            "sample_list_fingerprint_path_independent": fingerprint,
        },
        "class_order": classes,
        "test_used_for_selection": False,
        "environment": {
            "python": platform.python_version(), "torch": torch.__version__,
            "numpy": np.__version__, "pandas": pd.__version__, "scikit_learn": sklearn.__version__,
            "device": "cpu", "batch_size": args.batch_size,
        },
        "command": " ".join(sys.argv),
        "evaluation_seconds": round(elapsed, 1),
        "evaluated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    print(f"\nEvaluated {len(saved)} Test samples in {elapsed:.0f}s")
    print(f"Accuracy {metrics['accuracy']:.4f} | macro-F1 {macro[2]:.4f} | weighted-F1 {weighted[2]:.4f}")
    print(f"Misclassified: {metrics['misclassified']}")
    print("Top confusions:", pairs[:5])


if __name__ == "__main__":
    main()