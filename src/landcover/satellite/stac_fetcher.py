"""Live Sentinel-2 L2A Cloud-Optimized GeoTIFF (COG) fetcher via AWS Earth Search STAC.

Fetches real 64x64 (640m x 640m) Sentinel-2 patches or N x N multi-patch grids for any
geographic coordinate worldwide without requiring an API key, maps bands into the exact
physical EuroSAT-MS channel order, and applies a radiative-transfer BOA (L2A) -> TOA (L1C)
calibration so the EuroSAT-MS trained CNN classifies live satellite patches accurately.
"""

from __future__ import annotations

import json
import os
import threading
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

import numpy as np
import rasterio
from rasterio.enums import Resampling
from rasterio.io import MemoryFile
from rasterio.transform import from_bounds as transform_from_bounds
from rasterio.warp import transform as warp_transform
from rasterio.warp import transform_bounds
from rasterio.windows import from_bounds as window_from_bounds

from ..config import SPLIT_DIR

STAC_SEARCH_URL = "https://earth-search.aws.element84.com/v1/search"
PC_STAC_SEARCH_URL = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
PC_SAS_TOKEN_URL = "https://planetarycomputer.microsoft.com/api/sas/v1/token/sentinel-2-l2a"
PATCH_PIXELS = 64
PATCH_METERS = 640.0  # 64 px * 10 m/px
PATCH_AREA_KM2 = (PATCH_METERS / 1000.0) ** 2  # 0.4096 km^2

# Verified physical band order inside EuroSAT-MS GeoTIFFs (from normalization_stats.json):
# 0:B01  1:B02  2:B03  3:B04  4:B05  5:B06  6:B07  7:B08  8:B09  9:B10  10:B11  11:B12  12:B8A
EUROSAT_L2A_BAND_MAP: tuple[tuple[int, str, str | None], ...] = (
    (0, "B01", "coastal"),
    (1, "B02", "blue"),
    (2, "B03", "green"),
    (3, "B04", "red"),
    (4, "B05", "rededge1"),
    (5, "B06", "rededge2"),
    (6, "B07", "rededge3"),
    (7, "B08", "nir"),
    (8, "B09", "nir09"),
    (9, "B10", None),  # Cirrus band removed in L2A; filled with EuroSAT clear-sky mean
    (10, "B11", "swir16"),
    (11, "B12", "swir22"),
    (12, "B8A", "nir08"),
)

# Planetary Computer uses direct ESA band names (B01..B12, B8A)
_PC_BAND_MAP: tuple[tuple[int, str, str | None], ...] = (
    (0, "B01", "B01"),
    (1, "B02", "B02"),
    (2, "B03", "B03"),
    (3, "B04", "B04"),
    (4, "B05", "B05"),
    (5, "B06", "B06"),
    (6, "B07", "B07"),
    (7, "B08", "B08"),
    (8, "B09", "B09"),
    (9, "B10", None),
    (10, "B11", "B11"),
    (11, "B12", "B12"),
    (12, "B8A", "B8A"),
)

# Radiative-transfer BOA (L2A) -> TOA (L1C) calibration: L_TOA = TAU * L_BOA + PATH_RAD
# Accounts for lambda^-4 Rayleigh path radiance (B01-B04) and 945nm H2O transmittance (B09).
_BOA_TO_TOA_TAU = np.array(
    [0.78, 0.78, 0.79, 0.90, 0.92, 0.91, 0.93, 0.88, 0.26, 1.00, 0.92, 0.88, 0.94],
    dtype=np.float32,
)[:, None, None]

_BOA_TO_TOA_PATH = np.array(
    [860.0, 585.0, 325.0, 145.0, 20.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
    dtype=np.float32,
)[:, None, None]

# Semantic cartographic palette for the 10 EuroSAT-MS classes (used in map overlays)
CLASS_COLORS: dict[str, str] = {
    "AnnualCrop": "#d97706",
    "Forest": "#15803d",
    "HerbaceousVegetation": "#65a30d",
    "Highway": "#475569",
    "Industrial": "#7c3aed",
    "Pasture": "#10b981",
    "PermanentCrop": "#b45309",
    "Residential": "#dc2626",
    "River": "#0284c7",
    "SeaLake": "#1d4ed8",
}

# Curated quick-jump presets (both EuroSAT European domain and Egyptian landmarks)
MAP_PRESETS: list[dict[str, Any]] = [
    {
        "id": "normandy_forest",
        "name": "Normandy Forest, France",
        "region": "Europe",
        "expected_hint": "Forest",
        "lat": 48.9584,
        "lon": 0.8936,
        "zoom": 14,
    },
    {
        "id": "madrid_residential",
        "name": "Madrid Suburbs, Spain",
        "region": "Europe",
        "expected_hint": "Residential",
        "lat": 40.4116,
        "lon": -3.8530,
        "zoom": 14,
    },
    {
        "id": "lake_constance",
        "name": "Lake Constance, Germany",
        "region": "Europe",
        "expected_hint": "Sea / Lake",
        "lat": 47.6200,
        "lon": 9.3800,
        "zoom": 13,
    },
    {
        "id": "bavaria_crops",
        "name": "Bavaria Farmland, Germany",
        "region": "Europe",
        "expected_hint": "Annual Crop",
        "lat": 48.4550,
        "lon": 11.7550,
        "zoom": 14,
    },
    {
        "id": "rhine_river",
        "name": "Rhine River Valley, Germany",
        "region": "Europe",
        "expected_hint": "River",
        "lat": 50.1450,
        "lon": 7.7210,
        "zoom": 14,
    },
    {
        "id": "nile_delta_egypt",
        "name": "Nile Delta, Egypt",
        "region": "Egypt",
        "expected_hint": "Agriculture (Domain Shift Test)",
        "lat": 30.8050,
        "lon": 30.9550,
        "zoom": 14,
    },
    {
        "id": "cairo_nile_egypt",
        "name": "Cairo & Nile, Egypt",
        "region": "Egypt",
        "expected_hint": "Urban / River (Domain Shift Test)",
        "lat": 30.0444,
        "lon": 31.2357,
        "zoom": 14,
    },
    {
        "id": "alexandria_coast_egypt",
        "name": "Alexandria Coast, Egypt",
        "region": "Egypt",
        "expected_hint": "Sea / Urban (Domain Shift Test)",
        "lat": 31.2350,
        "lon": 29.9200,
        "zoom": 13,
    },
]

_gdal_configured = False
_gdal_lock = threading.Lock()
_scene_cache: dict[tuple[float, float, int, int], tuple[float, list[dict[str, Any]]]] = {}
_cache_lock = threading.Lock()
_SCENE_CACHE_TTL_SECONDS = 900.0


class SatelliteFetchError(RuntimeError):
    """Raised when fetching live Sentinel-2 data fails."""


class NoSceneFoundError(SatelliteFetchError):
    """Raised when no usable cloud-free Sentinel-2 scene covers the requested point."""


@dataclass
class SatellitePatchResult:
    calibrated_toa: np.ndarray  # (13, 64, 64) float32 calibrated for EuroSAT-MS L1C model
    raw_boa: np.ndarray  # (13, 64, 64) float32 surface reflectance (L2A)
    bounds: list[list[float]]  # [[south, west], [north, east]] WGS-84
    center: list[float]  # [lat, lon]
    crs_epsg: str
    utm_bounds: tuple[float, float, float, float]
    scene_meta: dict[str, Any]


@dataclass
class SatelliteGridCell:
    row: int
    col: int
    calibrated_toa: np.ndarray
    raw_boa: np.ndarray
    bounds: list[list[float]]
    center: list[float]


@dataclass
class SatelliteGridResult:
    grid_size: int
    bounds: list[list[float]]
    center: list[float]
    full_raw_boa: np.ndarray  # (13, grid*64, grid*64)
    cells: list[SatelliteGridCell]
    scene_meta: dict[str, Any]


def configure_gdal_env() -> None:
    """Apply safe, fast GDAL HTTP & VSI cache settings once per process."""
    global _gdal_configured
    if _gdal_configured:
        return
    with _gdal_lock:
        if _gdal_configured:
            return
        defaults = {
            "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
            "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".tif",
            "GDAL_HTTP_UNSAFESSL": "YES",  # Avoid Windows Schannel incomplete chain errors on S3
            "GDAL_HTTP_TIMEOUT": "60",
            "GDAL_HTTP_CONNECTTIMEOUT": "20",
            "GDAL_HTTP_MAX_RETRY": "4",
            "GDAL_HTTP_RETRY_DELAY": "1",
            "VSI_CACHE": "TRUE",
            "VSI_CACHE_SIZE": "268435456",  # 256 MB RAM tile cache for instant nearby clicks
        }
        for key, value in defaults.items():
            os.environ.setdefault(key, value)
        _gdal_configured = True


def _load_b10_clear_sky_mean() -> float:
    stats_path = SPLIT_DIR / "normalization_stats.json"
    if stats_path.is_file():
        try:
            data = json.loads(stats_path.read_text(encoding="utf-8"))
            means = data.get("mean", [])
            if len(means) >= 10:
                return float(means[9])
        except (OSError, json.JSONDecodeError, ValueError):
            pass
    return 12.1


def apply_boa_to_toa_calibration(raw_boa: np.ndarray) -> np.ndarray:
    """Convert Sentinel-2 L2A (BOA) reflectance stack to approximate L1C (TOA) for EuroSAT-MS."""
    calibrated = raw_boa.astype(np.float32, copy=False) * _BOA_TO_TOA_TAU + _BOA_TO_TOA_PATH
    return np.clip(calibrated, 0.0, 65535.0).astype(np.float32)


def _validate_lat_lon(lat: float, lon: float) -> tuple[float, float]:
    if not np.isfinite(lat) or not np.isfinite(lon):
        raise ValueError("Latitude and longitude must be finite numbers.")
    if not (-82.0 <= lat <= 82.0):
        raise ValueError("Latitude must be between -82 and 82 degrees (Sentinel-2 coverage).")
    if not (-180.0 <= lon <= 180.0):
        raise ValueError("Longitude must be between -180 and 180 degrees.")
    return float(lat), float(lon)


def _is_europe_domain(lat: float, lon: float) -> bool:
    return (34.0 <= lat <= 71.0) and (-11.0 <= lon <= 35.0)


_pc_token_cache: dict[str, Any] = {"token": None, "fetched_at": 0.0}


def _http_json(
    url: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 20,
    retries: int = 4,
) -> dict[str, Any]:
    """Perform resilient HTTP GET/POST JSON request with retry on transient DNS/network blips."""
    data_bytes = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Accept": "application/geo+json, application/json",
        "User-Agent": "Sentinel2-LandCover-DEPI/2.5",
    }
    if data_bytes is not None:
        headers["Content-Type"] = "application/json"

    last_exc: Exception | None = None
    for attempt in range(retries):
        req = urllib.request.Request(url, data=data_bytes, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            last_exc = exc
            if exc.code in (429, 500, 502, 503, 504) and attempt < retries - 1:
                time.sleep(0.7 * (2**attempt))
                continue
            raise SatelliteFetchError(
                f"Sentinel-2 catalog search failed with HTTP {exc.code}."
            ) from exc
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_exc = exc
            if attempt < retries - 1:
                time.sleep(0.6 * (2**attempt))
                continue

    reason = getattr(last_exc, "reason", str(last_exc))
    raise SatelliteFetchError(
        f"Network/DNS error reaching Sentinel-2 catalog ({reason}). "
        "Please check your internet connection and retry, or use GeoTIFF Studio offline."
    ) from last_exc


def _get_pc_sas_token() -> str:
    now = time.time()
    with _cache_lock:
        cached = _pc_token_cache.get("token")
        if cached and (now - float(_pc_token_cache.get("fetched_at", 0.0))) < 1200.0:
            return str(cached)
    body = _http_json(PC_SAS_TOKEN_URL, payload=None, timeout=15, retries=3)
    token = body.get("token")
    if not token:
        raise SatelliteFetchError("Microsoft Planetary Computer did not return a SAS token.")
    with _cache_lock:
        _pc_token_cache["token"] = token
        _pc_token_cache["fetched_at"] = time.time()
    return str(token)


def _stac_post(
    payload: dict[str, Any],
    timeout: int = 20,
    url: str = STAC_SEARCH_URL,
) -> list[dict[str, Any]]:
    body = _http_json(url, payload=payload, timeout=timeout, retries=4)
    return list(body.get("features", []))


def _search_provider(
    provider: str,
    url: str,
    bbox: list[float],
    date_range: str,
    max_cloud_cover: float,
    limit: int,
) -> list[dict[str, Any]]:
    cloud_caps = [float(max_cloud_cover)]
    if max_cloud_cover < 35.0:
        cloud_caps.append(35.0)
    if max_cloud_cover < 80.0:
        cloud_caps.append(80.0)

    band_map = EUROSAT_L2A_BAND_MAP if provider == "aws" else _PC_BAND_MAP
    required_keys = [key for _, _, key in band_map if key is not None]

    for cap in cloud_caps:
        query: dict[str, Any] = {"eo:cloud_cover": {"lte": cap}}
        if provider == "aws":
            query["s2:nodata_pixel_percentage"] = {"lte": 30}
        payload = {
            "collections": ["sentinel-2-l2a"],
            "bbox": bbox,
            "datetime": date_range,
            "query": query,
            "sortby": [{"field": "properties.eo:cloud_cover", "direction": "asc"}],
            "limit": limit,
        }
        features = _stac_post(payload, url=url)
        valid = [
            feat
            for feat in features
            if all(key in feat.get("assets", {}) for key in required_keys)
        ]
        if valid:
            for feat in valid:
                feat["_provider"] = provider
            return valid
    return []


def search_sentinel2_scenes(
    lat: float,
    lon: float,
    max_cloud_cover: float = 15.0,
    months_back: int = 18,
    limit: int = 6,
) -> list[dict[str, Any]]:
    """Search AWS Earth Search (with automatic failover to Microsoft Planetary Computer)."""
    lat, lon = _validate_lat_lon(lat, lon)
    cache_key = (round(lat, 2), round(lon, 2), int(round(max_cloud_cover)), int(months_back))
    now = time.time()
    with _cache_lock:
        cached = _scene_cache.get(cache_key)
        if cached and (now - cached[0]) < _SCENE_CACHE_TTL_SECONDS:
            return cached[1]

    end_dt = datetime.now(timezone.utc)
    start_dt = end_dt - timedelta(days=max(30, int(months_back) * 30))
    date_range = f"{start_dt.strftime('%Y-%m-%dT00:00:00Z')}/{end_dt.strftime('%Y-%m-%dT23:59:59Z')}"
    delta = 0.005
    bbox = [lon - delta, lat - delta, lon + delta, lat + delta]

    valid: list[dict[str, Any]] = []
    errors: list[str] = []
    for provider, url in (("aws", STAC_SEARCH_URL), ("planetary_computer", PC_STAC_SEARCH_URL)):
        try:
            valid = _search_provider(provider, url, bbox, date_range, max_cloud_cover, limit)
            if valid:
                break
        except SatelliteFetchError as exc:
            errors.append(f"{provider}: {exc}")

    if not valid:
        if errors:
            raise SatelliteFetchError(errors[0])
        raise NoSceneFoundError(
            f"No clear Sentinel-2 L2A scenes found near ({lat:.4f}, {lon:.4f}) "
            f"within the last {months_back} months (possibly open ocean outside Sentinel-2 tiles)."
        )

    # Prefer warm-season scenes (May-Sep in Northern Hemisphere) when cloud cover is similarly low
    def _scene_score(feat: dict[str, Any]) -> tuple[float, float]:
        props = feat.get("properties", {})
        cloud = float(props.get("eo:cloud_cover", 100.0))
        dt_str = str(props.get("datetime", ""))
        month = int(dt_str[5:7]) if len(dt_str) >= 7 and dt_str[5:7].isdigit() else 6
        season_penalty = 0.0
        if lat >= 25.0 and month not in (5, 6, 7, 8, 9):
            season_penalty = 4.0
        return (cloud + season_penalty, cloud)

    valid.sort(key=_scene_score)

    with _cache_lock:
        if len(_scene_cache) > 64:
            _scene_cache.clear()
        _scene_cache[cache_key] = (now, valid)
    return valid


def _read_multiband_window(
    scene: dict[str, Any],
    lat: float,
    lon: float,
    span_meters: float,
    out_pixels: int,
) -> tuple[np.ndarray, str, tuple[float, float, float, float], list[list[float]]]:
    """Read a single square (out_pixels x out_pixels) 13-band window from a Sentinel-2 L2A scene."""
    configure_gdal_env()
    provider = scene.get("_provider", "aws")
    band_map = EUROSAT_L2A_BAND_MAP if provider == "aws" else _PC_BAND_MAP
    ref_key = "red" if provider == "aws" else "B04"
    assets = scene["assets"]
    b10_mean = _load_b10_clear_sky_mean()
    sas_token = _get_pc_sas_token() if provider == "planetary_computer" else None

    def _sign(href: str) -> str:
        if not sas_token:
            return href
        sep = "&" if "?" in href else "?"
        return f"{href}{sep}{sas_token}"

    # Open reference 10m band once to determine native UTM CRS and exact center coordinates
    red_href = _sign(assets[ref_key]["href"])
    try:
        with rasterio.open(red_href) as ref_src:
            src_crs = ref_src.crs
            xs, ys = warp_transform("EPSG:4326", src_crs, [lon], [lat])
            cx, cy = float(xs[0]), float(ys[0])
    except Exception as exc:
        raise SatelliteFetchError(f"Failed to open Sentinel-2 reference band: {exc}") from exc

    half = span_meters / 2.0
    left, bottom, right, top = cx - half, cy - half, cx + half, cy + half
    wgs_left, wgs_bottom, wgs_right, wgs_top = transform_bounds(
        src_crs, "EPSG:4326", left, bottom, right, top
    )
    wgs_bounds = [[float(wgs_bottom), float(wgs_left)], [float(wgs_top), float(wgs_right)]]

    # Planetary Computer PB04+ scenes (post-2022-01-25) store +1000 radiometric offset in raw DN
    dt_str = str(scene.get("properties", {}).get("datetime", ""))[:10]
    needs_pb04_offset = provider == "planetary_computer" and dt_str >= "2022-01-25"

    def _read_one(band_spec: tuple[int, str, str | None]) -> tuple[int, np.ndarray]:
        idx, _name, asset_key = band_spec
        if asset_key is None:
            return idx, np.full((out_pixels, out_pixels), b10_mean, dtype=np.float32)
        href = _sign(assets[asset_key]["href"])
        last_exc: Exception | None = None
        for attempt in range(3):
            try:
                with rasterio.open(href) as src:
                    win = window_from_bounds(left, bottom, right, top, src.transform)
                    arr = src.read(
                        1,
                        window=win,
                        out_shape=(out_pixels, out_pixels),
                        resampling=Resampling.bilinear,
                        boundless=True,
                        fill_value=0,
                    ).astype(np.float32)
                    if needs_pb04_offset:
                        arr = np.where(arr > 0.0, np.maximum(arr - 1000.0, 0.0), 0.0)
                    return idx, arr
            except Exception as exc:
                last_exc = exc
                time.sleep(0.8 * (attempt + 1))
        raise SatelliteFetchError(
            f"Failed to read Sentinel-2 band '{asset_key}' after 3 attempts: {last_exc}"
        )

    stack = np.zeros((13, out_pixels, out_pixels), dtype=np.float32)
    with ThreadPoolExecutor(max_workers=6) as executor:
        for idx, arr in executor.map(_read_one, band_map):
            stack[idx] = arr

    crs_label = src_crs.to_string() if src_crs else "EPSG:4326"
    return stack, crs_label, (left, bottom, right, top), wgs_bounds


def _build_scene_meta(
    scene: dict[str, Any],
    lat: float,
    lon: float,
    fetch_seconds: float,
    crs_epsg: str,
) -> dict[str, Any]:
    props = scene.get("properties", {})
    in_europe = _is_europe_domain(lat, lon)
    domain_note = (
        None
        if in_europe
        else (
            "Location is outside EuroSAT-MS's European training region. "
            "Predictions use live Sentinel-2 data with BOA->TOA calibration, "
            "but regional domain shift (e.g. arid soil/architecture) may affect confidence."
        )
    )
    return {
        "scene_id": scene.get("id", "unknown"),
        "acquired_at": str(props.get("datetime", ""))[:10],
        "cloud_cover": round(float(props.get("eo:cloud_cover", 0.0)), 1),
        "platform": str(props.get("platform", "sentinel-2")).upper(),
        "mgrs_tile": (
            f"{props.get('mgrs:utm_zone', '')}"
            f"{props.get('mgrs:latitude_band', '')}"
            f"{props.get('mgrs:grid_square', '')}"
        )
        or None,
        "crs": crs_epsg,
        "source": (
            "Microsoft Planetary Computer (Sentinel-2 L2A COG)"
            if scene.get("_provider") == "planetary_computer"
            else "AWS Earth Search (Sentinel-2 L2A COG)"
        ),
        "calibration_mode": "BOA (L2A) -> TOA (L1C) radiative transfer",
        "fetch_seconds": round(fetch_seconds, 2),
        "in_europe_domain": in_europe,
        "domain_note": domain_note,
    }


def _zero_pixel_fraction(stack: np.ndarray) -> float:
    # Check visible + NIR bands (B2, B3, B4, B8) for nodata black borders
    core = stack[[1, 2, 3, 7]]
    zero_mask = np.all(core <= 0.0, axis=0)
    return float(zero_mask.mean())


def fetch_patch_from_coords(
    lat: float,
    lon: float,
    max_cloud_cover: float = 15.0,
    months_back: int = 18,
) -> SatellitePatchResult:
    """Fetch a live 64x64 (640m x 640m) Sentinel-2 patch centered at (lat, lon)."""
    started = time.perf_counter()
    lat, lon = _validate_lat_lon(lat, lon)
    scenes = search_sentinel2_scenes(
        lat, lon, max_cloud_cover=max_cloud_cover, months_back=months_back, limit=6
    )

    chosen_stack: np.ndarray | None = None
    chosen_scene: dict[str, Any] | None = None
    chosen_crs = "EPSG:4326"
    chosen_utm = (0.0, 0.0, 0.0, 0.0)
    chosen_bounds: list[list[float]] = [[lat, lon], [lat, lon]]

    last_read_error: SatelliteFetchError | None = None
    for scene in scenes[:3]:
        try:
            stack, crs_epsg, utm_bounds, wgs_bounds = _read_multiband_window(
                scene, lat, lon, span_meters=PATCH_METERS, out_pixels=PATCH_PIXELS
            )
        except SatelliteFetchError as exc:
            last_read_error = exc
            continue
        chosen_stack = stack
        chosen_scene = scene
        chosen_crs = crs_epsg
        chosen_utm = utm_bounds
        chosen_bounds = wgs_bounds
        if _zero_pixel_fraction(stack) < 0.15:
            break

    if chosen_stack is None or chosen_scene is None:
        if last_read_error is not None:
            raise last_read_error
        raise NoSceneFoundError("Could not extract valid pixels from any Sentinel-2 scene.")

    if _zero_pixel_fraction(chosen_stack) > 0.85:
        raise NoSceneFoundError(
            "Selected coordinate falls inside a NoData edge of available Sentinel-2 granules. "
            "Try clicking slightly inland or nearby."
        )

    calibrated = apply_boa_to_toa_calibration(chosen_stack)
    elapsed = time.perf_counter() - started
    scene_meta = _build_scene_meta(chosen_scene, lat, lon, elapsed, chosen_crs)
    return SatellitePatchResult(
        calibrated_toa=calibrated,
        raw_boa=chosen_stack,
        bounds=chosen_bounds,
        center=[lat, lon],
        crs_epsg=chosen_crs,
        utm_bounds=chosen_utm,
        scene_meta=scene_meta,
    )


def fetch_grid_from_coords(
    lat: float,
    lon: float,
    grid_size: int = 3,
    max_cloud_cover: float = 15.0,
    months_back: int = 18,
) -> SatelliteGridResult:
    """Fetch an N x N contiguous grid of 64x64 Sentinel-2 patches in ONE fast band pass."""
    if grid_size not in (2, 3, 4):
        raise ValueError("grid_size must be 2, 3, or 4.")
    started = time.perf_counter()
    lat, lon = _validate_lat_lon(lat, lon)
    scenes = search_sentinel2_scenes(
        lat, lon, max_cloud_cover=max_cloud_cover, months_back=months_back, limit=6
    )

    span_meters = PATCH_METERS * grid_size
    out_pixels = PATCH_PIXELS * grid_size

    chosen_stack: np.ndarray | None = None
    chosen_scene: dict[str, Any] | None = None
    chosen_crs = "EPSG:4326"
    chosen_utm = (0.0, 0.0, 0.0, 0.0)
    chosen_bounds: list[list[float]] = [[lat, lon], [lat, lon]]

    last_read_error: SatelliteFetchError | None = None
    for scene in scenes[:3]:
        try:
            stack, crs_epsg, utm_bounds, wgs_bounds = _read_multiband_window(
                scene, lat, lon, span_meters=span_meters, out_pixels=out_pixels
            )
        except SatelliteFetchError as exc:
            last_read_error = exc
            continue
        chosen_stack = stack
        chosen_scene = scene
        chosen_crs = crs_epsg
        chosen_utm = utm_bounds
        chosen_bounds = wgs_bounds
        if _zero_pixel_fraction(stack) < 0.20:
            break

    if chosen_stack is None or chosen_scene is None:
        if last_read_error is not None:
            raise last_read_error
        raise NoSceneFoundError("Could not extract valid grid pixels from Sentinel-2.")

    if _zero_pixel_fraction(chosen_stack) > 0.85:
        raise NoSceneFoundError(
            "Selected area falls inside a NoData edge of available Sentinel-2 granules. "
            "Try clicking slightly inland or nearby."
        )

    left, bottom, right, top = chosen_utm
    cells: list[SatelliteGridCell] = []
    # Row 0 is northernmost (top of image); col 0 is westernmost (left of image)
    for row in range(grid_size):
        y0 = row * PATCH_PIXELS
        y1 = y0 + PATCH_PIXELS
        cell_top = top - row * PATCH_METERS
        cell_bottom = cell_top - PATCH_METERS
        for col in range(grid_size):
            x0 = col * PATCH_PIXELS
            x1 = x0 + PATCH_PIXELS
            cell_left = left + col * PATCH_METERS
            cell_right = cell_left + PATCH_METERS
            w_l, w_b, w_r, w_t = transform_bounds(
                chosen_crs, "EPSG:4326", cell_left, cell_bottom, cell_right, cell_top
            )
            raw_cell = chosen_stack[:, y0:y1, x0:x1].copy()
            cal_cell = apply_boa_to_toa_calibration(raw_cell)
            cells.append(
                SatelliteGridCell(
                    row=row,
                    col=col,
                    calibrated_toa=cal_cell,
                    raw_boa=raw_cell,
                    bounds=[[float(w_b), float(w_l)], [float(w_t), float(w_r)]],
                    center=[float((w_b + w_t) / 2.0), float((w_l + w_r) / 2.0)],
                )
            )

    elapsed = time.perf_counter() - started
    scene_meta = _build_scene_meta(chosen_scene, lat, lon, elapsed, chosen_crs)
    return SatelliteGridResult(
        grid_size=grid_size,
        bounds=chosen_bounds,
        center=[lat, lon],
        full_raw_boa=chosen_stack,
        cells=cells,
        scene_meta=scene_meta,
    )


def fetch_patch_geotiff_bytes(
    lat: float,
    lon: float,
    max_cloud_cover: float = 15.0,
    months_back: int = 18,
) -> tuple[bytes, dict[str, Any]]:
    """Fetch a live Sentinel-2 patch and encode it as a EuroSAT-compatible 13-band uint16 GeoTIFF."""
    patch = fetch_patch_from_coords(
        lat, lon, max_cloud_cover=max_cloud_cover, months_back=months_back
    )
    arr_uint16 = np.clip(np.round(patch.calibrated_toa), 0, 65535).astype(np.uint16)
    left, bottom, right, top = patch.utm_bounds
    geo_transform = transform_from_bounds(left, bottom, right, top, PATCH_PIXELS, PATCH_PIXELS)

    with MemoryFile() as mem:
        with mem.open(
            driver="GTiff",
            height=PATCH_PIXELS,
            width=PATCH_PIXELS,
            count=13,
            dtype="uint16",
            crs=patch.crs_epsg,
            transform=geo_transform,
        ) as dst:
            dst.write(arr_uint16)
        tif_bytes = mem.read()
    return tif_bytes, patch.scene_meta
