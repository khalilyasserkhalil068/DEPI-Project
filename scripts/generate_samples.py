"""Generate small synthetic 13-band Sentinel-2 GeoTIFF samples for demo and testing.

Uses the real per-class spectral band means recorded in reports/tables/spectral_band_means.csv
so each sample has realistic Sentinel-2 reflectance profiles and NDVI values.

Usage:
    python scripts/generate_samples.py
    python scripts/generate_samples.py --with-demo-checkpoint
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import rasterio  # noqa: E402
import torch  # noqa: E402

from src.landcover.config import MODELS_DIR, SAMPLES_DIR, SPLIT_DIR, TABLES_DIR  # noqa: E402
from src.landcover.data.pipeline import load_project_config  # noqa: E402
from src.landcover.models.cnn import BaselineCNN, cnn_config_from_project  # noqa: E402


SAMPLE_CLASSES = ("Forest", "SeaLake", "Residential")


def _load_band_means() -> dict[str, np.ndarray]:
    means_path = TABLES_DIR / "spectral_band_means.csv"
    profiles: dict[str, np.ndarray] = {}
    with means_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            label = row["Label"]
            values = [float(row[band]) for band in reader.fieldnames if band != "Label"]
            profiles[label] = np.asarray(values, dtype=np.float32)
    return profiles


def _synthetic_patch(band_means: np.ndarray, seed: int, shape: tuple[int, int, int]) -> np.ndarray:
    rng = np.random.default_rng(seed)
    channels, height, width = shape
    y_grid, x_grid = np.meshgrid(
        np.linspace(0.0, 2.0 * np.pi, height, dtype=np.float32),
        np.linspace(0.0, 2.0 * np.pi, width, dtype=np.float32),
        indexing="ij",
    )
    spatial_wave = 0.08 * np.sin(x_grid * 1.5 + seed) * np.cos(y_grid * 1.5)
    noise = rng.normal(loc=0.0, scale=0.04, size=(channels, height, width)).astype(np.float32)
    base = band_means[:, None, None] * (1.0 + spatial_wave[None, :, :] + noise)
    return np.clip(np.round(base), 0, 65535).astype(np.uint16)


def generate_sample_geotiffs(output_dir: Path = SAMPLES_DIR) -> list[Path]:
    """Write synthetic 13-band uint16 64x64 GeoTIFFs into data/samples/."""
    project = load_project_config()
    shape = tuple(int(dim) for dim in project["image_shape"])
    profiles = _load_band_means()
    output_dir.mkdir(parents=True, exist_ok=True)

    created: list[Path] = []
    for idx, class_name in enumerate(SAMPLE_CLASSES):
        band_means = profiles[class_name]
        patch = _synthetic_patch(band_means, seed=100 + idx, shape=shape)
        out_path = output_dir / f"sample_{class_name.lower()}.tif"
        with rasterio.open(
            out_path,
            "w",
            driver="GTiff",
            height=shape[1],
            width=shape[2],
            count=shape[0],
            dtype="uint16",
        ) as dst:
            dst.write(patch)
        created.append(out_path)
    return created


def generate_demo_checkpoint(path: Path | None = None) -> Path:
    """Create a deterministic untrained BaselineCNN checkpoint for local smoke testing."""
    project = load_project_config()
    stats = np.load(SPLIT_DIR / "normalization_stats.npz")
    torch.manual_seed(int(project["random_seed"]))
    config = cnn_config_from_project()
    model = BaselineCNN(config)
    target = path or (MODELS_DIR / "demo_untrained_baseline.pt")
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "state_dict": model.state_dict(),
        "model_config": {"kind": "baseline_cnn", **config.to_dict()},
        "class_names": project["classes"],
        "bands": project["bands"],
        "mean": stats["mean"].tolist(),
        "std": stats["std"].tolist(),
        "best_epoch": 0,
        "experiment": {"name": "demo_untrained_baseline"},
    }
    torch.save(payload, target)
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate EuroSAT-MS sample GeoTIFFs.")
    parser.add_argument(
        "--with-demo-checkpoint",
        action="store_true",
        help="Also create an untrained local demo checkpoint in models/ for smoke testing.",
    )
    args = parser.parse_args()

    files = generate_sample_geotiffs()
    for file_path in files:
        print(f"Created sample: {file_path}")

    if args.with_demo_checkpoint:
        ckpt = generate_demo_checkpoint()
        print(f"Created demo checkpoint: {ckpt}")


if __name__ == "__main__":
    main()
