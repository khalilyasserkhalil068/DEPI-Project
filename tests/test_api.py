"""API integration tests for the Phase 6 FastAPI web service."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import rasterio
import torch
from fastapi.testclient import TestClient

from src.landcover.api import create_app
from src.landcover.data.pipeline import load_project_config
from src.landcover.inference import LandCoverPredictor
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
        "experiment": {"name": "api_test_baseline"},
    }
    torch.save(payload, path)
    return path


def test_api_health_metadata_and_ui(tmp_path: Path) -> None:
    ckpt_path = _make_checkpoint(tmp_path / "model.pt")
    client = TestClient(create_app(checkpoint_path=ckpt_path))

    ui_resp = client.get("/")
    assert ui_resp.status_code == 200
    assert "Sentinel-2 Land-Cover Classification" in ui_resp.text

    health_resp = client.get("/health")
    assert health_resp.status_code == 200
    health = health_resp.json()
    assert health["status"] == "ok"
    assert health["model_loaded"] is True

    meta_resp = client.get("/metadata")
    assert meta_resp.status_code == 200
    meta = meta_resp.json()
    assert len(meta["classes"]) == 10
    assert len(meta["bands"]) == 13
    assert meta["image_shape"] == [13, 64, 64]
    assert len(meta["phase4_experiments"]) == 3
    assert len(meta["phase5_per_class"]) == 10
    assert len(meta["reference_spectral_profiles"]) == 10


def test_api_prediction_matches_direct_inference(tmp_path: Path) -> None:
    ckpt_path = _make_checkpoint(tmp_path / "model.pt")
    rng = np.random.default_rng(123)
    patch = rng.integers(300, 2800, size=(13, 64, 64), dtype=np.uint16)
    tif_path = _write_tif(tmp_path / "sample.tif", patch)

    direct = LandCoverPredictor(checkpoint_path=ckpt_path).predict_file(
        tif_path, include_preview=True
    )
    client = TestClient(create_app(checkpoint_path=ckpt_path))
    with tif_path.open("rb") as handle:
        resp = client.post(
            "/predict?include_preview=true",
            files={"file": ("sample.tif", handle, "image/tiff")},
        )

    assert resp.status_code == 200
    api_result = resp.json()
    assert api_result["predicted_class"] == direct["predicted_class"]
    assert np.isclose(api_result["confidence"], direct["confidence"], atol=1e-6)
    assert api_result["probabilities_by_class"] == direct["probabilities_by_class"]
    assert api_result["rgb_preview_base64"] == direct["rgb_preview_base64"]
    assert api_result["previews"] == direct["previews"]
    assert api_result["spectral_profile"] == direct["spectral_profile"]


def test_api_sample_endpoint_and_traversal_guard(tmp_path: Path) -> None:
    ckpt_path = _make_checkpoint(tmp_path / "model.pt")
    client = TestClient(create_app(checkpoint_path=ckpt_path))

    ok = client.post("/predict/sample/sample_forest.tif?include_preview=true")
    assert ok.status_code == 200
    payload = ok.json()
    assert payload["image_shape"] == [13, 64, 64]
    assert set(payload["previews"].keys()) == {"rgb", "false_color_nir", "swir", "ndvi_map"}

    bad = client.post("/predict/sample/..%5Cconfig.py")
    assert bad.status_code in (400, 404)


def test_api_rejects_invalid_uploads(tmp_path: Path) -> None:
    ckpt_path = _make_checkpoint(tmp_path / "model.pt")
    client = TestClient(create_app(checkpoint_path=ckpt_path))

    # Unsupported file extension
    bad_ext = client.post(
        "/predict",
        files={"file": ("photo.png", b"fake png bytes", "image/png")},
    )
    assert bad_ext.status_code == 400
    assert "Unsupported file format" in bad_ext.json()["detail"]

    # Wrong band count (3 instead of 13)
    bad_tif = _write_tif(tmp_path / "rgb.tif", np.zeros((3, 64, 64), dtype=np.uint16))
    with bad_tif.open("rb") as handle:
        bad_bands = client.post(
            "/predict",
            files={"file": ("rgb.tif", handle, "image/tiff")},
        )
    assert bad_bands.status_code == 400
    assert "Invalid band count" in bad_bands.json()["detail"]


def test_api_degraded_when_checkpoint_missing(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.delenv("LANDCOVER_CHECKPOINT", raising=False)
    monkeypatch.setattr(
        "src.landcover.inference.predictor.SELECTION_SUMMARY_PATH",
        tmp_path / "missing_summary.json",
    )
    monkeypatch.setattr("src.landcover.inference.predictor.MODELS_DIR", tmp_path / "models")
    client = TestClient(create_app(checkpoint_path=tmp_path / "missing.pt"))

    health = client.get("/health").json()
    assert health["status"] == "degraded"
    assert health["model_loaded"] is False

    resp = client.post(
        "/predict",
        files={"file": ("sample.tif", b"anything", "image/tiff")},
    )
    assert resp.status_code == 503
    assert "No model checkpoint found" in resp.json()["detail"]
