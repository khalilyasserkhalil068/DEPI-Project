"""Launch the FastAPI inference server and web demo.

Usage (from project root):
    python scripts/run_api.py
    python scripts/run_api.py --checkpoint models/phase4/baseline_no_augmentation_best.pt --port 8000
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import uvicorn  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run the Sentinel-2 Land-Cover Classification web API and demo."
    )
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8000, help="Bind port (default: 8000)")
    parser.add_argument(
        "--checkpoint",
        default=None,
        help="Optional path to a trained .pt checkpoint (sets LANDCOVER_CHECKPOINT).",
    )
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload for development.")
    args = parser.parse_args()

    if args.checkpoint:
        os.environ["LANDCOVER_CHECKPOINT"] = str(Path(args.checkpoint).resolve())

    uvicorn.run(
        "src.landcover.api.app:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
    )


if __name__ == "__main__":
    main()
