FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PORT=7860

WORKDIR /app

# Minimal runtime libs for CPU PyTorch & rasterio
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgomp1 \
    libexpat1 \
    && rm -rf /var/lib/apt/lists/*

COPY requirements-deploy.txt .
RUN pip install --upgrade pip && pip install -r requirements-deploy.txt

# Copy only inference runtime, configs, sample GeoTIFFs, metadata tables, and verified model
COPY configs ./configs
COPY src ./src
COPY data/samples ./data/samples
COPY data/splits/normalization_stats.npz ./data/splits/normalization_stats.npz
COPY data/splits/normalization_stats.json ./data/splits/normalization_stats.json
COPY reports/tables/phase4_selection_summary.json ./reports/tables/phase4_selection_summary.json
COPY reports/tables/phase5_test_metrics.json ./reports/tables/phase5_test_metrics.json
COPY reports/tables/spectral_band_means.csv ./reports/tables/spectral_band_means.csv
COPY models/phase4/baseline_no_augmentation_best.pt ./models/phase4/baseline_no_augmentation_best.pt

RUN chmod -R a+rX /app

EXPOSE 7860

CMD ["sh", "-c", "uvicorn src.landcover.api.app:app --host 0.0.0.0 --port ${PORT:-7860}"]
