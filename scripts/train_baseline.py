"""Entry point: train the baseline CNN (Phase 3)."""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.landcover.models.training import fit, load_training_config  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description="Train the baseline CNN.")
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Quick test: 2 epochs on 5 batches each, just to check the pipeline.",
    )
    args = parser.parse_args()

    cfg = load_training_config()
    if args.smoke:
        cfg["max_epochs"] = 2
        cfg["max_batches_per_epoch"] = 5
        print("Smoke test mode (results will be overwritten by the full run).")
    fit(cfg)


if __name__ == "__main__":
    main()