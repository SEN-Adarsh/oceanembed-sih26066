"""Operational source adapter and daily status contract."""

from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import tempfile
from typing import Callable, Protocol
from uuid import uuid4

from pydantic import BaseModel, Field

from .models import DailyArtifactManifest, DailyRunStatus, OperationalStatus


class SourceObservation(BaseModel):
    source: str
    observation_date: date
    retrieved_at: datetime
    available: bool
    coverage: float = Field(ge=0.0, le=1.0)
    units: str
    uri: str | None = None


class SourceAdapter(Protocol):
    def __call__(self, observation_date: date) -> SourceObservation: ...


class QualityReport(BaseModel):
    status: OperationalStatus
    observations: list[SourceObservation]
    stale_sources: list[str] = Field(default_factory=list)
    missing_sources: list[str] = Field(default_factory=list)
    message: str


def assess_sources(
    observations: list[SourceObservation],
    *,
    now: datetime | None = None,
    stale_after: timedelta = timedelta(hours=48),
) -> QualityReport:
    current = now or datetime.now(timezone.utc)
    stale = [item.source for item in observations if current - item.retrieved_at > stale_after]
    missing = [item.source for item in observations if not item.available]
    low_coverage = [item.source for item in observations if item.available and item.coverage < 0.95]
    if missing or not observations:
        status: OperationalStatus = "blocked"
        message = "Required upstream observations are unavailable."
    elif stale:
        status = "degraded"
        message = "One or more upstream observations are stale."
    elif low_coverage:
        status = "degraded"
        message = "One or more upstream observations have incomplete coverage."
    else:
        status = "ready"
        message = "All upstream observations passed the operational quality gate."
    return QualityReport(
        status=status,
        observations=observations,
        stale_sources=stale,
        missing_sources=missing,
        message=message,
    )


def run_daily(
    run_date: date,
    adapters: list[SourceAdapter],
    output_dir: str | Path,
    *,
    preprocessing_version: str = "operational-preprocess-v1",
    checkpoint_version: str = "hybrid_checkpoint_best.pt",
) -> DailyRunStatus:
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    processed_at = datetime.now(timezone.utc)
    run_id = uuid4().hex
    try:
        from .provenance import build_provenance

        observations = [adapter(run_date) for adapter in adapters]
        report = assess_sources(observations, now=processed_at)
        record = build_provenance(
            run_date,
            processed_at,
            observations,
            preprocessing_version,
            checkpoint_version,
        )
        manifest = DailyArtifactManifest(
            date=run_date,
            status=report.status,
            observation_date=run_date,
            processed_at=processed_at,
            source_observations=[item.model_dump(mode="json") for item in record.sources],
            model_version="OceanEmbedHybrid",
            preprocessing_version=preprocessing_version,
            checkpoint_version=checkpoint_version,
        )
        existing = output / f"{run_date.isoformat()}.json"
        if report.status == "blocked" and existing.exists():
            return DailyRunStatus(
                date=run_date,
                status=report.status,
                run_id=run_id,
                processed_at=processed_at,
                source_status="blocked",
                stale_sources=report.stale_sources,
                preserved_artifact=True,
                artifact_path=str(existing),
                message=report.message,
            )
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=output, delete=False) as handle:
            temporary = Path(handle.name)
            json.dump(manifest.model_dump(mode="json"), handle, indent=2)
        temporary.replace(existing)
        return DailyRunStatus(
            date=run_date,
            status=report.status,
            run_id=run_id,
            processed_at=processed_at,
            source_status=report.status,
            stale_sources=report.stale_sources,
            artifact_path=str(existing),
            message=report.message,
        )
    except Exception as exc:
        return DailyRunStatus(
            date=run_date,
            status="blocked",
            run_id=run_id,
            processed_at=processed_at,
            source_status="worker_error",
            preserved_artifact=(output / f"{run_date.isoformat()}.json").exists(),
            message=f"Daily run failed before publish: {exc}",
        )
