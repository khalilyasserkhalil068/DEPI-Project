import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from landcover.data import prepare_data_pipeline


if __name__ == "__main__":
    manifests, statistics = prepare_data_pipeline()
    print("Created manifests:", {name: len(frame) for name, frame in manifests.items()})
    print("Saved train-only normalization statistics for", len(statistics["mean"]), "bands.")
