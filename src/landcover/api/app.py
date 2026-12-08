"""FastAPI application for Sentinel-2 EuroSAT-MS land-cover classification."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import HTMLResponse

from ..config import SAMPLES_DIR, TABLES_DIR
from ..data.pipeline import load_project_config
from ..inference import (
    SENTINEL2_BAND_INFO,
    CheckpointNotFoundError,
    InputValidationError,
    LandCoverPredictor,
    load_reference_spectral_profiles,
)
from .ui import INDEX_HTML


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
) -> FastAPI:
    """Create the FastAPI app with optional injected predictor or checkpoint path."""
    app = FastAPI(
        title="Sentinel-2 Land-Cover Classification API",
        description=(
            "Multispectral 13-band EuroSAT-MS (64x64 GeoTIFF) land-cover classification "
            "service with multi-band composites, NDVI/NDWI telemetry, spectral profile, and confidence scores."
        ),
        version="2.0.0",
    )

    state: dict[str, Any] = {
        "predictor": predictor,
        "checkpoint_path": checkpoint_path,
        "load_error": None,
    }

    def get_predictor() -> LandCoverPredictor:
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

    @app.get("/", response_class=HTMLResponse, include_in_schema=False)
    def index() -> HTMLResponse:
        return HTMLResponse(content=INDEX_HTML)

    @app.get("/health")
    def health() -> dict[str, Any]:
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
            "samples": _list_sample_files(),
            "phase4_experiments": _load_phase4_experiments(),
            "phase5_test_summary": phase5_summary,
            "phase5_per_class": (phase5_full or {}).get("per_class", {}),
            "phase5_top_confusions": (phase5_full or {}).get("top_confusions", [])[:6],
            "reference_spectral_profiles": load_reference_spectral_profiles(),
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

    return app


app = create_app()
