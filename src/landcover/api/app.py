"""FastAPI application for Sentinel-2 EuroSAT-MS land-cover classification & live satellite map."""

from __future__ import annotations

import base64
import json
import threading
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response
from pydantic import BaseModel, Field

from ..config import FIGURES_DIR, SAMPLES_DIR, TABLES_DIR, load_project_config
from ..inference import (
    SENTINEL2_BAND_INFO,
    CheckpointNotFoundError,
    InputValidationError,
    LandCoverPredictor,
    load_reference_spectral_profiles,
)
from ..inference.predictor import (
    compute_ndvi_mean,
    compute_ndwi_mean,
    render_multispectral_previews,
    render_rgb_preview_png,
)
from ..satellite import (
    CLASS_COLORS,
    MAP_PRESETS,
    NoSceneFoundError,
    SatelliteFetchError,
    fetch_grid_from_coords,
    fetch_patch_from_coords,
    fetch_patch_geotiff_bytes,
)
from ..satellite.stac_fetcher import PATCH_AREA_KM2
from .ui import INDEX_HTML

# Physical channel order inside EuroSAT-MS GeoTIFFs & our live Sentinel-2 stack
_PHYSICAL_BANDS = [
    "B1",
    "B2",
    "B3",
    "B4",
    "B5",
    "B6",
    "B7",
    "B8",
    "B9",
    "B10",
    "B11",
    "B12",
    "B8A",
]


class MapInspectRequest(BaseModel):
    lat: float = Field(..., ge=-82.0, le=82.0, description="Latitude in WGS-84 degrees.")
    lon: float = Field(..., ge=-180.0, le=180.0, description="Longitude in WGS-84 degrees.")
    max_cloud_cover: float = Field(default=15.0, ge=0.0, le=100.0)
    months_back: int = Field(default=18, ge=1, le=60)
    include_preview: bool = Field(default=True)


class MapGridRequest(BaseModel):
    lat: float = Field(..., ge=-82.0, le=82.0, description="Center latitude in WGS-84 degrees.")
    lon: float = Field(..., ge=-180.0, le=180.0, description="Center longitude in WGS-84 degrees.")
    grid_size: int = Field(default=3, ge=2, le=4, description="Grid dimension (2, 3, or 4).")
    max_cloud_cover: float = Field(default=15.0, ge=0.0, le=100.0)
    months_back: int = Field(default=18, ge=1, le=60)


def _list_sample_files() -> list[str]:
    if not SAMPLES_DIR.is_dir():
        return []
    return sorted(
        path.name
        for path in SAMPLES_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in {".tif", ".tiff"}
    )


def _load_json_safe(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _load_phase5_data() -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    data = _load_json_safe(TABLES_DIR / "phase5_test_metrics.json")
    if not data:
        return None, None
    summary = {
        "evaluated_samples": data.get("evaluated_samples"),
        "accuracy": data.get("accuracy"),
        "macro_f1": data.get("macro_average", {}).get("f1"),
        "weighted_f1": data.get("weighted_average", {}).get("f1"),
        "misclassified": data.get("misclassified"),
        "experiment": data.get("checkpoint", {}).get("experiment"),
        "checkpoint_sha256": data.get("checkpoint", {}).get("sha256"),
    }
    return summary, data


def _load_phase4_experiments() -> list[dict[str, Any]]:
    data = _load_json_safe(TABLES_DIR / "phase4_selection_summary.json")
    if not data:
        return []
    experiments = []
    best_name = data.get("best_experiment", {}).get("experiment")
    for exp in data.get("experiments", []):
        experiments.append(
            {
                "experiment": exp.get("experiment"),
                "model": exp.get("model"),
                "augment": exp.get("augment"),
                "parameter_count": exp.get("parameter_count"),
                "best_epoch": exp.get("best_epoch"),
                "validation_loss": exp.get("validation_loss"),
                "validation_accuracy": exp.get("validation_accuracy"),
                "validation_macro_f1": exp.get("validation_macro_f1"),
                "selected": exp.get("experiment") == best_name,
            }
        )
    return experiments


def create_app(
    checkpoint_path: str | Path | None = None,
    predictor: LandCoverPredictor | None = None,
    patch_fetcher=None,
    grid_fetcher=None,
    geotiff_fetcher=None,
) -> FastAPI:
    """Create the FastAPI app with optional injected predictor or satellite fetchers."""
    app = FastAPI(
        title="Sentinel-2 Land-Cover Classification API",
        description=(
            "Multispectral 13-band EuroSAT-MS (64x64 GeoTIFF) land-cover classification "
            "service with live Sentinel-2 satellite map inspection, area grid scans, "
            "multi-band composites, NDVI/NDWI telemetry, spectral profile, and confidence scores."
        ),
        version="2.5.0",
    )

    _fetch_patch = patch_fetcher or fetch_patch_from_coords
    _fetch_grid = grid_fetcher or fetch_grid_from_coords
    _fetch_geotiff = geotiff_fetcher or fetch_patch_geotiff_bytes

    state: dict[str, Any] = {
        "predictor": predictor,
        "checkpoint_path": checkpoint_path,
        "load_error": None,
    }
    state_lock = threading.Lock()

    def get_predictor() -> LandCoverPredictor:
        if state["predictor"] is not None:
            return state["predictor"]
        with state_lock:
            if state["predictor"] is not None:
                return state["predictor"]
            try:
                loaded = LandCoverPredictor(checkpoint_path=state["checkpoint_path"])
                state["predictor"] = loaded
                state["load_error"] = None
                return loaded
            except CheckpointNotFoundError as exc:
                state["load_error"] = str(exc)
                raise HTTPException(status_code=503, detail=str(exc)) from exc
            except Exception as exc:  # pragma: no cover - defensive guard
                state["load_error"] = str(exc)
                raise HTTPException(
                    status_code=500, detail=f"Failed to load model checkpoint: {exc}"
                ) from exc

    _static_dir = Path(__file__).resolve().parent / "static"

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def index() -> HTMLResponse:
        return HTMLResponse(content=INDEX_HTML)

    _allowed_figures = {
        "phase5_confusion_matrix.png",
        "spectral_signatures.png",
        "phase4_baseline_no_augmentation_curves.png",
        "class_distribution.png",
    }

    @app.get("/assets/cobe.esm.js", include_in_schema=False)
    def serve_cobe_module() -> FileResponse:
        asset = _static_dir / "cobe.esm.js"
        if not asset.is_file():
            raise HTTPException(status_code=404, detail="cobe.esm.js not found.")
        return FileResponse(asset, media_type="application/javascript")

    @app.get("/assets/figures/{filename}", include_in_schema=False)
    def serve_report_figure(filename: str) -> FileResponse:
        if filename not in _allowed_figures:
            raise HTTPException(status_code=404, detail="Figure not found.")
        fig_path = (FIGURES_DIR / filename).resolve()
        if fig_path.parent != FIGURES_DIR.resolve() or not fig_path.is_file():
            raise HTTPException(status_code=404, detail="Figure file missing.")
        return FileResponse(fig_path, media_type="image/png")

    @app.get("/health")
    def health() -> dict[str, Any]:
        if state["predictor"] is None:
            with state_lock:
                if state["predictor"] is None:
                    try:
                        state["predictor"] = LandCoverPredictor(
                            checkpoint_path=state["checkpoint_path"]
                        )
                        state["load_error"] = None
                    except CheckpointNotFoundError as exc:
                        state["load_error"] = str(exc)
                    except Exception as exc:
                        state["load_error"] = str(exc)

        loaded: LandCoverPredictor | None = state["predictor"]
        if loaded is None:
            return {
                "status": "degraded",
                "model_loaded": False,
                "error": state["load_error"],
            }
        return {
            "status": "ok",
            "model_loaded": True,
            "model_info": {
                "checkpoint_name": loaded.metadata["checkpoint_name"],
                "experiment": loaded.metadata["experiment"],
                "model_kind": loaded.metadata["model_kind"],
                "best_epoch": loaded.metadata["best_epoch"],
                "parameter_count": loaded.metadata["parameter_count"],
            },
        }

    @app.get("/metadata")
    def metadata() -> dict[str, Any]:
        project = load_project_config()
        phase5_summary, phase5_full = _load_phase5_data()
        return {
            "project_name": project["project_name"],
            "task": project["task"],
            "dataset": project["dataset"],
            "image_shape": project["image_shape"],
            "bands": project["bands"],
            "band_info": SENTINEL2_BAND_INFO,
            "classes": project["classes"],
            "class_colors": CLASS_COLORS,
            "map_presets": MAP_PRESETS,
            "samples": _list_sample_files(),
            "phase4_experiments": _load_phase4_experiments(),
            "phase5_test_summary": phase5_summary,
            "phase5_per_class": (phase5_full or {}).get("per_class", {}),
            "phase5_top_confusions": (phase5_full or {}).get("top_confusions", [])[:6],
            "reference_spectral_profiles": load_reference_spectral_profiles(),
        }

    @app.get("/satellite/presets")
    def satellite_presets() -> dict[str, Any]:
        return {
            "presets": MAP_PRESETS,
            "class_colors": CLASS_COLORS,
            "patch_area_km2": PATCH_AREA_KM2,
        }

    @app.post("/predict")
    async def predict(
        file: UploadFile = File(...),
        include_preview: bool = Query(
            default=True,
            description="Include base64 PNG previews (RGB, False-Color NIR, SWIR, NDVI map).",
        ),
    ) -> dict[str, Any]:
        model = get_predictor()
        content = await file.read()
        try:
            return model.predict_bytes(
                content,
                filename=file.filename,
                include_preview=include_preview,
            )
        except InputValidationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/predict/sample/{sample_name}")
    def predict_sample(
        sample_name: str,
        include_preview: bool = Query(default=True),
    ) -> dict[str, Any]:
        if "/" in sample_name or "\\" in sample_name or ".." in sample_name:
            raise HTTPException(status_code=400, detail="Invalid sample filename.")
        sample_path = (SAMPLES_DIR / sample_name).resolve()
        if sample_path.parent != SAMPLES_DIR.resolve() or not sample_path.is_file():
            raise HTTPException(
                status_code=404,
                detail=f"Sample '{sample_name}' not found in data/samples/.",
            )
        model = get_predictor()
        try:
            return model.predict_file(sample_path, include_preview=include_preview)
        except InputValidationError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/predict/map")
    def predict_map(req: MapInspectRequest) -> dict[str, Any]:
        """Fetch a live 640m x 640m Sentinel-2 patch at (lat, lon) and classify it."""
        model = get_predictor()
        try:
            patch = _fetch_patch(
                lat=req.lat,
                lon=req.lon,
                max_cloud_cover=req.max_cloud_cover,
                months_back=req.months_back,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except NoSceneFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except SatelliteFetchError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

        result = model.predict_array(patch.calibrated_toa, include_preview=False)
        # Compute surface-reflectance vegetation/water indices & crisp composites from raw L2A BOA
        result["ndvi_mean"] = compute_ndvi_mean(patch.raw_boa, _PHYSICAL_BANDS)
        result["ndwi_mean"] = compute_ndwi_mean(patch.raw_boa, _PHYSICAL_BANDS)
        if req.include_preview:
            previews = render_multispectral_previews(patch.raw_boa, _PHYSICAL_BANDS, output_size=256)
            result["rgb_preview_base64"] = previews["rgb"]
            result["previews"] = previews

        result["class_color"] = CLASS_COLORS.get(result["predicted_class"], "#0066cc")
        result["satellite"] = {
            **patch.scene_meta,
            "bounds": patch.bounds,
            "center": patch.center,
            "patch_area_km2": round(PATCH_AREA_KM2, 4),
        }
        return result

    @app.post("/predict/map/grid")
    def predict_map_grid(req: MapGridRequest) -> dict[str, Any]:
        """Scan an N x N contiguous grid of live Sentinel-2 patches around (lat, lon)."""
        model = get_predictor()
        try:
            grid = _fetch_grid(
                lat=req.lat,
                lon=req.lon,
                grid_size=req.grid_size,
                max_cloud_cover=req.max_cloud_cover,
                months_back=req.months_back,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except NoSceneFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except SatelliteFetchError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

        cells_out: list[dict[str, Any]] = []
        counts: dict[str, int] = {}
        ndvi_vals: list[float] = []
        ndwi_vals: list[float] = []

        for cell in grid.cells:
            pred = model.predict_array(cell.calibrated_toa, include_preview=False)
            cls_name = pred["predicted_class"]
            counts[cls_name] = counts.get(cls_name, 0) + 1
            ndvi = compute_ndvi_mean(cell.raw_boa, _PHYSICAL_BANDS)
            ndwi = compute_ndwi_mean(cell.raw_boa, _PHYSICAL_BANDS)
            if ndvi is not None:
                ndvi_vals.append(ndvi)
            if ndwi is not None:
                ndwi_vals.append(ndwi)
            cell_rgb = base64.b64encode(
                render_rgb_preview_png(cell.raw_boa, _PHYSICAL_BANDS, output_size=128)
            ).decode("ascii")
            cells_out.append(
                {
                    "row": cell.row,
                    "col": cell.col,
                    "center": cell.center,
                    "bounds": cell.bounds,
                    "predicted_class": cls_name,
                    "class_color": CLASS_COLORS.get(cls_name, "#0066cc"),
                    "confidence": pred["confidence"],
                    "ndvi_mean": ndvi,
                    "ndwi_mean": ndwi,
                    "top3": pred["probabilities"][:3],
                    "rgb_preview_base64": cell_rgb,
                }
            )

        total_cells = len(cells_out)
        total_area_km2 = round(total_cells * PATCH_AREA_KM2, 3)
        class_summary = sorted(
            [
                {
                    "class_name": name,
                    "count": cnt,
                    "share": round(cnt / total_cells, 4),
                    "area_km2": round(cnt * PATCH_AREA_KM2, 3),
                    "color": CLASS_COLORS.get(name, "#0066cc"),
                }
                for name, cnt in counts.items()
            ],
            key=lambda item: (-item["count"], item["class_name"]),
        )
        grid_rgb_b64 = base64.b64encode(
            render_rgb_preview_png(grid.full_raw_boa, _PHYSICAL_BANDS, output_size=384)
        ).decode("ascii")

        return {
            "grid_size": grid.grid_size,
            "total_cells": total_cells,
            "total_area_km2": total_area_km2,
            "dominant_class": class_summary[0]["class_name"] if class_summary else None,
            "mean_ndvi": round(sum(ndvi_vals) / len(ndvi_vals), 4) if ndvi_vals else None,
            "mean_ndwi": round(sum(ndwi_vals) / len(ndwi_vals), 4) if ndwi_vals else None,
            "bounds": grid.bounds,
            "center": grid.center,
            "grid_rgb_preview_base64": grid_rgb_b64,
            "class_summary": class_summary,
            "cells": cells_out,
            "satellite": grid.scene_meta,
        }

    @app.get("/satellite/download-patch")
    def download_satellite_patch(
        lat: float = Query(..., ge=-82.0, le=82.0),
        lon: float = Query(..., ge=-180.0, le=180.0),
        max_cloud_cover: float = Query(default=15.0, ge=0.0, le=100.0),
        months_back: int = Query(default=18, ge=1, le=60),
    ) -> Response:
        """Download a live 64x64 Sentinel-2 patch as a EuroSAT-compatible 13-band GeoTIFF."""
        try:
            tif_bytes, meta = _fetch_geotiff(
                lat=lat,
                lon=lon,
                max_cloud_cover=max_cloud_cover,
                months_back=months_back,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        except NoSceneFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except SatelliteFetchError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc

        safe_name = f"sentinel2_{lat:.4f}_{lon:.4f}_{meta.get('acquired_at', 'live')}.tif"
        return Response(
            content=tif_bytes,
            media_type="image/tiff",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}"'},
        )

    return app


app = create_app()
