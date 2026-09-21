"""Public API and artifact domain models."""

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


ArtifactMode = Literal["historical", "operational"]
OperationalStatus = Literal["ready", "degraded", "stale", "blocked"]


class ArtifactStatus(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: OperationalStatus
    source_status: str
    operational: bool
    observation_date: date | None = None
    processed_at: datetime | None = None
    model_version: str
    preprocessing_version: str
    message: str | None = None


class ArtifactManifest(ArtifactStatus):
    date: date
    mode: ArtifactMode
    available_fields: list[str] = Field(default_factory=lambda: ["temperature"])
    depths_m: list[float]
    grid: dict[str, float | int]


class FieldResponse(BaseModel):
    date: date
    mode: ArtifactMode
    field: str
    depth: float
    units: str
    lat: list[float]
    lon: list[float]
    values: list[list[float | None]]
    valid: list[list[bool]]
    confidence: str
    manifest: ArtifactManifest


class ProfileResponse(BaseModel):
    date: date
    mode: ArtifactMode
    lat: float
    lon: float
    requested_lat: float
    requested_lon: float
    depths_m: list[float]
    temperature: list[float | None]
    valid: list[bool]
    reference_temperature: list[float | None] | None = None
    reference_valid: list[bool] | None = None
    profile_rmse_c: float | None = None
    reference_source: str | None = None
    units: str
    confidence: str
    manifest: ArtifactManifest


class DailyRunStatus(BaseModel):
    date: date
    status: OperationalStatus
    run_id: str
    processed_at: datetime
    source_status: str
    stale_sources: list[str] = Field(default_factory=list)
    preserved_artifact: bool = False
    artifact_path: str | None = None
    message: str | None = None


class DailyArtifactManifest(BaseModel):
    date: date
    status: OperationalStatus
    observation_date: date
    processed_at: datetime
    source_observations: list[dict]
    model_version: str
    preprocessing_version: str
    checkpoint_version: str
