"""Training and validation loop for the baseline CNN."""

import copy
import csv
import json
import platform
import random
import time

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader

from ..config import (
    FIGURES_DIR,
    MODELS_DIR,
    PROJECT_ROOT,
    SPLIT_DIR,
    TABLES_DIR,
    create_project_directories,
)
from ..data.pipeline import EuroSATMSDataset, load_manifest, load_project_config
from .cnn import BaselineCNN, CNNConfig, cnn_config_from_project

TRAINING_CONFIG_PATH = PROJECT_ROOT / "configs" / "training.json"
CHECKPOINT_PATH = MODELS_DIR / "baseline_cnn_best.pt"
HISTORY_PATH = TABLES_DIR / "baseline_training_history.csv"
SUMMARY_PATH = TABLES_DIR / "baseline_run_summary.json"
CURVES_PATH = FIGURES_DIR / "baseline_training_curves.png"


def load_training_config(path=TRAINING_CONFIG_PATH):
    return json.loads(path.read_text(encoding="utf-8"))


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def get_device():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def build_loaders(cfg):
    stats = np.load(SPLIT_DIR / "normalization_stats.npz")
    mean, std = stats["mean"], stats["std"]
    train_set = EuroSATMSDataset(
        load_manifest("train"), mean, std, training=True, augment=cfg["augment"]
    )
    val_set = EuroSATMSDataset(load_manifest("validation"), mean, std, training=False)
    generator = torch.Generator()
    generator.manual_seed(cfg["seed"])
    pin = torch.cuda.is_available()
    train_loader = DataLoader(
        train_set,
        batch_size=cfg["batch_size"],
        shuffle=True,
        num_workers=cfg["num_workers"],
        generator=generator,
        pin_memory=pin,
    )
    val_loader = DataLoader(
        val_set,
        batch_size=cfg["batch_size"],
        shuffle=False,
        num_workers=cfg["num_workers"],
        pin_memory=pin,
    )
    return train_loader, val_loader, mean, std


def run_epoch(model, loader, criterion, device, optimizer=None, max_batches=None):
    """One pass over loader. Loss is weighted by the number of samples."""
    training = optimizer is not None
    model.train(training)
    total_loss, correct, count = 0.0, 0, 0
    context = torch.enable_grad() if training else torch.inference_mode()
    with context:
        for index, (images, labels) in enumerate(loader):
            if max_batches is not None and index >= max_batches:
                break
            images = images.to(device)
            labels = labels.to(device)
            logits = model(images)
            loss = criterion(logits, labels)
            if training:
                optimizer.zero_grad(set_to_none=True)
                loss.backward()
                optimizer.step()
            batch_size = labels.size(0)
            total_loss += loss.item() * batch_size
            correct += (logits.argmax(dim=1) == labels).sum().item()
            count += batch_size
    return total_loss / count, correct / count


def save_checkpoint(path, model, extra):
    path.parent.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": model.state_dict(), **extra}, path)


def load_checkpoint(path=CHECKPOINT_PATH, device="cpu"):
    checkpoint = torch.load(path, map_location=device, weights_only=True)
    model = BaselineCNN(CNNConfig.from_dict(checkpoint["model_config"]))
    model.load_state_dict(checkpoint["state_dict"])
    model.to(device).eval()
    return model, checkpoint


def save_history(history):
    HISTORY_PATH.parent.mkdir(parents=True, exist_ok=True)
    with HISTORY_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(history[0].keys()))
        writer.writeheader()
        writer.writerows(history)


def save_curves(history):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    epochs = [row["epoch"] for row in history]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4))
    axes[0].plot(epochs, [r["train_loss"] for r in history], label="Train")
    axes[0].plot(epochs, [r["validation_loss"] for r in history], label="Validation")
    axes[0].set_title("Loss")
    axes[1].plot(epochs, [r["train_accuracy"] for r in history], label="Train")
    axes[1].plot(epochs, [r["validation_accuracy"] for r in history], label="Validation")
    axes[1].set_title("Accuracy")
    for axis in axes:
        axis.set_xlabel("Epoch")
        axis.legend()
        axis.grid(alpha=0.3)
    CURVES_PATH.parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(CURVES_PATH, dpi=150)
    plt.close(fig)


def fit(cfg=None):
    cfg = cfg or load_training_config()
    create_project_directories()
    set_seed(cfg["seed"])
    device = get_device()
    project = load_project_config()
    train_loader, val_loader, mean, std = build_loaders(cfg)

    model_config = cnn_config_from_project(
        conv_channels=tuple(cfg["model"]["conv_channels"]),
        hidden_dim=cfg["model"]["hidden_dim"],
        dropout=cfg["model"]["dropout"],
    )
    model = BaselineCNN(model_config).to(device)
    criterion = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=cfg["learning_rate"], weight_decay=cfg["weight_decay"]
    )
    max_batches = cfg.get("max_batches_per_epoch")

    print(f"Device: {device} | torch {torch.__version__} | python {platform.python_version()}")
    history = []
    best = {"validation_loss": float("inf"), "validation_accuracy": 0.0, "epoch": 0}
    best_state = None
    bad_epochs = 0
    started = time.time()

    for epoch in range(1, cfg["max_epochs"] + 1):
        train_loss, train_acc = run_epoch(
            model, train_loader, criterion, device, optimizer, max_batches
        )
        val_loss, val_acc = run_epoch(
            model, val_loader, criterion, device, None, max_batches
        )
        history.append(
            {
                "epoch": epoch,
                "train_loss": train_loss,
                "validation_loss": val_loss,
                "train_accuracy": train_acc,
                "validation_accuracy": val_acc,
            }
        )

        if val_loss < best["validation_loss"]:
            best = {
                "validation_loss": val_loss,
                "validation_accuracy": val_acc,
                "epoch": epoch,
            }
            best_state = copy.deepcopy(model.state_dict())
            bad_epochs = 0
            save_checkpoint(
                CHECKPOINT_PATH,
                model,
                {
                    "model_config": model_config.to_dict(),
                    "class_names": project["classes"],
                    "bands": project["bands"],
                    "mean": [float(v) for v in mean],
                    "std": [float(v) for v in std],
                    "seed": cfg["seed"],
                    "training_config": cfg,
                    "best_epoch": epoch,
                    "best_validation_loss": val_loss,
                    "best_validation_accuracy": val_acc,
                },
            )
            marker = "  * best"
        else:
            bad_epochs += 1
            marker = ""

        print(
            f"Epoch {epoch:02d}/{cfg['max_epochs']} | "
            f"train loss {train_loss:.4f} acc {train_acc:.4f} | "
            f"val loss {val_loss:.4f} acc {val_acc:.4f} | "
            f"early-stop {bad_epochs}/{cfg['patience']}{marker}"
        )
        if bad_epochs >= cfg["patience"]:
            print("Early stopping triggered.")
            break

    if best_state is not None:
        model.load_state_dict(best_state)

    elapsed = time.time() - started
    save_history(history)
    save_curves(history)
    summary = {
        "config": cfg,
        "device": str(device),
        "torch_version": torch.__version__,
        "python_version": platform.python_version(),
        "training_seconds": round(elapsed, 1),
        "epochs_run": len(history),
        "best": best,
        "checkpoint": str(CHECKPOINT_PATH.relative_to(PROJECT_ROOT)),
    }
    SUMMARY_PATH.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Done in {elapsed / 60:.1f} min | best epoch {best['epoch']} | {best}")
    return model, history, summary