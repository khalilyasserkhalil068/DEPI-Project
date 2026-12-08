# Sentinel-2 Land-Cover Classification

Multispectral land-cover classification on **EuroSAT-MS** (13-band, 64×64 Sentinel-2 GeoTIFF patches across 10 land-cover classes), built as a full reproducible end-to-end machine learning project (DEPI).

## Project status & key results

All planned phases (Phases 0–7) are implemented:

- **Dataset & EDA (Phases 0–1):** 27,000 Sentinel-2 13-band GeoTIFF patches audited (zero unreadable files, zero NaN/Inf, zero exact duplicates). Stratified 70/15/15 split (`seed=42`): **18,900** train, **4,050** validation, **4,050** test.
- **Data Pipeline (Phase 2):** Reproducible stratified CSV manifests, train-only per-band normalization (`data/splits/normalization_stats.npz`), and training-only geometric augmentations (`src/landcover/data/pipeline.py`).
- **Baseline & Model Comparison (Phases 3–4):** Compared 13-band `BaselineCNN` (with/without augmentation) and 13-band `ResidualCNN` on validation only. Selected **`baseline_no_augmentation`** (114,378 parameters, best epoch 29, validation macro-F1 = **0.9760**).
- **Final Held-Out Test Evaluation (Phase 5):** Evaluated once on the 4,050 held-out test images (`reports/phase5_final_evaluation.md`):
  - **Accuracy:** `97.53%` (3,950 / 4,050 correct; 100 errors)
  - **Macro-F1:** `0.9741` | **Weighted-F1:** `0.9753`
- **Inference Pipeline & Web Demo (Phase 6):** Unified inference loader (`src/landcover/inference/`), FastAPI REST API + clean light-mode landing-page web UI (`src/landcover/api/`) focused on uploading 13-band GeoTIFF patches for instant classification with RGB preview and confidence scores, synthetic 13-band GeoTIFF samples (`data/samples/`), and automated pytest suite (`tests/`).
- **Final Integration & Deliverables (Phase 7):** Final project report (`reports/final_project_report.md`) and presentation deck (`reports/DEPI_LandCover_Presentation.pptx`).

## Project layout

```text
configs/                Shared project, training, and Phase 4 experiment configs
data/
  raw/kaggle/EuroSAT_MS/ Kaggle dataset download location (excluded from Git)
  processed/            Generated preprocessing caches (excluded from Git)
  splits/               Train, validation, and test manifests + train-only stats
  samples/              Small 13-band GeoTIFF samples for inference & demo
notebooks/              Exploratory analysis notebook
scripts/                CLI entrypoints (EDA, data prep, training, eval, API, samples)
src/landcover/
  config.py             Shared project paths
  data/                 Loading, validation, and preprocessing
  models/               BaselineCNN, ResidualCNN, training, and Phase 4 experiments
  inference/            Unified checkpoint loader, GeoTIFF validation, RGB preview & prediction
  api/                  FastAPI service and embedded interactive web UI
models/                 Saved model checkpoints (excluded from Git)
reports/                EDA, Phase 5 evaluation, final report, presentation, figures & tables
tests/                  Automated pytest suite (inference & FastAPI integration)
```

## Setup

Use **Python 3.11–3.13** (64-bit). From the repository root:

```bash
python -m venv .venv
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
# macOS/Linux:        source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Deploy Online (Public Web Link)

The compact verified Phase 4/5 checkpoint (`models/phase4/baseline_no_augmentation_best.pt`, **460 KB**, SHA-256 `0bcca01d41645384d66b95e5ffdf67360ebf3dcdb6646ae2e7e5692c607dfee1`) is included in this repository alongside a lightweight CPU-only `Dockerfile` (`requirements-deploy.txt`) and `render.yaml` so you can deploy a live public URL in minutes:

### Option A — Deploy on Render (Free Web Service)

1. Go to [render.com](https://render.com) → **New +** → **Blueprint** (or **Web Service**).
2. Connect this GitHub repository (`khalilyasserkhalil068/DEPI-Project`) on branch `main`.
3. Render automatically detects `render.yaml` and `Dockerfile`, installs CPU-only inference dependencies, and exposes your public HTTPS URL (with `/health` checks enabled).

### Option B — Deploy on Hugging Face Spaces (Docker, Free 16 GB RAM)

1. Go to [huggingface.co/new-space](https://huggingface.co/new-space), choose **Docker** → **Blank** template.
2. Push this repository to the Space remote (port `7860` is pre-configured in `Dockerfile`):
   ```bash
   git remote add hf https://huggingface.co/spaces/<your-username>/<space-name>
   git push hf main
   ```

### Option C — Run via Docker

```bash
docker build -t sentinel2-landcover .
docker run -p 7860:7860 sentinel2-landcover
# Open http://127.0.0.1:7860/
```

## Run the Inference API & Web Demo Locally (Phase 6)

The verified trained checkpoint is already bundled at `models/phase4/baseline_no_augmentation_best.pt`. Start the FastAPI server from the project root:

```bash
python scripts/run_api.py
```

Then open:

- **Web Demo UI:** `http://127.0.0.1:8000/`
- **Interactive API Docs (Swagger):** `http://127.0.0.1:8000/docs`
- **Health & Metadata:** `http://127.0.0.1:8000/health` and `http://127.0.0.1:8000/metadata`

### 3. Example `curl` request

```bash
curl -X POST "http://127.0.0.1:8000/predict?include_preview=false" \
  -F "file=@data/samples/sample_forest.tif"
```

## Run Automated Tests

```bash
pytest -v
```

This verifies GeoTIFF validation (unsupported extension, wrong band count, wrong dimensions, NaN/Inf values), missing-checkpoint handling, RGB preview rendering, and exact parity between direct `LandCoverPredictor` calls and `POST /predict`.

## Reproducing Data, Training & Evaluation

### Dataset download (Kaggle)

The shared dataset ID in `configs/project.json` is `osamaharon/eurosat-ms-land-cover`. Authenticate with `kaggle auth login` (never commit credentials), then run:

```bash
python scripts/download_dataset.py
```

*(Legacy DVC metadata remains in the repository for history only; Kaggle is the active source.)*

### Pipeline commands

```bash
# Phase 1: Data audit and EDA
python scripts/run_stage1_eda.py

# Phase 2: Stratified manifests and train-only normalization stats
python scripts/prepare_data.py

# Phase 3: Baseline CNN training + acceptance checks
python scripts/train_baseline.py
python scripts/check_phase3.py

# Phase 4: Validation-only model comparison (never touches Test)
python scripts/run_phase4_experiments.py

# Phase 5: Final one-time Test evaluation (requires selected checkpoint)
python scripts/evaluate_phase5.py --check-only
python scripts/evaluate_phase5.py
```

## Reports & Deliverables

- **EDA Summary:** [`reports/EuroSAT_MS_EDA_Summary_Report.md`](reports/EuroSAT_MS_EDA_Summary_Report.md)
- **Phase 5 Final Evaluation:** [`reports/phase5_final_evaluation.md`](reports/phase5_final_evaluation.md)
- **Final Project Report:** [`reports/final_project_report.md`](reports/final_project_report.md)
- **Presentation Deck:** [`reports/DEPI_LandCover_Presentation.pptx`](reports/DEPI_LandCover_Presentation.pptx)
- **Execution Plan:** [`PROJECT_PLAN.md`](PROJECT_PLAN.md)
