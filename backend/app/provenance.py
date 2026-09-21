"""Serializable provenance records for operational artifacts."""

from datetime import date, datetime
from typing import Iterable

from pydantic import BaseModel

from .ingestion import SourceObservation


class ProvenanceRecord(BaseModel):
    observation_date: date
    processed_at: datetime
    sources: list[SourceObservation]
    coverage: dict[str, float]
    units: dict[str, str]
    preprocessing_version: str
    checkpoint_version: str


def build_provenance(
    observation_date: date,
    processed_at: datetime,
    observations: Iterable[SourceObservation],
    preprocessing_version: str,
    checkpoint_version: str,
) -> ProvenanceRecord:
    sources = list(observations)
    return ProvenanceRecord(
        observation_date=observation_date,
        processed_at=processed_at,
        sources=sources,
        coverage={item.source: item.coverage for item in sources},
        units={item.source: item.units for item in sources},
        preprocessing_version=preprocessing_version,
        checkpoint_version=checkpoint_version,
    )
