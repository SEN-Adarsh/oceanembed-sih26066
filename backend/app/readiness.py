"""Operational source readiness audit for the 14-channel inference contract."""

from __future__ import annotations

from datetime import date, datetime, timezone
import json
from pathlib import Path
from typing import Any


CHANNEL_SOURCES = {
    "sst": ("OISST/OSTIA SST", "Datasets/oisst_full/oisst_nio_full_2026.nc"),
    "sss": ("SMAP/SMOS SSS", "Datasets/sss/sss_weekly_2015_2024.nc"),
    "sla": ("DUACS SLA", "Datasets/content/cmems_duacs/CMEMS_DUACS_SLA_NIO_1993_2026.nc"),
    "adt": ("DUACS ADT", "Datasets/content/cmems_duacs/CMEMS_DUACS_SLA_NIO_1993_2026.nc"),
    "ugos": ("DUACS geostrophic U", "Datasets/content/cmems_duacs/CMEMS_DUACS_SLA_NIO_1993_2026.nc"),
    "vgos": ("DUACS geostrophic V", "Datasets/content/cmems_duacs/CMEMS_DUACS_SLA_NIO_1993_2026.nc"),
    "uo": ("CMEMS/GLOBCURRENT U", "Datasets/CMEMS_Total_Currents_NIO_2024.nc"),
    "vo": ("CMEMS/GLOBCURRENT V", "Datasets/CMEMS_Total_Currents_NIO_2024.nc"),
    "u10": ("ERA5 U10", "Datasets/ERA5_Winds_NIO_2025.nc"),
    "v10": ("ERA5 V10", "Datasets/ERA5_Winds_NIO_2025.nc"),
    "bathy": ("ETOPO bathymetry", "Datasets/bathymetry/etopo2022_60s_nio.nc"),
    "land": ("Static land mask", "Datasets/training/masks.npz"),
    "sin_doy": ("Calendar encoding", None),
    "cos_doy": ("Calendar encoding", None),
}


def _coordinate_dates(path: Path) -> tuple[date | None, date | None]:
    if not path.exists():
        return None, None
    if path.suffix == ".npz":
        return None, None
    try:
        import xarray as xr

        with xr.open_dataset(path) as dataset:
            coordinate = next((name for name in ("time", "valid_time", "date") if name in dataset.coords), None)
            if coordinate is None or dataset.sizes.get(coordinate, 0) == 0:
                return None, None
            values = dataset[coordinate].values
            return date.fromisoformat(str(values[0])[:10]), date.fromisoformat(str(values[-1])[:10])
    except Exception:
        return None, None


def _status(latest: date | None, target: date, static: bool = False) -> str:
    if static:
        return "static"
    if latest is None:
        return "unavailable"
    age = (target - latest).days
    if age <= 0:
        return "fresh"
    if age <= 7:
        return "delayed"
    return "stale"


def audit_readiness(root: str | Path, target: date | None = None) -> dict[str, Any]:
    root_path = Path(root)
    requested = target or datetime.now(timezone.utc).date()
    files: dict[str, dict[str, Any]] = {}
    for channel, (source, relative_path) in CHANNEL_SOURCES.items():
        if relative_path is None:
            files[channel] = {
                "channel": channel,
                "source": source,
                "path": None,
                "status": "derived",
                "latest_date": requested.isoformat(),
                "coverage": 1.0,
            }
            continue
        path = root_path / relative_path
        first, latest = _coordinate_dates(path)
        files[channel] = {
            "channel": channel,
            "source": source,
            "path": relative_path,
            "status": _status(latest, requested, static=channel in {"bathy", "land"}),
            "first_date": first.isoformat() if first else None,
            "latest_date": latest.isoformat() if latest else None,
            "coverage": 1.0 if path.exists() else 0.0,
            "exists": path.exists(),
        }
    dynamic = [item for item in files.values() if item["channel"] not in {"bathy", "land", "sin_doy", "cos_doy"}]
    blockers = [item["channel"] for item in dynamic if item["status"] not in {"fresh", "derived"}]
    latest_dates = [item["latest_date"] for item in dynamic if item["latest_date"]]
    latest_common = min(latest_dates) if latest_dates else None
    return {
        "target_date": requested.isoformat(),
        "status": "ready" if not blockers else "blocked",
        "can_run_full_model": not blockers,
        "blockers": blockers,
        "latest_common_dynamic_date": latest_common,
        "message": "All dynamic channels cover the requested date." if not blockers else "Full 14-channel inference is blocked; the listed inputs are missing, delayed, or stale.",
        "channels": files,
        "contract": list(CHANNEL_SOURCES),
    }
