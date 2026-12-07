"""Unified multispectral GeoTIFF inference pipeline for Sentinel-2 land-cover classification."""

from __future__ import annotations

import base64
import csv
import io
import json
import os
import time
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from PIL import Image
from rasterio.errors import RasterioIOError
from rasterio.io import MemoryFile
import torch

from ..config import MODELS_DIR, PROJECT_ROOT, SPLIT_DIR, TABLES_DIR
from ..data.pipeline import load_project_config
from ..models.cnn import BaselineCNN, CNNConfig
from ..models.residual_cnn import build_residual_model


ALLOWED_EXTENSIONS = {".tif", ".tiff"}
SELECTION_SUMMARY_PATH = TABLES_DIR / "phase4_selection_summary.json"
SPECTRAL_MEANS_PATH = TABLES_DIR / "spectral_band_means.csv"
DEFAULT_CHECKPOINT_ENV = "LANDCOVER_CHECKPOINT"

# Central wavelengths (nm) for the 13 Sentinel-2 MSI bands in EuroSAT-MS order
SENTINEL2_BAND_INFO: dict[str, dict[str, Any]] = {
    "B1": {"name": "Coastal Aerosol", "wavelength_nm": 443},
    "B2": {"name": "Blue", "wavelength_nm": 490},
    "B3": {"name": "Green", "wavelength_nm": 560},
    "B4": {"name": "Red", "wavelength_nm": 665},
    "B5": {"name": "Vegetation Red Edge 1", "wavelength_nm": 705},
    "B6": {"name": "Vegetation Red Edge 2", "wavelength_nm": 740},
    "B7": {"name": "Vegetation Red Edge 3", "wavelength_nm": 783},
    "B8": {"name": "NIR", "wavelength_nm": 842},
    "B8A": {"name": "Narrow NIR", "wavelength_nm": 865},
    "B9": {"name": "Water Vapour", "wavelength_nm": 945},
    "B10": {"name": "SWIR Cirrus", "wavelength_nm": 1375},
    "B11": {"name": "SWIR 1", "wavelength_nm": 1610},
    "B12": {"name": "SWIR 2", "wavelength_nm": 2190},
}


class InputValidationError(ValueError):
    """Raised when an uploaded or local image fails multispectral validation."""


class CheckpointNotFoundError(FileNotFoundError):
    """Raised when no trained model checkpoint can be found."""


def resolve_checkpoint_path(checkpoint_path: str | Path | None = None) -> Path:
    """Resolve the model checkpoint path from explicit arg, env var, or project defaults."""
    candidates: list[Path] = []

    if checkpoint_path is not None:
        explicit = Path(checkpoint_path)
        candidates.append(explicit if explicit.is_absolute() else PROJECT_ROOT / explicit)

    env_path = os.environ.get(DEFAULT_CHECKPOINT_ENV)
    if env_path:
        env_candidate = Path(env_path)
        candidates.append(
            env_candidate if env_candidate.is_absolute() else PROJECT_ROOT / env_candidate
        )

    if SELECTION_SUMMARY_PATH.is_file():
        try:
            summary = json.loads(SELECTION_SUMMARY_PATH.read_text(encoding="utf-8"))
            selected_rel = summary.get("best_experiment", {}).get("checkpoint")
            if selected_rel:
                candidates.append(PROJECT_ROOT / str(selected_rel).replace("\\", "/"))
        except (json.JSONDecodeError, OSError):
            pass

    candidates.extend(
        [
            MODELS_DIR / "phase4_best_model.pt",
            MODELS_DIR / "phase4" / "baseline_no_augmentation_best.pt",
            MODELS_DIR / "baseline_cnn_best.pt",
        ]
    )

    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()

    searched = ", ".join(str(path) for path in candidates)
    raise CheckpointNotFoundError(
        "No model checkpoint found. Place the selected Phase 4/5 checkpoint at "
        "'models/phase4/baseline_no_augmentation_best.pt' (or set LANDCOVER_CHECKPOINT). "
        f"Searched: {searched}"
    )


def validate_filename_extension(filename: str | None) -> None:
    """Reject non-TIFF filenames before attempting to decode."""
    if not filename:
        return
    suffix = Path(filename).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        allowed = ", ".join(sorted(ALLOWED_EXTENSIONS))
        raise InputValidationError(
            f"Unsupported file format '{suffix or 'unknown'}'. "
            f"Please upload a multispectral GeoTIFF file ({allowed})."
        )


def _validate_image_array(image: np.ndarray, project_config: dict[str, Any]) -> np.ndarray:
    expected_channels, expected_h, expected_w = tuple(project_config["image_shape"])
    if image.ndim != 3:
        raise InputValidationError(
            f"Expected a 3D multispectral array (bands, height, width), received shape {image.shape}."
        )
    bands, height, width = image.shape
    if bands != expected_channels:
        raise InputValidationError(
            f"Invalid band count: expected {expected_channels} Sentinel-2 bands "
            f"({', '.join(project_config['bands'])}), received {bands}."
        )
    if (height, width) != (expected_h, expected_w):
        raise InputValidationError(
            f"Invalid image dimensions: expected {expected_h}x{expected_w} pixels, "
            f"received {height}x{width}."
        )
    array = image.astype(np.float32, copy=False)
    if not np.isfinite(array).all():
        raise InputValidationError(
            "Image contains non-finite pixel values (NaN or Inf) and cannot be classified."
        )
    return array


def load_multispectral_tif(
    source: str | Path | bytes,
    filename: str | None = None,
    project_config: dict[str, Any] | None = None,
) -> np.ndarray:
    """Load and validate a 13-band 64x64 EuroSAT-MS GeoTIFF from a file path or raw bytes."""
    config = project_config or load_project_config()

    if isinstance(source, (str, Path)):
        path = Path(source)
        validate_filename_extension(filename or path.name)
        if not path.is_file():
            raise InputValidationError(f"Input file not found: {path}")
        try:
            with rasterio.open(path) as dataset:
                raw = dataset.read()
        except RasterioIOError as exc:
            raise InputValidationError(
                f"Could not read '{path.name}' as a valid GeoTIFF image."
            ) from exc
        return _validate_image_array(raw, config)

    if isinstance(source, (bytes, bytearray)):
        validate_filename_extension(filename)
        if not source:
            raise InputValidationError("Uploaded file is empty.")
        try:
            with MemoryFile(bytes(source)) as memfile:
                with memfile.open() as dataset:
                    raw = dataset.read()
        except RasterioIOError as exc:
            raise InputValidationError(
                "Uploaded file is not a readable GeoTIFF image."
            ) from exc
        return _validate_image_array(raw, config)

    raise InputValidationError("Unsupported input source; expected a file path or bytes.")


def compute_ndvi_map(image: np.ndarray, bands: list[str]) -> np.ndarray | None:
    """Compute per-pixel NDVI using Sentinel-2 NIR (B8) and Red (B4) bands."""
    if "B8" not in bands or "B4" not in bands:
        return None
    nir = image[bands.index("B8")].astype(np.float64)
    red = image[bands.index("B4")].astype(np.float64)
    denom = nir + red
    ndvi = np.where(np.abs(denom) > 1e-6, (nir - red) / (denom + 1e-6), 0.0)
    return np.clip(ndvi, -1.0, 1.0).astype(np.float32)


def compute_ndvi_mean(image: np.ndarray, bands: list[str]) -> float | None:
    """Compute mean NDVI using Sentinel-2 NIR (B8) and Red (B4) bands."""
    ndvi = compute_ndvi_map(image, bands)
    return float(ndvi.mean()) if ndvi is not None else None


def compute_ndwi_mean(image: np.ndarray, bands: list[str]) -> float | None:
    """Compute mean NDWI (McFeeters) using Green (B3) and NIR (B8) bands."""
    if "B3" not in bands or "B8" not in bands:
        return None
    green = image[bands.index("B3")].astype(np.float64)
    nir = image[bands.index("B8")].astype(np.float64)
    denom = green + nir
    ndwi = np.where(np.abs(denom) > 1e-6, (green - nir) / (denom + 1e-6), 0.0)
    return float(np.clip(ndwi, -1.0, 1.0).mean())


def compute_spectral_profile(image: np.ndarray, bands: list[str]) -> list[dict[str, Any]]:
    """Return per-band mean and standard deviation reflectance statistics."""
    means = image.mean(axis=(1, 2))
    stds = image.std(axis=(1, 2))
    profile: list[dict[str, Any]] = []
    for idx, band in enumerate(bands):
        meta = SENTINEL2_BAND_INFO.get(band, {"name": band, "wavelength_nm": 0})
        profile.append(
            {
                "band": band,
                "name": meta["name"],
                "wavelength_nm": meta["wavelength_nm"],
                "mean": round(float(means[idx]), 2),
                "std": round(float(stds[idx]), 2),
            }
        )
    return profile


def load_reference_spectral_profiles() -> dict[str, list[float]]:
    """Load real per-class EuroSAT-MS spectral means from Phase 1 EDA table."""
    if not SPECTRAL_MEANS_PATH.is_file():
        return {}
    profiles: dict[str, list[float]] = {}
    with SPECTRAL_MEANS_PATH.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            return {}
        band_cols = [col for col in reader.fieldnames if col != "Label"]
        for row in reader:
            profiles[row["Label"]] = [round(float(row[col]), 2) for col in band_cols]
    return profiles


def _encode_png(rgb_uint8: np.ndarray, output_size: int = 256) -> bytes:
    pil_img = Image.fromarray(rgb_uint8, mode="RGB")
    if output_size and pil_img.size != (output_size, output_size):
        pil_img = pil_img.resize((output_size, output_size), resample=Image.Resampling.NEAREST)
    buffer = io.BytesIO()
    pil_img.save(buffer, format="PNG")
    return buffer.getvalue()


def render_band_composite_png(
    image: np.ndarray,
    bands: list[str],
    triplet: tuple[str, str, str],
    output_size: int = 256,
) -> bytes:
    """Render any 3-band contrast-stretched composite (2nd-98th percentile) as PNG bytes."""
    indices = [bands.index(name) for name in triplet]
    stacked = np.stack([image[i] for i in indices], axis=-1).astype(np.float32)
    stretched = np.zeros_like(stacked, dtype=np.uint8)
    for channel in range(3):
        plane = stacked[:, :, channel]
        lo, hi = np.percentile(plane, (2, 98))
        if hi <= lo:
            lo, hi = float(plane.min()), float(plane.max())
        if hi <= lo:
            norm = np.zeros_like(plane, dtype=np.float32)
        else:
            norm = np.clip((plane - lo) / (hi - lo), 0.0, 1.0)
        stretched[:, :, channel] = np.round(norm * 255.0).astype(np.uint8)
    return _encode_png(stretched, output_size=output_size)


def render_rgb_preview_png(
    image: np.ndarray,
    bands: list[str],
    output_size: int = 256,
) -> bytes:
    """Create a contrast-stretched True Color RGB PNG preview from Sentinel-2 B4/B3/B2."""
    return render_band_composite_png(image, bands, ("B4", "B3", "B2"), output_size=output_size)


def render_ndvi_heatmap_png(
    image: np.ndarray,
    bands: list[str],
    output_size: int = 256,
) -> bytes | None:
    """Render an NDVI scientific color map (-1 water/blue -> 0 soil/amber -> +1 vegetation/emerald)."""
    ndvi = compute_ndvi_map(image, bands)
    if ndvi is None:
        return None
    # Smooth 5-stop scientific ramp mapped from [-0.5, 0.9] -> [0, 1]
    t = np.clip((ndvi + 0.5) / 1.4, 0.0, 1.0)
    stops = np.array([0.0, 0.30, 0.48, 0.72, 1.0], dtype=np.float32)
    colors = np.array(
        [
            [14, 58, 122],   # deep water blue
            [56, 130, 184],  # shallow water / wet urban
            [212, 180, 118], # bare soil / built-up / roads
            [86, 179, 94],   # light vegetation / crop
            [16, 110, 56],   # dense forest canopy
        ],
        dtype=np.float32,
    )
    rgb = np.zeros((*ndvi.shape, 3), dtype=np.uint8)
    for c in range(3):
        rgb[:, :, c] = np.round(np.interp(t, stops, colors[:, c])).astype(np.uint8)
    return _encode_png(rgb, output_size=output_size)


def render_multispectral_previews(
    image: np.ndarray,
    bands: list[str],
    output_size: int = 256,
) -> dict[str, str]:
    """Generate base64 PNG previews for RGB, False-Color NIR, SWIR, and NDVI heatmap."""
    previews: dict[str, str] = {
        "rgb": base64.b64encode(
            render_rgb_preview_png(image, bands, output_size=output_size)
        ).decode("ascii"),
    }
    if all(b in bands for b in ("B8", "B4", "B3")):
        previews["false_color_nir"] = base64.b64encode(
            render_band_composite_png(image, bands, ("B8", "B4", "B3"), output_size=output_size)
        ).decode("ascii")
    if all(b in bands for b in ("B12", "B8A", "B4")):
        previews["swir"] = base64.b64encode(
            render_band_composite_png(image, bands, ("B12", "B8A", "B4"), output_size=output_size)
        ).decode("ascii")
    ndvi_png = render_ndvi_heatmap_png(image, bands, output_size=output_size)
    if ndvi_png is not None:
        previews["ndvi_map"] = base64.b64encode(ndvi_png).decode("ascii")
    return previews


def _load_model_and_metadata(
    checkpoint_path: Path,
    project_config: dict[str, Any],
    device: str = "cpu",
) -> tuple[torch.nn.Module, dict[str, Any], np.ndarray, np.ndarray]:
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=True)
    model_config = dict(checkpoint["model_config"])
    model_kind = model_config.pop("kind", "baseline_cnn")

    if model_kind == "baseline_cnn":
        model = BaselineCNN(CNNConfig.from_dict(model_config))
    elif model_kind == "residual_cnn":
        model = build_residual_model(dropout=model_config["dropout"])
    else:
        raise ValueError(f"Unsupported model kind in checkpoint: {model_kind}")

    model.load_state_dict(checkpoint["state_dict"])
    model.to(device).eval()

    class_names = list(checkpoint.get("class_names", project_config["classes"]))
    bands = list(checkpoint.get("bands", project_config["bands"]))
    if class_names != project_config["classes"]:
        raise ValueError("Checkpoint class order does not match configs/project.json.")
    if bands != project_config["bands"]:
        raise ValueError("Checkpoint band order does not match configs/project.json.")

    if "mean" in checkpoint and "std" in checkpoint:
        mean = np.asarray(checkpoint["mean"], dtype=np.float32)
        std = np.asarray(checkpoint["std"], dtype=np.float32)
    else:
        stats = np.load(SPLIT_DIR / "normalization_stats.npz")
        mean = np.asarray(stats["mean"], dtype=np.float32)
        std = np.asarray(stats["std"], dtype=np.float32)

    expected_channels = int(project_config["image_shape"][0])
    if mean.shape != (expected_channels,) or std.shape != (expected_channels,):
        raise ValueError(
            f"Normalization stats must have shape ({expected_channels},), "
            f"got mean={mean.shape}, std={std.shape}."
        )
    if np.any(std <= 0) or not np.isfinite(mean).all() or not np.isfinite(std).all():
        raise ValueError("Normalization statistics must be finite with positive std.")

    experiment_meta = checkpoint.get("experiment", {})
    param_count = int(sum(p.numel() for p in model.parameters()))
    metadata = {
        "checkpoint_path": str(checkpoint_path),
        "checkpoint_name": checkpoint_path.name,
        "model_kind": model_kind,
        "experiment": (
            experiment_meta.get("name")
            if isinstance(experiment_meta, dict)
            else str(experiment_meta or "baseline")
        ),
        "best_epoch": checkpoint.get("best_epoch"),
        "parameter_count": param_count,
        "class_names": class_names,
        "bands": bands,
    }
    return model, metadata, mean, std


class LandCoverPredictor:
    """Loads a trained EuroSAT-MS checkpoint once and runs validated inference."""

    def __init__(
        self,
        checkpoint_path: str | Path | None = None,
        device: str = "cpu",
    ) -> None:
        self.project_config = load_project_config()
        self.device = device
        self.checkpoint_path = resolve_checkpoint_path(checkpoint_path)
        self.model, self.metadata, mean, std = _load_model_and_metadata(
            self.checkpoint_path,
            self.project_config,
            device=device,
        )
        self.mean = mean[:, None, None]
        self.std = std[:, None, None]
        self.class_names: list[str] = self.metadata["class_names"]
        self.bands: list[str] = self.metadata["bands"]

    def predict_array(
        self,
        image: np.ndarray,
        include_preview: bool = False,
    ) -> dict[str, Any]:
        """Run inference on an already-loaded (13, 64, 64) multispectral numpy array."""
        validated = _validate_image_array(image, self.project_config)
        started = time.perf_counter()
        normalized = (validated - self.mean) / self.std
        tensor = torch.from_numpy(
            np.ascontiguousarray(normalized[None, ...], dtype=np.float32)
        ).to(self.device)

        with torch.inference_mode():
            logits = self.model(tensor)
            probs = torch.softmax(logits, dim=1).squeeze(0).cpu().numpy()
        inference_ms = round((time.perf_counter() - started) * 1000.0, 2)

        ranked_indices = np.argsort(-probs)
        top_idx = int(ranked_indices[0])
        scores = [
            {
                "class_name": self.class_names[int(idx)],
                "probability": float(probs[int(idx)]),
            }
            for idx in ranked_indices
        ]

        result: dict[str, Any] = {
            "predicted_class": self.class_names[top_idx],
            "confidence": float(probs[top_idx]),
            "probabilities": scores,
            "probabilities_by_class": {
                name: float(probs[idx]) for idx, name in enumerate(self.class_names)
            },
            "ndvi_mean": compute_ndvi_mean(validated, self.bands),
            "ndwi_mean": compute_ndwi_mean(validated, self.bands),
            "spectral_profile": compute_spectral_profile(validated, self.bands),
            "inference_ms": inference_ms,
            "image_shape": list(validated.shape),
            "model_info": {
                "checkpoint_name": self.metadata["checkpoint_name"],
                "experiment": self.metadata["experiment"],
                "model_kind": self.metadata["model_kind"],
                "best_epoch": self.metadata["best_epoch"],
                "parameter_count": self.metadata["parameter_count"],
            },
        }

        if include_preview:
            previews = render_multispectral_previews(validated, self.bands)
            result["rgb_preview_base64"] = previews["rgb"]
            result["previews"] = previews

        return result

    def predict_file(
        self,
        path: str | Path,
        include_preview: bool = False,
    ) -> dict[str, Any]:
        """Load, validate, and classify a local multispectral GeoTIFF file."""
        image = load_multispectral_tif(Path(path), project_config=self.project_config)
        return self.predict_array(image, include_preview=include_preview)

    def predict_bytes(
        self,
        data: bytes,
        filename: str | None = None,
        include_preview: bool = False,
    ) -> dict[str, Any]:
        """Load, validate, and classify uploaded GeoTIFF bytes."""
        image = load_multispectral_tif(
            data, filename=filename, project_config=self.project_config
        )
        return self.predict_array(image, include_preview=include_preview)
