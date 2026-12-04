import json
import os
import subprocess
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = PROJECT_ROOT / "configs" / "project.json"


def main():
    with CONFIG_PATH.open(encoding="utf-8") as config_file:
        config = json.load(config_file)

    dataset_id = os.environ.get("KAGGLE_DATASET_ID", config["kaggle_dataset_id"])
    if dataset_id == "OWNER/DATASET-SLUG" or "/" not in dataset_id:
        raise SystemExit(
            "Set KAGGLE_DATASET_ID or replace kaggle_dataset_id in configs/project.json."
        )

    dataset_dir = PROJECT_ROOT / config["dataset_root"]
    download_dir = dataset_dir.parent
    download_dir.mkdir(parents=True, exist_ok=True)
    command = [
        sys.executable,
        "-m",
        "kaggle",
        "datasets",
        "download",
        dataset_id,
        "--path",
        str(download_dir),
        "--unzip",
    ]
    subprocess.run(command, cwd=PROJECT_ROOT, check=True)

    if not all((dataset_dir / class_name).is_dir() for class_name in config["classes"]):
        raise SystemExit(
            f"Downloaded Kaggle files, but the expected class folders were not found in {dataset_dir}. "
            "The Kaggle dataset must preserve the EuroSAT_MS/<class>/... structure."
        )

    print(f"Dataset downloaded and validated under {dataset_dir}")


if __name__ == "__main__":
    main()
