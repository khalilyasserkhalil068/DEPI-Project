import hashlib
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import rasterio
import seaborn as sns

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from landcover.config import DATA_DIR, FIGURES_DIR, PROJECT_ROOT, TABLES_DIR


def main():
    config_path = PROJECT_ROOT / "configs" / "project.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    expected_shape = tuple(config["image_shape"])
    bands = config["bands"]
    class_names = config["classes"]
    paths = sorted(DATA_DIR.rglob("*.tif"))
    if not paths:
        raise SystemExit(f"No TIFF images found under {DATA_DIR}")

    counts = dict.fromkeys(class_names, 0)
    failures = []
    hash_paths = defaultdict(list)
    spectral_rows = []
    selected_samples = []
    for path in paths:
        label = path.parent.name
        try:
            if label not in counts:
                raise ValueError(f"unexpected class folder: {label}")
            with rasterio.open(path) as source:
                image = source.read()
            if image.shape != expected_shape:
                raise ValueError(f"wrong shape: {image.shape}")
            if str(image.dtype) != config["image_dtype"]:
                raise ValueError(f"wrong dtype: {image.dtype}")
            if not np.isfinite(image).all():
                raise ValueError("non-finite pixel values")
            image_hash = hashlib.sha256(np.ascontiguousarray(image).tobytes()).hexdigest()
            hash_paths[image_hash].append(path)
            counts[label] += 1
            if sum(row["Label"] == label for row in spectral_rows) < 100:
                spectral_rows.append({"Label": label, **dict(zip(bands, image.mean(axis=(1, 2)).tolist()))})
            if len(selected_samples) < 10:
                selected_samples.append((path, label))
        except Exception as error:
            failures.append({"Image_Path": path.resolve().as_posix(), "Issue": str(error)})

    duplicate_groups = [group for group in hash_paths.values() if len(group) > 1]
    duplicate_rows = [
        {"Duplicate_Group": group_index, "Image_Path": path.resolve().as_posix()}
        for group_index, group in enumerate(duplicate_groups, start=1)
        for path in group
    ]
    duplicated_paths = {path for group in duplicate_groups for path in group}
    for group in duplicate_groups:
        for path in group:
            failures.append({"Image_Path": path.resolve().as_posix(), "Issue": "duplicate pixel content"})
            counts[path.parent.name] -= 1

    valid_total = sum(counts.values())
    if not valid_total:
        raise SystemExit("No valid unique images remain after integrity checks.")
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    counts_frame = pd.DataFrame({"Class": class_names, "Image_Count": [counts[name] for name in class_names]})
    counts_frame["Percentage"] = counts_frame["Image_Count"] / valid_total * 100
    counts_frame.to_csv(TABLES_DIR / "class_distribution.csv", index=False)
    pd.DataFrame(failures, columns=["Image_Path", "Issue"]).to_csv(TABLES_DIR / "data_issues.csv", index=False)
    pd.DataFrame(duplicate_rows, columns=["Duplicate_Group", "Image_Path"]).to_csv(TABLES_DIR / "duplicates.csv", index=False)
    spectral = pd.DataFrame(spectral_rows, columns=["Label", *bands])
    spectral.to_csv(TABLES_DIR / "spectral_signatures.csv", index=False)

    plt.figure(figsize=(13, 6))
    sns.barplot(data=counts_frame, x="Class", y="Image_Count", color="#377eb8")
    plt.xticks(rotation=40, ha="right")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "class_distribution.png", dpi=160)
    plt.close()

    signature_means = spectral.groupby("Label")[bands].mean()
    signature_means.to_csv(TABLES_DIR / "spectral_band_means.csv")
    plt.figure(figsize=(13, 6))
    for label, values in signature_means.iterrows():
        plt.plot(bands, values, marker="o", label=label)
    plt.legend(bbox_to_anchor=(1.02, 1), loc="upper left")
    plt.ylabel("Mean pixel value")
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "spectral_signatures.png", dpi=160)
    plt.close()

    sample_path, sample_label = next(((path, label) for path, label in selected_samples if path not in duplicated_paths), selected_samples[0])
    with rasterio.open(sample_path) as source:
        rgb = np.moveaxis(source.read([4, 3, 2]).astype(np.float32), 0, -1)
        red, nir = source.read(4).astype(np.float32), source.read(8).astype(np.float32)
        pixel_band = source.read(8)
    low, high = np.percentile(rgb, [2, 98])
    rgb = np.clip((rgb - low) / (high - low + 1e-8), 0, 1)
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    axes[0].imshow(rgb); axes[0].set_title(f"RGB: {sample_label}"); axes[0].axis("off")
    axes[1].imshow((nir-red)/(nir+red+1e-8), cmap="RdYlGn", vmin=-1, vmax=1); axes[1].set_title("NDVI (B8, B4)"); axes[1].axis("off")
    axes[2].hist(pixel_band.ravel(), bins=40); axes[2].set_title("B8 value distribution")
    fig.tight_layout(); fig.savefig(FIGURES_DIR / "sample_rgb_ndvi_values.png", dpi=160); plt.close(fig)

    split_counts = []
    for split_name in ("train", "validation", "test"):
        split_path = PROJECT_ROOT / "data" / "splits" / f"{split_name}.csv"
        manifest = pd.read_csv(split_path)
        paths_set = set(manifest["Image_Path"])
        if any(Path(path).is_absolute() for path in paths_set):
            raise ValueError(f"{split_name} manifest must use portable project-relative paths")
        split_counts.append((split_name, len(manifest)))

    report = [
        "# EuroSAT-MS Stage 1 EDA", "",
        f"- Dataset location: `{DATA_DIR.relative_to(PROJECT_ROOT).as_posix()}`",
        f"- TIFF images discovered: {len(paths):,}",
        f"- Valid unique images: {valid_total:,}",
        f"- Invalid/unreadable images: {len(failures) - len(duplicate_rows):,}",
        f"- Duplicate content groups: {len(duplicate_groups):,}",
        f"- Expected shape and type: `{expected_shape}`, `{config['image_dtype']}`", "",
        "## Class distribution", "", "| Class | Images | Share |", "|---|---:|---:|",
    ]
    report.extend(f"| {row.Class} | {row.Image_Count:,} | {row.Percentage:.2f}% |" for row in counts_frame.itertuples(index=False))
    report.extend(["", "## Existing stratified manifests", "", "| Split | Rows |", "|---|---:|"])
    report.extend(f"| {name} | {count:,} |" for name, count in split_counts)
    report.extend(["", "RGB uses B4/B3/B2. NDVI uses B8 and B4. Spectral signatures summarize up to 100 valid images per class."])
    (PROJECT_ROOT / "reports" / "EuroSAT_MS_EDA_Summary_Report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print(f"Audited {len(paths):,} TIFFs; {valid_total:,} valid unique; {len(failures)} file issues.")
    print(f"EDA tables and figures written under {PROJECT_ROOT / 'reports'}.")


if __name__ == "__main__":
    main()
