"""Live Sentinel-2 satellite imagery retrieval via public STAC COGs (AWS Earth Search)."""

from .stac_fetcher import (
    CLASS_COLORS,
    EUROSAT_L2A_BAND_MAP,
    MAP_PRESETS,
    NoSceneFoundError,
    SatelliteFetchError,
    SatelliteGridResult,
    SatellitePatchResult,
    apply_boa_to_toa_calibration,
    fetch_grid_from_coords,
    fetch_patch_from_coords,
    fetch_patch_geotiff_bytes,
    search_sentinel2_scenes,
)

__all__ = [
    "CLASS_COLORS",
    "EUROSAT_L2A_BAND_MAP",
    "MAP_PRESETS",
    "NoSceneFoundError",
    "SatelliteFetchError",
    "SatelliteGridResult",
    "SatellitePatchResult",
    "apply_boa_to_toa_calibration",
    "fetch_grid_from_coords",
    "fetch_patch_from_coords",
    "fetch_patch_geotiff_bytes",
    "search_sentinel2_scenes",
]
