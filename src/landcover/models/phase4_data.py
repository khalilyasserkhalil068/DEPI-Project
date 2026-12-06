"""Memory-mapped TIFF cache for repeated Phase 4 training epochs."""

import hashlib
import json
from pathlib import Path

import numpy as np
import rasterio
import torch
from torch.utils.data import Dataset

from ..config import PROJECT_ROOT, PROCESSED_DIR
from ..data.pipeline import load_project_config


CACHE_DIR = PROCESSED_DIR / "phase4_cache"


def _cache_fingerprint(frame, mean, std, expected_shape):
    file_data = []
    for path_value, label in zip(frame["Image_Path"], frame["Label"]):
        path = Path(path_value)
        stat = path.stat()
        file_data.append(
            (
                path.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix(),
                label,
                stat.st_size,
                stat.st_mtime_ns,
            )
        )
    payload = {
        "files": file_data,
        "shape": expected_shape,
        "mean": np.asarray(mean, dtype=np.float32).tolist(),
        "std": np.asarray(std, dtype=np.float32).tolist(),
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def _ensure_cache(split, frame, expected_shape, mean, std):
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_path = CACHE_DIR / f"{split}_uint16.npy"
    metadata_path = CACHE_DIR / f"{split}.json"
    fingerprint = _cache_fingerprint(frame, mean, std, expected_shape)
    if cache_path.is_file() and metadata_path.is_file():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        if metadata.get("fingerprint") == fingerprint:
            return cache_path

    temporary_path = cache_path.with_name(f"{cache_path.stem}.tmp.npy")
    cache = np.lib.format.open_memmap(
        temporary_path,
        mode="w+",
        dtype=np.uint16,
        shape=(len(frame), *expected_shape),
    )
    for index, image_path in enumerate(frame["Image_Path"]):
        with rasterio.open(image_path) as source:
            image = source.read()
        if image.shape != expected_shape or image.dtype != np.uint16:
            del cache
            temporary_path.unlink(missing_ok=True)
            raise ValueError(f"Invalid image while caching: {image_path}")
        cache[index] = image
        if (index + 1) % 5000 == 0:
            print(f"Cached {split}: {index + 1}/{len(frame)} images")
    cache.flush()
    del cache
    temporary_path.replace(cache_path)
    metadata_path.write_text(
        json.dumps(
            {
                "split": split,
                "fingerprint": fingerprint,
                "image_count": len(frame),
                "image_shape": expected_shape,
                "storage_dtype": "uint16",
            },
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Prepared {split} TIFF cache: {cache_path}")
    return cache_path


class CachedEuroSATDataset(Dataset):
    def __init__(self, split, frame, mean, std, training=False, augment=False):
        project = load_project_config()
        self.expected_shape = tuple(project["image_shape"])
        self.image_cache = _ensure_cache(split, frame, self.expected_shape, mean, std)
        self.images = np.load(self.image_cache, mmap_mode="r")
        self.labels = [project["classes"].index(label) for label in frame["Label"]]
        self.mean = np.asarray(mean, dtype=np.float32)[:, None, None]
        self.std = np.asarray(std, dtype=np.float32)[:, None, None]
        self.training = training
        self.augment = training and augment

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, index):
        image = self.images[index].astype(np.float32)
        image = (image - self.mean) / self.std
        if self.augment:
            if torch.rand(()) < 0.5:
                image = np.flip(image, axis=2)
            if torch.rand(()) < 0.5:
                image = np.flip(image, axis=1)
            image = np.rot90(image, int(torch.randint(0, 4, ()).item()), axes=(1, 2))
        return (
            torch.from_numpy(np.ascontiguousarray(image, dtype=np.float32)),
            torch.tensor(self.labels[index], dtype=torch.long),
        )
