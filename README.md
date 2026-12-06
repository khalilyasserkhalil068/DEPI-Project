# Sentinel-2 Land-Cover Classification

Multispectral land-cover classification using the EuroSAT-MS dataset.

## Project layout

```text
data/
  raw/kaggle/EuroSAT_MS/ Kaggle dataset download location
  processed/            Generated preprocessing outputs
  splits/               Train, validation, and test manifests
  samples/              Small example inputs for inference
notebooks/              Exploratory analysis and experiments
src/landcover/
  config.py             Shared project paths
  data/                 Loading, validation, and preprocessing
  models/               Model definitions and training
  evaluation/           Metrics and evaluation reports
  inference/            Prediction pipeline
  api/                  Web API and application integration
models/                 Saved model checkpoints (not committed)
reports/                Reports, figures, and tables
tests/                  Automated checks
```

## Setup

Use Python 3.13.9 for the current team setup. From the project root:

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
```

The project uses a Kaggle Dataset as its shared source; dataset files are managed
outside Git. The Kaggle Dataset should preserve the `EuroSAT_MS/<class>/...` folder
structure from the source archive. The configured dataset ID is
`osamaharon/eurosat-ms-land-cover`. The shared task, class order, band order, image dimensions, and
split seed are also recorded in that file. The initial scope is 13-band, 64×64
image-patch classification across the 10 EuroSAT-MS classes.

Authenticate each developer's Kaggle CLI account using `kaggle auth login`, then
download the data from the project root:

```bash
python scripts/download_dataset.py
```

Alternatively, set `KAGGLE_DATASET_ID=owner/dataset-slug` in the environment. Never
commit Kaggle credentials or API tokens. Legacy DVC metadata is still present in the
repository but is not used by the current data workflow; Kaggle is the active source.

To publish the source archive as a private Kaggle Dataset, set the final dataset ID
in `configs/project.json` and run:

```bash
python scripts/upload_dataset.py
```

Kaggle keeps new datasets private by default. The upload package is local and ignored
by Git; it contains the source archive and dataset metadata.

## Current work

- `notebooks/Land_Type_EuroSAT_MS.ipynb` contains dataset exploration and preprocessing.
- `data/splits/` stores generated split manifests and normalization statistics.
- Next implementation stages: baseline CNN, model comparison, final evaluation, and inference app.

Run notebooks from the repository root so relative data paths resolve consistently.

## Run Stage 1 data audit and EDA

From the project root, scan every TIFF for readability, shape, data type,
finite values, and duplicate pixel content, then regenerate the class tables,
sample visualizations, and Markdown summary:

```bash
python scripts/run_stage1_eda.py
```

Outputs are written under `reports/tables/`, `reports/figures/`, and
`reports/EuroSAT_MS_EDA_Summary_Report.md`.

## Prepare the data pipeline

From the project root, generate reproducible stratified manifests and
training-only per-band normalization statistics:

```bash
python scripts/prepare_data.py
```

The command writes `train.csv`, `validation.csv`, and `test.csv` under
`data/splits/`, using project-relative image paths. It also writes
`normalization_stats.npz` and a JSON copy of the band order and statistics.
The dataset loader validates each GeoTIFF against the configured 13 × 64 × 64
shape and applies flips and 90-degree rotations only when `training=True`.

## Run Phase 4 model comparison

On the dedicated comparison branch, run the fixed validation-only experiments:

```bash
python scripts/run_phase4_experiments.py
```

The run compares the reproduced baseline CNN, the same CNN without training
augmentation, and a 13-band residual CNN. The first run creates a local
memory-mapped TIFF cache under `data/processed/phase4_cache/`; later runs reuse
it. The comparison table, per-epoch histories, validation F1 by class, and
curves are saved under `reports/`. Test data is not loaded by this workflow.
Model checkpoints are kept under `models/`, which is excluded from Git; share
the selected checkpoint through the team's artifact storage.
