import sys
import argparse
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from landcover.models.experiments import run_phase4


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the Phase 4 validation experiments.")
    parser.add_argument(
        "--smoke",
        action="store_true",
        help="Run two epochs over five batches per split to check the pipeline.",
    )
    parser.add_argument(
        "--benchmark-batches",
        type=int,
        help="Run one baseline epoch over this many batches to estimate throughput.",
    )
    args = parser.parse_args()
    if args.smoke:
        print("Smoke mode enabled; results are temporary and will replace phase4 outputs.")
        run_phase4(overrides={"max_epochs": 2, "max_batches_per_epoch": 5})
    elif args.benchmark_batches:
        from landcover.models.experiments import EXPERIMENT_CONFIG

        config = json.loads(EXPERIMENT_CONFIG.read_text(encoding="utf-8"))
        print("Benchmark mode enabled; results are temporary and will replace phase4 outputs.")
        run_phase4(
            overrides={
                "max_epochs": 1,
                "max_batches_per_epoch": args.benchmark_batches,
                "experiments": config["experiments"][:1],
            }
        )
    else:
        run_phase4()
