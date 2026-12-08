"""Backward-compatible project paths for the existing notebooks."""

from src.landcover.config import (
    CLEANED_DIR,
    DATA_DIR,
    DATASET_ZIP,
    EXTRACT_DIR,
    MODELS_DIR,
    PROCESSED_DIR,
    PROJECT_ROOT,
    RAW_DIR,
    REPORTS_DIR,
    SAMPLES_DIR,
    SPLIT_DIR,
)

PROJECT_DIR = PROJECT_ROOT

for directory in (PROCESSED_DIR, SPLIT_DIR, REPORTS_DIR, MODELS_DIR, SAMPLES_DIR):
    directory.mkdir(parents=True, exist_ok=True)
