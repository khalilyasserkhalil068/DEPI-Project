"""Data manifests, normalization, and PyTorch dataset for EuroSAT-MS."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import rasterio
import torch
from sklearn.model_selection import train_test_split
from torch.utils.data import Dataset

from ..config import DATA_DIR, PROJECT_ROOT, SPLIT_DIR


CONFIG_PATH = PROJECT_ROOT / "configs" / "project.json"
MANIFEST_COLUMNS = ("Image_Path", "Label")


def load_project_config():
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def _relative_path(path):
    return Path(path).resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()


def create_split_manifests(data_dir=DATA_DIR, split_dir=SPLIT_DIR):
    """Create deterministic stratified CSV manifests with project-relative paths."""
    config = load_project_config()
    class_names = config["classes"]
    rows = []
    for class_name in class_names:
        class_dir = Path(data_dir) / class_name
        if not class_dir.is_dir():
            raise FileNotFoundError(f"Missing class directory: {class_dir}")
        rows.extend(
            {"Image_Path": _relative_path(path), "Label": class_name}
            for path in sorted(class_dir.glob("*.tif"))
        )
    manifest = pd.DataFrame(rows, columns=MANIFEST_COLUMNS)
    if manifest.empty or manifest["Label"].nunique() != len(class_names):
        raise ValueError("Dataset must contain TIFF images for every configured class.")

    seed = int(config["random_seed"])
    ratios = config["split_ratios"]
    train, remaining = train_test_split(
        manifest,
        test_size=ratios["validation"] + ratios["test"],
        stratify=manifest["Label"],
        random_state=seed,
    )
    validation_fraction = ratios["validation"] / (ratios["validation"] + ratios["test"])
    validation, test = train_test_split(
        remaining,
        train_size=validation_fraction,
        stratify=remaining["Label"],
        random_state=seed,
    )

    output_dir = Path(split_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    splits = {"train": train, "validation": validation, "test": test}
    path_sets = {name: set(frame["Image_Path"]) for name, frame in splits.items()}
    if (
        path_sets["train"] & path_sets["validation"]
        or path_sets["train"] & path_sets["test"]
        or path_sets["validation"] & path_sets["test"]
    ):
        raise RuntimeError("Generated data splits overlap.")
    for name, frame in splits.items():
        frame.loc[:, MANIFEST_COLUMNS].to_csv(output_dir / f"{name}.csv", index=False)
    return splits


def load_manifest(split, split_dir=SPLIT_DIR):
    if split not in {"train", "validation", "test"}:
        raise ValueError("split must be 'train', 'validation', or 'test'.")
    path = Path(split_dir) / f"{split}.csv"
    frame = pd.read_csv(path)
    if tuple(frame.columns) != MANIFEST_COLUMNS:
        raise ValueError(f"Unexpected columns in {path}; expected {MANIFEST_COLUMNS}.")
    config = load_project_config()
    unknown_labels = set(frame["Label"]) - set(config["classes"])
    if unknown_labels:
        raise ValueError(f"Unknown labels in {path}: {sorted(unknown_labels)}")
    resolved = [((PROJECT_ROOT / path_value).resolve()) for path_value in frame["Image_Path"]]
    if not all(path.is_file() for path in resolved):
        missing = next(path for path in resolved if not path.is_file())
        raise FileNotFoundError(f"Manifest image does not exist: {missing}")
    frame = frame.copy()
    frame["Image_Path"] = [str(path) for path in resolved]
    return frame


def compute_normalization_stats(output_path=None):
    """Calculate per-band population mean/std over training pixels only."""
    config = load_project_config()
    frame = load_manifest("train")
    expected_shape = tuple(config["image_shape"])
    channel_sum = np.zeros(expected_shape[0], dtype=np.float64)
    channel_square_sum = np.zeros(expected_shape[0], dtype=np.float64)
    pixel_count = 0
    for image_path in frame["Image_Path"]:
        with rasterio.open(image_path) as source:
            image = source.read()
        if image.shape != expected_shape:
            raise ValueError(f"Expected {expected_shape} at {image_path}, found {image.shape}.")
        if not np.isfinite(image).all():
            raise ValueError(f"Non-finite pixel values found in {image_path}.")
        values = image.astype(np.float64)
        channel_sum += values.sum(axis=(1, 2))
        channel_square_sum += np.square(values).sum(axis=(1, 2))
        pixel_count += values.shape[1] * values.shape[2]
    mean = channel_sum / pixel_count
    variance = np.maximum(channel_square_sum / pixel_count - np.square(mean), 0.0)
    std = np.sqrt(variance)
    std[std == 0] = 1.0
    stats = {"mean": mean.astype(np.float32), "std": std.astype(np.float32)}
    if output_path is None:
        output_path = Path(SPLIT_DIR) / "normalization_stats.npz"
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez(output_path, **stats)
    metadata_path = output_path.with_suffix(".json")
    metadata_path.write_text(
        json.dumps({"bands": config["bands"], "statistics_source": "train", "mean": stats["mean"].tolist(), "std": stats["std"].tolist()}, indent=2),
        encoding="utf-8",
    )
    return stats


class EuroSATMSDataset(Dataset):
    """Load validated multispectral patches and optionally augment training data."""

    def __init__(self, manifest, mean, std, training=False, augment=True):
        self.manifest = manifest.reset_index(drop=True).copy()
        self.config = load_project_config()
        self.mean = np.asarray(mean, dtype=np.float32)[:, None, None]
        self.std = np.asarray(std, dtype=np.float32)[:, None, None]
        expected_channels = self.config["image_shape"][0]
        if self.mean.shape != (expected_channels, 1, 1) or self.std.shape != self.mean.shape:
            raise ValueError(f"Normalization stats must contain {expected_channels} bands.")
        if np.any(self.std <= 0) or not np.isfinite(self.mean).all() or not np.isfinite(self.std).all():
            raise ValueError("Normalization statistics must be finite with positive standard deviations.")
        self.training = training
        self.augment = augment and training
        self.class_to_idx = {name: index for index, name in enumerate(self.config["classes"])}

    def __len__(self):
        return len(self.manifest)

    def __getitem__(self, index):
        row = self.manifest.iloc[index]
        with rasterio.open(row["Image_Path"]) as source:
            image = source.read().astype(np.float32)
        if image.shape != tuple(self.config["image_shape"]):
            raise ValueError(f"Unexpected image shape at {row['Image_Path']}: {image.shape}")
        if not np.isfinite(image).all():
            raise ValueError(f"Non-finite pixel values at {row['Image_Path']}")
        image = (image - self.mean) / self.std
        if self.augment:
            if torch.rand(()) < 0.5:
                image = np.flip(image, axis=2)
            if torch.rand(()) < 0.5:
                image = np.flip(image, axis=1)
            image = np.rot90(image, int(torch.randint(0, 4, ()).item()), axes=(1, 2))
        image_tensor = torch.from_numpy(np.ascontiguousarray(image, dtype=np.float32))
        label_tensor = torch.tensor(self.class_to_idx[row["Label"]], dtype=torch.long)
        return image_tensor, label_tensor


def prepare_data_pipeline():
    """Generate manifests and train-only normalization artifacts."""
    splits = create_split_manifests()
    stats = compute_normalization_stats()
    return splits, stats
