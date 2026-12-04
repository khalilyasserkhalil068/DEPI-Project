"""Backward-compatible project paths for the existing notebooks."""

from src.landcover.config import (
    CLEANED_DIR,
    DATA_DIR,
    DATASET_ZIP,
    EXTRACT_DIR,
    MODELS_DIR,
    PROJECT_DIR,
    PROJECT_ROOT,
    PROCESSED_DIR,
    RAW_DIR,
    REPORTS_DIR,
    SAMPLES_DIR,
    SPLIT_DIR,
)

for directory in (PROCESSED_DIR, SPLIT_DIR, REPORTS_DIR, MODELS_DIR, SAMPLES_DIR):
    directory.mkdir(parents=True, exist_ok=True)
