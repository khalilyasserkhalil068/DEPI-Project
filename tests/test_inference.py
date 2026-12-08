"""Unit tests for the Phase 6 multispectral inference pipeline."""

from __future__ import annotations

import base64
from pathlib import Path

import numpy as np
import pytest
import rasterio
import torch

from src.landcover.data.pipeline import load_project_config
from src.landcover.inference import (
    CheckpointNotFoundError,
    InputValidationError,
    LandCoverPredictor,
    load_multispectral_tif,
)
from src.landcover.models.cnn import BaselineCNN, cnn_config_from_project


def _write_tif(path: Path, array: np.ndarray) -> Path:
    bands, height, width = array.shape
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        height=height,
        width=width,
        count=bands,
        dtype=str(array.dtype),
    ) as dst:
        dst.write(array)
    return path


def _make_checkpoint(path: Path) -> Path:
    project = load_project_config()
    torch.manual_seed(42)
    config = cnn_config_from_project()
    model = BaselineCNN(config)
    payload = {
        "state_dict": model.state_dict(),
        "model_config": {"kind": "baseline_cnn", **config.to_dict()},
        "class_names": project["classes"],
        "bands": project["bands"],
        "mean": [1000.0] * 13,
        "std": [250.0] * 13,
        "best_epoch": 1,
        "experiment": {"name": "unit_test_baseline"},
    }
    torch.save(payload, path)
    return path


def test_predict_file_valid_geotiff(tmp_path: Path) -> None:
    ckpt_path = _make_checkpoint(tmp_path / "model.pt")
    rng = np.random.default_rng(7)
    patch = rng.integers(200, 3000, size=(13, 64, 64), dtype=np.uint16)
    tif_path = _write_tif(tmp_path / "valid.tif", patch)

    predictor = LandCoverPredictor(checkpoint_path=ckpt_path)
    result = predictor.predict_file(tif_path, include_preview=True)

    project = load_project_config()
    assert result["predicted_class"] in project["classes"]
    assert 0.0 < result["confidence"] <= 1.0
    assert len(result["probabilities"]) == len(project["classes"])
    total_prob = sum(item["probability"] for item in result["probabilities"])
    assert np.isclose(total_prob, 1.0, atol=1e-5)
    assert result["image_shape"] == [13, 64, 64]
    assert -1.0 <= result["ndvi_mean"] <= 1.0
    assert -1.0 <= result["ndwi_mean"] <= 1.0
    assert result["inference_ms"] >= 0.0
    assert len(result["spectral_profile"]) == 13
    assert result["spectral_profile"][0]["band"] == "B1"

    png_bytes = base64.b64decode(result["rgb_preview_base64"])
    assert png_bytes.startswith(b"\x89PNG\r\n\x1a\n")
    for mode in ("rgb", "false_color_nir", "swir", "ndvi_map"):
        mode_png = base64.b64decode(result["previews"][mode])
        assert mode_png.startswith(b"\x89PNG\r\n\x1a\n")


def test_rejects_unsupported_extension(tmp_path: Path) -> None:
    fake_jpg = tmp_path / "photo.jpg"
    fake_jpg.write_bytes(b"not a geotiff")
    with pytest.raises(InputValidationError, match="Unsupported file format"):
        load_multispectral_tif(fake_jpg)


def test_rejects_wrong_band_count(tmp_path: Path) -> None:
    rgb_only = np.zeros((3, 64, 64), dtype=np.uint16)
    tif_path = _write_tif(tmp_path / "rgb_only.tif", rgb_only)
    with pytest.raises(InputValidationError, match="Invalid band count"):
        load_multispectral_tif(tif_path)


def test_rejects_wrong_dimensions(tmp_path: Path) -> None:
    small_patch = np.zeros((13, 32, 32), dtype=np.uint16)
    tif_path = _write_tif(tmp_path / "small.tif", small_patch)
    with pytest.raises(InputValidationError, match="Invalid image dimensions"):
        load_multispectral_tif(tif_path)


def test_rejects_non_finite_values(tmp_path: Path) -> None:
    nan_patch = np.ones((13, 64, 64), dtype=np.float32)
    nan_patch[0, 5, 5] = np.nan
    tif_path = _write_tif(tmp_path / "nan_patch.tif", nan_patch)
    with pytest.raises(InputValidationError, match="non-finite"):
        load_multispectral_tif(tif_path)


def test_missing_checkpoint_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("LANDCOVER_CHECKPOINT", raising=False)
    monkeypatch.setattr(
        "src.landcover.inference.predictor.SELECTION_SUMMARY_PATH",
        tmp_path / "missing_summary.json",
    )
    monkeypatch.setattr("src.landcover.inference.predictor.MODELS_DIR", tmp_path / "models")
    with pytest.raises(CheckpointNotFoundError):
        LandCoverPredictor(checkpoint_path=tmp_path / "does_not_exist.pt")
