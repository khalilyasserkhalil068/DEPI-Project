from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
KAGGLE_DATA_DIR = PROJECT_ROOT / "data" / "raw" / "kaggle" / "EuroSAT_MS"
LOCAL_DATA_DIR = PROJECT_ROOT / "data" / "raw" / "EuroSAT_MS" / "EuroSAT_MS"
DATA_DIR = KAGGLE_DATA_DIR if KAGGLE_DATA_DIR.is_dir() else LOCAL_DATA_DIR
RAW_DIR = PROJECT_ROOT / "data" / "raw"
EXTRACT_DIR = RAW_DIR
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
CLEANED_DIR = PROCESSED_DIR
SPLIT_DIR = PROJECT_ROOT / "data" / "splits"
REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
TABLES_DIR = REPORTS_DIR / "tables"
MODELS_DIR = PROJECT_ROOT / "models"
SAMPLES_DIR = PROJECT_ROOT / "data" / "samples"
DATASET_ZIP = None


def create_project_directories():
    for directory in (
        PROCESSED_DIR,
        SPLIT_DIR,
        REPORTS_DIR,
        FIGURES_DIR,
        TABLES_DIR,
        MODELS_DIR,
        SAMPLES_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)
