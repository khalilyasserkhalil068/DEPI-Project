"""Phase 3 acceptance checks (Validation/Train only, no Test data)."""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import numpy as np  # noqa: E402
import torch  # noqa: E402
from torch import nn  # noqa: E402
from torch.utils.data import DataLoader  # noqa: E402

from src.landcover.config import SPLIT_DIR  # noqa: E402
from src.landcover.data.pipeline import (  # noqa: E402
    EuroSATMSDataset,
    load_manifest,
    load_project_config,
)
from src.landcover.models.cnn import build_model  # noqa: E402
from src.landcover.models.training import (  # noqa: E402
    CHECKPOINT_PATH,
    load_checkpoint,
    run_epoch,
    save_checkpoint,
    set_seed,
)

project = load_project_config()
results = []


def check(name, passed, detail=""):
    results.append(passed)
    print(f"[{'PASS' if passed else 'FAIL'}] {name} {detail}")


set_seed(42)

# 1. Output shape
model = build_model().eval()
with torch.inference_mode():
    out = model(torch.randn(5, 13, 64, 64))
check("logits shape is (N, 10)", tuple(out.shape) == (5, 10), str(tuple(out.shape)))

# 2. Save then load gives identical predictions
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "tmp.pt"
    save_checkpoint(path, model, {"model_config": model.config.to_dict()})
    reloaded, _ = load_checkpoint(path)
    x = torch.randn(3, 13, 64, 64)
    with torch.inference_mode():
        same = torch.allclose(model(x), reloaded(x), atol=1e-6)
check("checkpoint save/load gives identical logits", same)

# 3. Real best checkpoint: metadata, class order, reproducible prediction
ckpt_model, ckpt = load_checkpoint(CHECKPOINT_PATH)
required = [
    "state_dict", "model_config", "class_names", "mean", "std", "seed",
    "training_config", "best_epoch", "best_validation_loss", "best_validation_accuracy",
]
missing = [key for key in required if key not in ckpt]
check("checkpoint has all required metadata", not missing, str(missing))
check("class order matches configs/project.json", ckpt["class_names"] == project["classes"])
stats = np.load(SPLIT_DIR / "normalization_stats.npz")
check(
    "normalization stats in checkpoint match data/splits",
    np.allclose(ckpt["mean"], stats["mean"]) and np.allclose(ckpt["std"], stats["std"]),
)
val_set = EuroSATMSDataset(load_manifest("validation"), stats["mean"], stats["std"])
sample, label = val_set[0]
second_model, _ = load_checkpoint(CHECKPOINT_PATH)
with torch.inference_mode():
    a = ckpt_model(sample[None])
    b = second_model(sample[None])
check("same sample, same prediction after reloading", torch.equal(a, b),
      f"pred={project['classes'][a.argmax().item()]} true={project['classes'][label.item()]}")

# 4. Can the model learn a tiny set? (also runs train + validation steps)
frame = load_manifest("train").sample(64, random_state=0)
tiny = EuroSATMSDataset(frame, stats["mean"], stats["std"], training=False)
loader = DataLoader(tiny, batch_size=32, shuffle=False)
small = build_model()
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.AdamW(small.parameters(), lr=1e-3)
first_loss, _ = run_epoch(small, loader, criterion, "cpu")
for _ in range(30):
    run_epoch(small, loader, criterion, "cpu", optimizer)
last_loss, last_acc = run_epoch(small, loader, criterion, "cpu")
check("loss decreases on a tiny set", last_loss < first_loss,
      f"{first_loss:.3f} -> {last_loss:.3f}, acc {last_acc:.2f}")

print(f"\n{sum(results)}/{len(results)} checks passed")