# Final Project Report: Sentinel-2 Multispectral Land-Cover Classification

**Program:** Digital Egypt Pioneers Initiative (DEPI)  
**Task:** 10-Class Multispectral Image-Patch Classification (`EuroSAT-MS`)  
**Repository:** `DEPI-Project`

---

## 1. Executive Summary

This project delivers a complete, reproducible deep-learning pipeline and interactive web application for classifying **13-band Sentinel-2 multispectral satellite patches (64×64 pixels)** into **10 EuroSAT-MS land-cover classes**.

Following a disciplined 7-phase engineering workflow—including strict train/validation/test isolation—the selected compact 13-band Convolutional Neural Network (`baseline_no_augmentation`, 114,378 parameters) achieved the following one-time held-out **Test** performance on **4,050** unseen images:

| Metric | Held-Out Test (4,050 samples) | Validation (4,050 samples) |
|---|---|---|
| **Accuracy** | **97.53%** (3,950 / 4,050) | 97.70% |
| **Macro-F1** | **0.9741** | 0.9760 |
| **Weighted-F1** | **0.9753** | 0.9770 |
| **Macro Precision / Recall** | **0.9745 / 0.9739** | — |
| **Total Errors** | **100** | 93 |

The model is served through a validated **FastAPI** service and embedded **Orbital Geospatial Studio** web application (`src/landcover/api/`, `src/landcover/satellite/`) that supports both local 13-band GeoTIFF uploads (with band/shape/finiteness validation, RGB/NIR/SWIR/NDVI composites, spectral profiles, and confidence scores) and live worldwide Sentinel-2 L2A STAC map inspection (single 640m×640m patches, 2×2/3×3/4×4 area grid scans, and 13-band GeoTIFF export).

---

## 2. Problem Statement & Scope

Automated land-cover mapping from satellite imagery supports agriculture monitoring, urban planning, forestry, and water-resource management. Unlike standard 3-channel RGB imagery, **Sentinel-2** provides **13 spectral bands** spanning visible, red-edge, near-infrared (NIR), and short-wave infrared (SWIR) wavelengths—enabling strong separation of vegetation, water bodies, roads, and built-up areas.

**Version 1 Scope:**
- **Task:** Single-label patch classification (one land-cover class per 64×64 multispectral GeoTIFF).
- **Dataset:** EuroSAT-MS (27,000 Sentinel-2 patches across 10 classes).
- **Out of Scope (Future Work):** Pixel-level semantic segmentation (e.g., U-Net), domain generalization to Egyptian satellite imagery, and automated drift monitoring.

---

## 3. Dataset Audit, EDA & Preprocessing (Phases 1–2)

### Data Audit Findings
- **Total Images:** 27,000 GeoTIFF files across 10 classes (2,000–3,000 images per class).
- **Integrity Checks:** Every image opened cleanly via `rasterio`, conformed to shape `(13, 64, 64)` and dtype `uint16`, contained zero NaN/Inf values, and had zero exact pixel duplicates (`reports/tables/data_issues.csv`, `reports/tables/duplicates.csv`).
- **Spectral Characteristics:** Vegetation classes (`Forest`, `Pasture`, `AnnualCrop`) exhibit high NIR (`B8`) reflectance and positive NDVI, whereas `SeaLake` absorbs strongly in NIR/SWIR (`B8`–`B12`), making water bodies cleanly separable.

### Reproducible Data Pipeline
- **Stratified Split (`seed=42`):**
  - **Train:** 18,900 samples (70%)
  - **Validation:** 4,050 samples (15%)
  - **Test:** 4,050 samples (15%) — strictly locked until Phase 5
- **Normalization:** Per-band population `mean` and `std` computed strictly from the **Train** split only and saved in `data/splits/normalization_stats.npz` and `.json`.
- **Augmentation:** Random horizontal/vertical flips and 90° rotations applied during training only (never on validation or test).

---

## 4. Model Development & Validation Comparison (Phases 3–4)

All experiments shared the exact same stratified splits, `seed=42`, `batch_size=32`, `AdamW` optimizer (`lr=1e-3`, `weight_decay=1e-4`), and Early Stopping monitored on validation loss. **The Test split was never read or used during model selection.**

### Architecture Summary
- **BaselineCNN (`src/landcover/models/cnn.py`):** 3 convolutional blocks (`13 -> 32 -> 64 -> 128`, each with `3×3 Conv + BatchNorm + ReLU + MaxPool`), Adaptive Average Pooling, FC(128) + Dropout(0.3) + FC(10). Total parameters: **114,378**.
- **ResidualCNN (`src/landcover/models/residual_cnn.py`):** 13-band stem + 3 residual blocks (`32 -> 64 -> 128` with skip connections), Adaptive Average Pooling, Dropout(0.3) + FC(10). Total parameters: **311,530**.

### Phase 4 Validation Comparison (`reports/tables/phase4_model_comparison.csv`)

| Experiment | Model | Augment | Params | Best Epoch | Val Loss | Val Accuracy | Val Macro-F1 |
|---|---|---|---:|---:|---:|---:|---:|
| **`baseline_no_augmentation`** *(Selected)* | `baseline_cnn` | No | 114,378 | 29 | 0.0726 | 97.70% | **0.9760** |
| `baseline_reproduced` | `baseline_cnn` | Yes | 114,378 | 30 | 0.0664 | 97.73% | 0.9759 |
| `residual_cnn` | `residual_cnn` | Yes | 311,530 | 17 | 0.0814 | 97.31% | 0.9720 |

**Selection Decision:** Ranked by primary metric `validation_macro_f1` (tie-breaker `validation_loss`), `baseline_no_augmentation` achieved the highest validation macro-F1 (`0.97596` vs `0.97586` for `baseline_reproduced`) with fewer parameters and faster CPU training than `residual_cnn`.

---

## 5. Final Held-Out Test Evaluation & Error Analysis (Phase 5)

The selected checkpoint (`models/phase4/baseline_no_augmentation_best.pt`, SHA-256 `0bcca01d...7dfee1`) was evaluated **once** on the 4,050 Test samples via `scripts/evaluate_phase5.py`.

### Per-Class Test Metrics (`reports/tables/phase5_test_metrics.json`)

| Class | Precision | Recall | F1-Score | Support |
|---|---:|---:|---:|---:|
| **SeaLake** | 1.0000 | 1.0000 | **1.0000** | 450 |
| **Forest** | 0.9912 | 0.9978 | **0.9945** | 450 |
| **Residential** | 0.9911 | 0.9911 | **0.9911** | 450 |
| **Industrial** | 0.9713 | 0.9920 | **0.9815** | 375 |
| **HerbaceousVegetation** | 0.9669 | 0.9733 | **0.9701** | 450 |
| **River** | 0.9889 | 0.9520 | **0.9701** | 375 |
| **AnnualCrop** | 0.9504 | 0.9800 | **0.9650** | 450 |
| **Pasture** | 0.9510 | 0.9700 | **0.9604** | 300 |
| **PermanentCrop** | 0.9675 | 0.9520 | **0.9597** | 375 |
| **Highway** | 0.9668 | 0.9307 | **0.9484** | 375 |

### Key Error Patterns (100 Total Misclassifications)
1. **Crop Confusion:** `PermanentCrop → AnnualCrop` (11 errors) and `AnnualCrop → PermanentCrop` (6 errors) form the largest confusion pair.
2. **Linear Features (`Highway` & `River`):** `Highway` had the lowest recall (0.9307; 26 errors), often confused with `Industrial` (7) and `Pasture` (6); `River` had 18 errors, confused with `Highway` (6) and `HerbaceousVegetation` (5).
3. **High-Confidence Errors:** The top 20 misclassifications all had confidence > 0.90 (7 above 0.98), showing that raw softmax probability alone should not be treated as calibrated certainty.

---

## 6. Inference Pipeline & Web Application (Phase 6)

- **Unified Inference Module (`src/landcover/inference/predictor.py`):**
  - Single-source loading of model weights, band order, class order, and train-only normalization statistics.
  - Strict input validation rejecting non-TIFF extensions, unreadable files, non-13 band counts, non-64×64 dimensions, and NaN/Inf pixels with clear `InputValidationError` messages.
  - Generates 4 multispectral PNG visualizations (`RGB B4/B3/B2`, `False-Color NIR B8/B4/B3`, `SWIR B12/B8A/B4`, and an `NDVI` scientific heatmap), computes mean `NDVI` and `NDWI`, and extracts the full 13-band spectral reflectance profile (`B1`–`B12`).
- **Live Sentinel-2 Satellite STAC Module (`src/landcover/satellite/stac_fetcher.py`):**
  - Streams 13-band Sentinel-2 L2A Cloud-Optimized GeoTIFFs (COGs) for any coordinate worldwide via AWS Earth Search STAC with automatic failover to Microsoft Planetary Computer (no API key required).
  - Maps Sentinel-2 L2A bands into EuroSAT-MS physical channel order and applies radiative-transfer BOA (L2A) → TOA (L1C) calibration for accurate classification on live imagery.
  - Supports single 64×64 (640m×640m) patch retrieval, contiguous 2×2 / 3×3 / 4×4 area grid scans with class area breakdown, curated European & Egyptian quick-jump presets (including domain-shift checks), and EuroSAT-compatible 13-band `uint16` GeoTIFF export.
- **FastAPI Backend & Orbital Geospatial Studio Web UI (`src/landcover/api/app.py`, `ui.py`, `static/cobe.esm.js`):**
  - `GET /`: Zero-reload Dark/Light web application combining three workspaces: (1) Flagship Orbital Landing Page with a locally served 3D WebGL Earth globe (`cobe v2`), live 3-sample demo, interactive 13-band spectrum inspector, and Phase 4/5 benchmarks + zoomable Confusion Matrix; (2) GeoTIFF Studio for drag-and-drop 13-band `.tif` classification; and (3) Interactive Leaflet Live Satellite Map for click-to-classify single patches and multi-patch grid scans.
  - `POST /predict` & `POST /predict/sample/{sample_name}`: Validated GeoTIFF classification endpoints with Swagger UI at `/docs` (returning class probabilities, RGB/NIR/SWIR/NDVI previews, NDVI/NDWI means, and 13-band spectral profile).
  - `GET /satellite/presets`, `POST /predict/map`, `POST /predict/map/grid`, & `GET /satellite/download-patch`: Live Sentinel-2 inspection, area grid mapping, and GeoTIFF export endpoints.
  - `GET /health`, `GET /metadata`, `GET /assets/cobe.esm.js`, & `GET /assets/figures/{filename}`: Thread-safe model readiness, benchmarks, reference spectral signatures, and allowlisted offline static/report assets.
- **Automated Verification (`tests/`):** 17 pytest checks (`test_inference.py`, `test_api.py`, `test_satellite_map.py`) covering unit validation, multi-band rendering, path-traversal and figure-allowlist guards, missing-checkpoint `503` handling, offline asset serving, BOA→TOA calibration physics, mocked live map/grid/GeoTIFF endpoints, and exact numerical parity between direct `LandCoverPredictor` inference and `POST /predict`.

---

## 7. Limitations & Future Work

- **Geographic Generalization:** EuroSAT-MS covers European Sentinel-2 scenes; performance on Egyptian landscapes or other sensors/seasons is not proven without dedicated local evaluation data.
- **Single Seed & Single Split:** Metrics reflect one stratified split (`seed=42`); multi-seed runs would quantify variance.
- **Explainability:** Visual inspection of misclassified patches and Grad-CAM attribution maps remain future enhancements.
- **Spatial Mapping:** Extending from 64×64 patch classification to full-scene pixel-wise segmentation (e.g., U-Net / SegFormer) is the natural next step for operational GIS mapping.
