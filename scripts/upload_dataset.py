import json
import os
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / "configs" / "project.json"
UPLOAD_DIR = PROJECT_ROOT / "kaggle_upload"
METADATA_PATH = UPLOAD_DIR / "dataset-metadata.json"
ARCHIVE_PATH = UPLOAD_DIR / "EuroSAT_MS.zip"
SOURCE_ARCHIVE = PROJECT_ROOT / "data" / "raw" / "EuroSAT_MS.zip"


def main():
    with CONFIG_PATH.open(encoding="utf-8") as config_file:
        config = json.load(config_file)

    dataset_id = os.environ.get("KAGGLE_DATASET_ID", config["kaggle_dataset_id"])
    if dataset_id == "OWNER/DATASET-SLUG" or "/" not in dataset_id:
        raise SystemExit(
            "Set KAGGLE_DATASET_ID or replace kaggle_dataset_id in configs/project.json."
        )

    if not SOURCE_ARCHIVE.is_file():
        raise SystemExit(f"Source archive not found: {SOURCE_ARCHIVE}")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    if not ARCHIVE_PATH.exists():
        ARCHIVE_PATH.hardlink_to(SOURCE_ARCHIVE)

    with METADATA_PATH.open(encoding="utf-8") as metadata_file:
        metadata = json.load(metadata_file)
    metadata["id"] = dataset_id
    with METADATA_PATH.open("w", encoding="utf-8") as metadata_file:
        json.dump(metadata, metadata_file, indent=2)
        metadata_file.write("\n")

    command = [
        sys.executable,
        "-m",
        "kaggle",
        "datasets",
        "create",
        "--path",
        str(UPLOAD_DIR),
    ]
    subprocess.run(command, cwd=PROJECT_ROOT, check=True)


if __name__ == "__main__":
    main()
