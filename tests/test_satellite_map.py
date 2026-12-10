"""Unit and API tests for the live Sentinel-2 Satellite Map & Area Grid Scan endpoints."""

from __future__ import annotations

import base64
from pathlib import Path

import numpy as np
import torch
from fastapi.testclient import TestClient

from src.landcover.api import create_app
from src.landcover.data.pipeline import load_project_config
from src.landcover.inference import LandCoverPredictor, load_multispectral_tif
from src.landcover.models.cnn import BaselineCNN, cnn_config_from_project
from src.landcover.satellite import (
    NoSceneFoundError,
    SatelliteFetchError,
    SatelliteGridResult,
    SatellitePatchResult,
    apply_boa_to_toa_calibration,
)
from src.landcover.satellite.stac_fetcher import SatelliteGridCell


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
        "experiment": {"name": "map_test_baseline"},
    }
    torch.save(payload, path)
    return path


def _fake_patch_fetcher(lat: float, lon: float, **_kwargs) -> SatellitePatchResult:
    rng = np.random.default_rng(17)
    raw_boa = rng.integers(150, 2600, size=(13, 64, 64)).astype(np.float32)
    raw_boa[9] = 12.1
    cal = apply_boa_to_toa_calibration(raw_boa)
    return SatellitePatchResult(
        calibrated_toa=cal,
        raw_boa=raw_boa,
        bounds=[[lat - 0.003, lon - 0.004], [lat + 0.003, lon + 0.004]],
        center=[lat, lon],
        crs_epsg="EPSG:32631",
        utm_bounds=(345000.0, 5424000.0, 345640.0, 5424640.0),
        scene_meta={
            "scene_id": "S2B_TEST_20250811_0_L2A",
            "acquired_at": "2025-08-11",
            "cloud_cover": 0.4,
            "platform": "SENTINEL-2B",
            "mgrs_tile": "31UDS",
            "crs": "EPSG:32631",
            "source": "AWS Earth Search (Sentinel-2 L2A COG)",
            "calibration_mode": "BOA (L2A) -> TOA (L1C) radiative transfer",
            "fetch_seconds": 1.25,
            "in_europe_domain": True,
            "domain_note": None,
        },
    )


def _fake_grid_fetcher(lat: float, lon: float, grid_size: int = 3, **_kwargs) -> SatelliteGridResult:
    rng = np.random.default_rng(99)
    full_boa = rng.integers(150, 2600, size=(13, 64 * grid_size, 64 * grid_size)).astype(np.float32)
    full_boa[9] = 12.1
    cells: list[SatelliteGridCell] = []
    for r in range(grid_size):
        for c in range(grid_size):
            raw_cell = full_boa[:, r * 64 : (r + 1) * 64, c * 64 : (c + 1) * 64].copy()
            cells.append(
                SatelliteGridCell(
                    row=r,
                    col=c,
                    calibrated_toa=apply_boa_to_toa_calibration(raw_cell),
                    raw_boa=raw_cell,
                    bounds=[
                        [lat - 0.002 * (r + 1), lon + 0.002 * c],
                        [lat - 0.002 * r, lon + 0.002 * (c + 1)],
                    ],
                    center=[lat - 0.002 * (r + 0.5), lon + 0.002 * (c + 0.5)],
                )
            )
    return SatelliteGridResult(
        grid_size=grid_size,
        bounds=[[lat - 0.002 * grid_size, lon], [lat, lon + 0.002 * grid_size]],
        center=[lat, lon],
        full_raw_boa=full_boa,
        cells=cells,
        scene_meta={
            "scene_id": "S2A_GRID_20250812_0_L2A",
            "acquired_at": "2025-08-12",
            "cloud_cover": 1.2,
            "platform": "SENTINEL-2A",
            "mgrs_tile": "31UDS",
            "crs": "EPSG:32631",
            "source": "AWS Earth Search (Sentinel-2 L2A COG)",
            "calibration_mode": "BOA (L2A) -> TOA (L1C) radiative transfer",
            "fetch_seconds": 2.1,
            "in_europe_domain": True,
            "domain_note": None,
        },
    )


def test_boa_to_toa_calibration_physics() -> None:
    boa = np.full((13, 64, 64), 1000.0, dtype=np.float32)
    boa[9] = 12.1
    toa = apply_boa_to_toa_calibration(boa)
    assert toa.shape == (13, 64, 64)
    assert toa.dtype == np.float32
    # B01 gains Rayleigh path radiance, while B09 is attenuated by H2O transmittance (~0.26)
    assert float(toa[0].mean()) > float(boa[0].mean())
    assert float(toa[8].mean()) < float(boa[8].mean()) * 0.4
    assert np.isclose(float(toa[9].mean()), 12.1, atol=1e-3)


def test_satellite_presets_and_single_map_prediction(tmp_path: Path) -> None:
    ckpt = _make_checkpoint(tmp_path / "model.pt")
    client = TestClient(create_app(checkpoint_path=ckpt, patch_fetcher=_fake_patch_fetcher))

    presets_resp = client.get("/satellite/presets")
    assert presets_resp.status_code == 200
    presets = presets_resp.json()
    assert len(presets["presets"]) >= 5
    assert len(presets["class_colors"]) == 10

    resp = client.post("/predict/map", json={"lat": 48.9584, "lon": 0.8936, "include_preview": True})
    assert resp.status_code == 200
    body = resp.json()
    assert body["predicted_class"] in presets["class_colors"]
    assert 0.0 < body["confidence"] <= 1.0
    assert set(body["previews"].keys()) == {"rgb", "false_color_nir", "swir", "ndvi_map"}
    assert base64.b64decode(body["rgb_preview_base64"]).startswith(b"\x89PNG\r\n\x1a\n")
    assert body["satellite"]["scene_id"] == "S2B_TEST_20250811_0_L2A"
    assert len(body["satellite"]["bounds"]) == 2


def test_satellite_grid_scan_endpoint(tmp_path: Path) -> None:
    ckpt = _make_checkpoint(tmp_path / "model.pt")
    client = TestClient(create_app(checkpoint_path=ckpt, grid_fetcher=_fake_grid_fetcher))

    resp = client.post("/predict/map/grid", json={"lat": 48.95, "lon": 0.89, "grid_size": 2})
    assert resp.status_code == 200
    body = resp.json()
    assert body["grid_size"] == 2
    assert body["total_cells"] == 4
    assert len(body["cells"]) == 4
    assert sum(item["count"] for item in body["class_summary"]) == 4
    assert np.isclose(sum(item["share"] for item in body["class_summary"]), 1.0, atol=1e-3)
    assert base64.b64decode(body["grid_rgb_preview_base64"]).startswith(b"\x89PNG\r\n\x1a\n")


def test_satellite_download_patch_geotiff_roundtrip(tmp_path: Path) -> None:
    ckpt = _make_checkpoint(tmp_path / "model.pt")

    def fake_geotiff(lat: float, lon: float, **_kwargs):
        import rasterio
        from rasterio.io import MemoryFile

        arr = np.full((13, 64, 64), 1200, dtype=np.uint16)
        with MemoryFile() as mem:
            with mem.open(driver="GTiff", height=64, width=64, count=13, dtype="uint16") as dst:
                dst.write(arr)
            return mem.read(), {"acquired_at": "2025-08-11"}

    client = TestClient(create_app(checkpoint_path=ckpt, geotiff_fetcher=fake_geotiff))
    resp = client.get("/satellite/download-patch?lat=48.9584&lon=0.8936")
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "image/tiff"
    loaded = load_multispectral_tif(resp.content, filename="patch.tif")
    assert loaded.shape == (13, 64, 64)
    # Confirm downloaded GeoTIFF is directly classifiable by LandCoverPredictor
    pred = LandCoverPredictor(checkpoint_path=ckpt).predict_bytes(resp.content, filename="patch.tif")
    assert 0.0 < pred["confidence"] <= 1.0


def test_satellite_map_error_mapping(tmp_path: Path) -> None:
    ckpt = _make_checkpoint(tmp_path / "model.pt")

    def raise_no_scene(**_kwargs):
        raise NoSceneFoundError("No cloud-free scene found.")

    def raise_upstream(**_kwargs):
        raise SatelliteFetchError("STAC timeout")

    c404 = TestClient(create_app(checkpoint_path=ckpt, patch_fetcher=raise_no_scene))
    assert c404.post("/predict/map", json={"lat": 0.0, "lon": 0.0}).status_code == 404

    c502 = TestClient(create_app(checkpoint_path=ckpt, patch_fetcher=raise_upstream))
    assert c502.post("/predict/map", json={"lat": 0.0, "lon": 0.0}).status_code == 502

    # Out-of-range latitude rejected with 422 by Pydantic validation
    assert c404.post("/predict/map", json={"lat": 95.0, "lon": 0.0}).status_code == 422


def test_offline_assets_and_figure_guard(tmp_path: Path) -> None:
    ckpt = _make_checkpoint(tmp_path / "model.pt")
    client = TestClient(create_app(checkpoint_path=ckpt))

    cobe_resp = client.get("/assets/cobe.esm.js")
    assert cobe_resp.status_code == 200
    assert "javascript" in cobe_resp.headers["content-type"]

    fig_resp = client.get("/assets/figures/phase5_confusion_matrix.png")
    assert fig_resp.status_code == 200
    assert fig_resp.content.startswith(b"\x89PNG\r\n\x1a\n")

    # Strict allowlist blocks arbitrary paths
    assert client.get("/assets/figures/..%2F..%2FREADME.md").status_code == 404
    assert client.get("/assets/figures/unknown.png").status_code == 404
