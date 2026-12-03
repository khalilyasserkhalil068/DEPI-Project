
from pathlib import Path

# ==========================================
# Project Root
# ==========================================

current_path = Path.cwd()

PROJECT_ROOT = next(
    (
        p for p in [current_path, *current_path.parents]
        if (p / "data" / "raw" / "EuroSAT_MS" / "EuroSAT_MS").is_dir()
    ),
    None
)

if PROJECT_ROOT is None:
    raise FileNotFoundError("Project root not found.")

# ==========================================
# Project Directories
# ==========================================

PROJECT_DIR = PROJECT_ROOT

DATA_DIR = PROJECT_ROOT / "data" / "raw" / "EuroSAT_MS" / "EuroSAT_MS"
RAW_DIR = PROJECT_ROOT / "data" / "raw"
EXTRACT_DIR = RAW_DIR

PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CLEANED_DIR = PROCESSED_DIR

SPLIT_DIR = PROJECT_ROOT / "splits-20261202T181910Z-1-001" / "splits"
REPORTS_DIR = PROJECT_ROOT / "reports"
MODELS_DIR = PROJECT_ROOT / "models"
SAMPLES_DIR = PROJECT_ROOT / "data" / "samples"

DATASET_ZIP = RAW_DIR / "EuroSAT_MS.zip"

# ==========================================
# Create Output Directories
# ==========================================

for folder in [
    PROCESSED_DIR,
    SPLIT_DIR,
    REPORTS_DIR,
    MODELS_DIR,
    SAMPLES_DIR
]:
    folder.mkdir(parents=True, exist_ok=True)

