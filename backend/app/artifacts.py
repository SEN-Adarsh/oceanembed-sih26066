"""Repository for immutable training and product artifacts."""

from datetime import date, datetime, timezone
import json
from pathlib import Path
from typing import Any

import numpy as np

from .config import Settings
from .models import (
    ArtifactStatus,
    ArtifactManifest,
    ArtifactMode,
    FieldResponse,
    ProfileResponse,
)


class InvalidArtifactRequest(ValueError):
    """Raised when a requested date, coordinate, depth, or field is invalid."""


class ArtifactNotFound(FileNotFoundError):
    """Raised when a requested artifact date is not available."""


class ArtifactRepository:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or Settings.from_env()
        try:
            self.stats = json.loads((self.settings.training_dir / "stats.json").read_text(encoding="utf-8"))
        except FileNotFoundError as exc:
            raise RuntimeError(f"training artifacts are unavailable: {self.settings.training_dir}") from exc
        masks = np.load(self.settings.training_dir / "masks.npz")
        self.depth_valid = np.asarray(masks["depth_valid"], dtype=bool)
        self.ocean = np.asarray(masks["ocean"], dtype=bool)
        self.depths = [float(value) for value in self.stats["ps_depths_m"]]
        grid = self.stats["grid"]
        self.lat = np.round(float(grid["lat0"]) + float(grid["dlat"]) * np.arange(int(grid["nlat"])), 8)
        self.lon = np.round(float(grid["lon0"]) + float(grid["dlon"]) * np.arange(int(grid["nlon"])), 8)
        self.y_mean = np.asarray(self.stats["y_mean"], dtype=np.float32)
        self.y_std = np.asarray(self.stats["y_std"], dtype=np.float32)
        self.prediction_product = self.settings.results_dir / "product" / "oceanembed_temp_2024.nc"
        self._prediction_dataset = None
        if self.prediction_product.exists():
            try:
                import xarray as xr

                self._prediction_dataset = xr.open_dataset(self.prediction_product, engine="netcdf4")
            except Exception:
                self._prediction_dataset = None
        self._years = sorted(
            int(path.stem.split("_")[1])
            for path in self.settings.training_dir.glob("Y_*.npy")
            if path.stem.split("_")[1].isdigit()
        )

    def list_dates(self) -> list[date]:
        dates: list[date] = []
        for year in self._years:
            start = np.datetime64(f"{year}-01-01")
            count = np.load(self.settings.training_dir / f"Y_{year}.npy", mmap_mode="r").shape[0]
            dates.extend(date.fromisoformat(str(start + np.timedelta64(index, "D"))) for index in range(count))
        return dates

    def list_prediction_dates(self) -> list[date]:
        if self._prediction_dataset is None:
            return []
        values = self._prediction_dataset["time"].values
        return [date.fromisoformat(str(value)[:10]) for value in values]

    def _parse_date(self, value: str | date) -> date:
        if isinstance(value, date):
            requested = value
        else:
            try:
                requested = date.fromisoformat(value)
            except ValueError as exc:
                raise InvalidArtifactRequest("date must use YYYY-MM-DD") from exc
        if requested not in set(self.list_dates()):
            raise ArtifactNotFound(f"no artifact is available for {requested.isoformat()}")
        return requested

    def _day_index(self, requested: date) -> int:
        return (requested - date(requested.year, 1, 1)).days

    def _array_for_date(self, requested: date) -> np.ndarray:
        path = self.settings.training_dir / f"Y_{requested.year}.npy"
        return np.load(path, mmap_mode="r") [self._day_index(requested)]

    def _prediction_for_date(self, requested: date) -> np.ndarray | None:
        if self._prediction_dataset is None or requested.year != 2024:
            return None
        try:
            return np.asarray(
                self._prediction_dataset["temperature"].sel(time=requested.isoformat()).values,
                dtype=np.float32,
            )
        except (KeyError, ValueError):
            return None

    def _manifest(self, requested: date, mode: ArtifactMode) -> ArtifactManifest:
        if mode == "historical":
            return ArtifactManifest(
                date=requested,
                mode=mode,
                status="ready",
                source_status="historical_replay",
                operational=False,
                observation_date=requested,
                processed_at=datetime.fromtimestamp(0, tz=timezone.utc),
                model_version=self.settings.model_version,
                preprocessing_version=self.settings.preprocessing_version,
                message="Immutable training artifact for historical replay; not live operational data.",
                depths_m=self.depths,
                grid=self.stats["grid"],
            )
        return ArtifactManifest(
            date=requested,
            mode=mode,
            status="blocked",
            source_status="operational_inputs_unavailable",
            operational=True,
            observation_date=None,
            processed_at=None,
            model_version=self.settings.model_version,
            preprocessing_version=self.settings.preprocessing_version,
            message="Live operational artifacts are blocked until source ingestion publishes a valid manifest.",
            depths_m=self.depths,
            grid=self.stats["grid"],
        )

    def get_manifest(self, value: str | date, mode: ArtifactMode = "historical") -> ArtifactManifest:
        requested = self._parse_date(value)
        return self._manifest(requested, mode)

    def latest_operational_status(self) -> ArtifactStatus:
        manifests = sorted(self.settings.operational_dir.glob("*.json"), reverse=True)
        for path in manifests:
            try:
                payload = json.loads(path.read_text(encoding="utf-8"))
                return ArtifactStatus.model_validate(
                    {
                        "status": payload.get("status", "blocked"),
                        "source_status": payload.get("source_status", "worker_manifest"),
                        "operational": True,
                        "observation_date": payload.get("observation_date"),
                        "processed_at": payload.get("processed_at"),
                        "model_version": payload.get("model_version", self.settings.model_version),
                        "preprocessing_version": payload.get("preprocessing_version", self.settings.preprocessing_version),
                        "message": payload.get("message"),
                    }
                )
            except (OSError, ValueError):
                continue
        return ArtifactStatus(
            status="blocked",
            source_status="operational_inputs_unavailable",
            operational=True,
            model_version=self.settings.model_version,
            preprocessing_version=self.settings.preprocessing_version,
            message="Live ingestion has not published a valid daily artifact. Historical replay remains available.",
        )

    def _validate_depth(self, depth: float) -> int:
        try:
            index = self.depths.index(float(depth))
        except (ValueError, TypeError) as exc:
            raise InvalidArtifactRequest(f"depth must be one of {self.depths}") from exc
        return index

    def _validate_mode(self, mode: ArtifactMode) -> None:
        if mode == "operational":
            raise ArtifactNotFound("operational artifact is not available")

    def _coordinate_index(self, value: float, coordinates: np.ndarray, name: str) -> int:
        try:
            number = float(value)
        except (TypeError, ValueError) as exc:
            raise InvalidArtifactRequest(f"{name} must be numeric") from exc
        if not np.isfinite(number) or number < coordinates[0] or number > coordinates[-1]:
            raise InvalidArtifactRequest(f"{name} must be within {coordinates[0]} and {coordinates[-1]}")
        return int(np.abs(coordinates - number).argmin())

    @staticmethod
    def _masked_values(values: np.ndarray, valid: np.ndarray) -> list[list[float | None]]:
        finite_valid = valid & np.isfinite(values)
        return [[float(item) if finite_valid[row, col] else None for col, item in enumerate(values[row])] for row in range(values.shape[0])]

    def load_field(self, value: str | date, depth: float, layer: str = "temperature", mode: ArtifactMode = "historical") -> FieldResponse:
        requested = self._parse_date(value)
        self._validate_mode(mode)
        if layer not in {"temperature", "reference_temperature"}:
            raise InvalidArtifactRequest("field must be temperature or reference_temperature")
        depth_index = self._validate_depth(depth)
        prediction = self._prediction_for_date(requested)
        if layer == "temperature" and prediction is None:
            raise ArtifactNotFound(
                f"no OceanEmbed prediction is available for {requested.isoformat()}; "
                "choose a date from the prediction archive or request reference_temperature explicitly"
            )
        if layer == "temperature" and prediction is not None:
            data = prediction[depth_index]
            field_name = "temperature"
            source_status = "OceanEmbed_prediction_product"
        else:
            data = np.asarray(self._array_for_date(requested)[depth_index], dtype=np.float32)
            field_name = "reference_temperature"
            source_status = "GLORYS_reference_target"
        valid = self.depth_valid[depth_index] & np.isfinite(data)
        if prediction is None or field_name == "reference_temperature":
            masked = np.where(valid, data * self.y_std[depth_index] + self.y_mean[depth_index], np.nan)
        else:
            masked = np.where(valid, data, np.nan)
        valid &= np.isfinite(masked)
        manifest = self._manifest(requested, mode)
        manifest.source_status = source_status
        return FieldResponse(
            date=requested,
            mode=mode,
            field=field_name,
            depth=self.depths[depth_index],
            units="degree_Celsius",
            lat=self.lat.tolist(),
            lon=self.lon.tolist(),
            values=self._masked_values(masked, valid),
            valid=valid.tolist(),
            confidence="high" if float(valid.mean()) >= 0.9 else "medium" if float(valid.mean()) >= 0.5 else "low",
            manifest=manifest,
        )

    def load_profile(self, value: str | date, lat: float, lon: float, mode: ArtifactMode = "historical") -> ProfileResponse:
        requested = self._parse_date(value)
        self._validate_mode(mode)
        lat_index = self._coordinate_index(lat, self.lat, "lat")
        lon_index = self._coordinate_index(lon, self.lon, "lon")
        prediction = self._prediction_for_date(requested)
        if prediction is None:
            raise ArtifactNotFound(
                f"no OceanEmbed prediction is available for {requested.isoformat()}"
            )
        raw = np.asarray(prediction[:, lat_index, lon_index], dtype=np.float32)
        values = raw
        valid = self.depth_valid[:, lat_index, lon_index] & np.isfinite(raw)
        valid &= np.isfinite(values)
        output = [float(item) if valid[index] else None for index, item in enumerate(values)]
        reference = np.asarray(self._array_for_date(requested)[:, lat_index, lon_index], dtype=np.float32)
        reference_values = reference * self.y_std + self.y_mean
        reference_valid = self.depth_valid[:, lat_index, lon_index] & np.isfinite(reference_values)
        reference_output = [
            float(item) if reference_valid[index] else None
            for index, item in enumerate(reference_values)
        ]
        comparison_valid = valid & reference_valid
        profile_rmse = (
            float(np.sqrt(np.mean((values[comparison_valid] - reference_values[comparison_valid]) ** 2)))
            if comparison_valid.any()
            else None
        )
        manifest = self._manifest(requested, mode)
        return ProfileResponse(
            date=requested,
            mode=mode,
            lat=float(self.lat[lat_index]),
            lon=float(self.lon[lon_index]),
            requested_lat=float(lat),
            requested_lon=float(lon),
            depths_m=self.depths,
            temperature=output,
            valid=valid.tolist(),
            reference_temperature=reference_output,
            reference_valid=reference_valid.tolist(),
            profile_rmse_c=profile_rmse,
            reference_source="GLORYS_reference_target",
            units="degree_Celsius",
            confidence="high" if float(valid.mean()) >= 0.9 else "medium" if float(valid.mean()) >= 0.5 else "low",
            manifest=manifest,
        )

    def raw_temperature(self, value: str | date, mode: ArtifactMode = "historical") -> tuple[np.ndarray, np.ndarray, ArtifactManifest]:
        requested = self._parse_date(value)
        self._validate_mode(mode)
        prediction = self._prediction_for_date(requested)
        if prediction is None:
            raise ArtifactNotFound(
                f"no OceanEmbed prediction is available for {requested.isoformat()}"
            )
        values = prediction
        valid = self.depth_valid & np.isfinite(values)
        return np.where(valid, values, np.nan), valid, self._manifest(requested, mode)
