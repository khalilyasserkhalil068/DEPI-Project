"""Validation-only, reproducible model comparison for Phase 4."""

import csv
import json
import random
import time
from pathlib import Path

import numpy as np
import torch
from sklearn.metrics import f1_score
from torch import nn
from torch.utils.data import DataLoader

from ..config import FIGURES_DIR, MODELS_DIR, PROJECT_ROOT, SPLIT_DIR, TABLES_DIR
from ..data.pipeline import load_manifest, load_project_config
from .cnn import BaselineCNN, cnn_config_from_project
from .phase4_data import CachedEuroSATDataset
from .residual_cnn import build_residual_model


EXPERIMENT_CONFIG = PROJECT_ROOT / "configs" / "phase4_experiments.json"
COMPARISON_PATH = TABLES_DIR / "phase4_model_comparison.csv"
SUMMARY_PATH = TABLES_DIR / "phase4_selection_summary.json"
BEST_MODEL_PATH = MODELS_DIR / "phase4_best_model.pt"


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def _build_model(experiment):
    project = load_project_config()
    if experiment["model"] == "baseline_cnn":
        config = cnn_config_from_project(
            conv_channels=tuple(experiment["conv_channels"]),
            hidden_dim=experiment["hidden_dim"],
            dropout=experiment["dropout"],
        )
        model = BaselineCNN(config)
        model_config = {"kind": "baseline_cnn", **config.to_dict()}
    elif experiment["model"] == "residual_cnn":
        model = build_residual_model(dropout=experiment["dropout"])
        model_config = {"kind": "residual_cnn", **model.config}
    else:
        raise ValueError(f"Unsupported model type: {experiment['model']}")
    if model_config["num_classes"] != len(project["classes"]):
        raise ValueError("Model output classes do not match the project class list.")
    return model, model_config


def _loader_options(config):
    workers = config["num_workers"]
    options = {
        "num_workers": workers,
        "pin_memory": torch.cuda.is_available(),
    }
    if workers > 0:
        options["persistent_workers"] = True
        options["prefetch_factor"] = 2
    return options


def _loaders(config, experiment):
    stats = np.load(SPLIT_DIR / "normalization_stats.npz")
    mean, std = stats["mean"], stats["std"]
    train_dataset = CachedEuroSATDataset(
        "train", load_manifest("train"), mean, std,
        training=True, augment=experiment["augment"],
    )
    validation_dataset = CachedEuroSATDataset(
        "validation", load_manifest("validation"), mean, std, training=False,
    )
    generator = torch.Generator().manual_seed(config["seed"])
    loader_options = _loader_options(config)
    train_loader = DataLoader(
        train_dataset,
        batch_size=config["batch_size"],
        shuffle=True,
        generator=generator,
        **loader_options,
    )
    validation_loader = DataLoader(
        validation_dataset,
        batch_size=config["batch_size"],
        shuffle=False,
        **loader_options,
    )
    return train_loader, validation_loader, mean, std


def _run_epoch(model, loader, criterion, device, optimizer=None, max_batches=None):
    is_training = optimizer is not None
    model.train(is_training)
    loss_sum = 0.0
    correct = 0
    count = 0
    predictions, labels_seen = [], []
    context = torch.enable_grad() if is_training else torch.inference_mode()
    with context:
        for images, labels in loader:
            if max_batches is not None and count // loader.batch_size >= max_batches:
                break
            images = images.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)
            logits = model(images)
            loss = criterion(logits, labels)
            if is_training:
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                optimizer.step()
            batch_size = labels.size(0)
            loss_sum += loss.item() * batch_size
            correct += (logits.argmax(dim=1) == labels).sum().item()
            count += batch_size
            if not is_training:
                predictions.extend(logits.argmax(dim=1).cpu().tolist())
                labels_seen.extend(labels.cpu().tolist())
    metrics = {"loss": loss_sum / count, "accuracy": correct / count}
    if not is_training:
        project = load_project_config()
        class_ids = list(range(len(project["classes"])))
        per_class = f1_score(
            labels_seen, predictions, labels=class_ids,
            average=None, zero_division=0,
        )
        metrics["macro_f1"] = float(np.mean(per_class))
        metrics["weighted_f1"] = float(
            f1_score(
                labels_seen, predictions, labels=class_ids,
                average="weighted", zero_division=0,
            )
        )
        metrics["per_class_f1"] = {
            name: float(score) for name, score in zip(project["classes"], per_class)
        }
    return metrics


def _save_checkpoint(path, model, model_config, experiment, config, mean, std, epoch, metrics):
    project = load_project_config()
    payload = {
        "state_dict": model.state_dict(),
        "model_config": model_config,
        "experiment": experiment,
        "training_config": config,
        "class_names": project["classes"],
        "bands": project["bands"],
        "mean": [float(value) for value in mean],
        "std": [float(value) for value in std],
        "seed": config["seed"],
        "best_epoch": epoch,
        "best_validation": metrics,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(payload, path)


def _save_history_and_curves(history, experiment_name):
    history_path = TABLES_DIR / f"phase4_{experiment_name}_history.csv"
    history_path.parent.mkdir(parents=True, exist_ok=True)
    with history_path.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(history[0]))
        writer.writeheader()
        writer.writerows(history)

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    epochs = [row["epoch"] for row in history]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].plot(epochs, [row["train_loss"] for row in history], label="Train")
    axes[0].plot(epochs, [row["validation_loss"] for row in history], label="Validation")
    axes[0].set_title("Loss")
    axes[1].plot(epochs, [row["validation_accuracy"] for row in history], label="Validation")
    axes[1].plot(epochs, [row["validation_macro_f1"] for row in history], label="Macro F1")
    axes[1].set_title("Validation metrics")
    for axis in axes:
        axis.set_xlabel("Epoch")
        axis.legend()
        axis.grid(alpha=0.3)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / f"phase4_{experiment_name}_curves.png", dpi=150)
    plt.close(fig)
    return history_path


def _fit_experiment(config, experiment):
    set_seed(config["seed"])
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    train_loader, validation_loader, mean, std = _loaders(config, experiment)
    model, model_config = _build_model(experiment)
    model.to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=config["learning_rate"], weight_decay=config["weight_decay"]
    )
    criterion = nn.CrossEntropyLoss()
    checkpoint_path = MODELS_DIR / "phase4" / f"{experiment['name']}_best.pt"
    history = []
    best_loss = float("inf")
    best_metrics = None
    best_epoch = 0
    bad_epochs = 0
    started = time.time()

    print(
        f"Starting {experiment['name']} on {device}; "
        f"torch={torch.__version__}, train={len(train_loader.dataset)}, "
        f"validation={len(validation_loader.dataset)}"
    )
    for epoch in range(1, config["max_epochs"] + 1):
        max_batches = config.get("max_batches_per_epoch")
        train_metrics = _run_epoch(
            model, train_loader, criterion, device, optimizer, max_batches=max_batches
        )
        validation_metrics = _run_epoch(
            model, validation_loader, criterion, device, max_batches=max_batches
        )
        history.append(
            {
                "epoch": epoch,
                "train_loss": train_metrics["loss"],
                "train_accuracy": train_metrics["accuracy"],
                "validation_loss": validation_metrics["loss"],
                "validation_accuracy": validation_metrics["accuracy"],
                "validation_macro_f1": validation_metrics["macro_f1"],
                "validation_weighted_f1": validation_metrics["weighted_f1"],
            }
        )
        if validation_metrics["loss"] < best_loss:
            best_loss = validation_metrics["loss"]
            best_metrics = validation_metrics
            best_epoch = epoch
            bad_epochs = 0
            _save_checkpoint(
                checkpoint_path, model, model_config, experiment, config,
                mean, std, epoch, validation_metrics,
            )
            marker = " *best"
        else:
            bad_epochs += 1
            marker = ""
        print(
            f"{experiment['name']} | {epoch}/{config['max_epochs']} "
            f"train_loss={train_metrics['loss']:.4f} "
            f"val_loss={validation_metrics['loss']:.4f} "
            f"val_acc={validation_metrics['accuracy']:.4f} "
            f"val_macro_f1={validation_metrics['macro_f1']:.4f} "
            f"patience={bad_epochs}/{config['patience']}{marker}"
        )
        if bad_epochs >= config["patience"]:
            break

    history_path = _save_history_and_curves(history, experiment["name"])
    return {
        "experiment": experiment["name"],
        "model": experiment["model"],
        "augment": experiment["augment"],
        "seed": config["seed"],
        "batch_size": config["batch_size"],
        "learning_rate": config["learning_rate"],
        "weight_decay": config["weight_decay"],
        "epochs_run": len(history),
        "best_epoch": best_epoch,
        "validation_loss": best_metrics["loss"],
        "validation_accuracy": best_metrics["accuracy"],
        "validation_macro_f1": best_metrics["macro_f1"],
        "validation_weighted_f1": best_metrics["weighted_f1"],
        "per_class_f1": best_metrics["per_class_f1"],
        "training_seconds": round(time.time() - started, 1),
        "parameter_count": sum(parameter.numel() for parameter in model.parameters()),
        "checkpoint": str(checkpoint_path.relative_to(PROJECT_ROOT)),
        "history": str(history_path.relative_to(PROJECT_ROOT)),
    }


def run_phase4(config_path=EXPERIMENT_CONFIG, overrides=None):
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    if overrides:
        config.update(overrides)
    results = [_fit_experiment(config, experiment) for experiment in config["experiments"]]
    results.sort(key=lambda result: (-result["validation_macro_f1"], result["validation_loss"]))
    best = results[0]
    source_checkpoint = PROJECT_ROOT / best["checkpoint"]
    BEST_MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    BEST_MODEL_PATH.write_bytes(source_checkpoint.read_bytes())
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    columns = [key for key, value in results[0].items() if not isinstance(value, dict)]
    with COMPARISON_PATH.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        writer.writerows(
            {key: value for key, value in result.items() if key in columns}
            for result in results
        )
    summary = {
        "selection_metric": "validation_macro_f1",
        "tie_breaker": "validation_loss",
        "test_split_used": False,
        "best_experiment": best,
        "experiments": results,
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"\nSelected {best['experiment']} by validation macro-F1.")
    print(f"Comparison: {COMPARISON_PATH}")
    print(f"Best checkpoint: {BEST_MODEL_PATH}")
    return summary


def load_experiment_checkpoint(path=BEST_MODEL_PATH, device="cpu"):
    checkpoint = torch.load(path, map_location=device, weights_only=True)
    model_config = dict(checkpoint["model_config"])
    model_kind = model_config.pop("kind")
    if model_kind == "baseline_cnn":
        from .cnn import CNNConfig

        model = BaselineCNN(CNNConfig.from_dict(model_config))
    elif model_kind == "residual_cnn":
        model = build_residual_model(dropout=model_config["dropout"])
    else:
        raise ValueError(f"Unknown model type in checkpoint: {model_kind}")
    model.load_state_dict(checkpoint["state_dict"])
    model.to(device).eval()
    return model, checkpoint
