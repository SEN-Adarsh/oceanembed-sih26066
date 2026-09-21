from datetime import date

import numpy as np
import pytest

from backend.app.artifacts import ArtifactRepository, InvalidArtifactRequest
from backend.app.config import Settings


@pytest.fixture()
def repository():
    return ArtifactRepository(Settings.from_env("D:/OceanEmbedd"))


def test_historical_manifest_is_explicitly_replay(repository):
    manifest = repository.get_manifest("2024-01-01", "historical")

    assert manifest.date == date(2024, 1, 1)
    assert manifest.mode == "historical"
    assert manifest.status == "ready"
    assert manifest.source_status == "historical_replay"
    assert manifest.operational is False


def test_latest_operational_status_reads_published_manifest(repository, tmp_path):
    settings = Settings.from_env("D:/OceanEmbedd")
    settings = settings.__class__(
        root_dir=settings.root_dir,
        training_dir=settings.training_dir,
        results_dir=settings.results_dir,
        checkpoint_dir=settings.checkpoint_dir,
        operational_dir=tmp_path / "operational",
        model_version=settings.model_version,
        preprocessing_version=settings.preprocessing_version,
    )
    settings.operational_dir.mkdir(parents=True, exist_ok=True)
    (settings.operational_dir / "2026-09-17.json").write_text(
        '{"status":"degraded","source_status":"sst_stale","observation_date":"2026-09-17",'
        '"processed_at":"2026-09-17T12:00:00Z","model_version":"test-model",'
        '"preprocessing_version":"test-prep","message":"stale SST"}',
        encoding="utf-8",
    )

    status = ArtifactRepository(settings).latest_operational_status()

    assert status.status == "degraded"
    assert status.source_status == "sst_stale"
    assert status.observation_date.isoformat() == "2026-09-17"


def test_invalid_depth_is_rejected(repository):
    with pytest.raises(InvalidArtifactRequest, match="depth"):
        repository.load_field("2024-01-01", 15, "temperature", "historical")


def test_field_metadata_and_mask_are_deterministic(repository):
    first = repository.load_field("2024-01-01", 100, "temperature", "historical")
    second = repository.load_field("2024-01-01", 100, "temperature", "historical")

    assert first.depth == 100
    assert first.values == second.values
    assert first.valid == second.valid
    values = np.asarray(first.values, dtype=float)
    valid = np.asarray(first.valid, dtype=bool)
    assert values.shape == (101, 241)
    assert np.isfinite(values[valid]).all()
    assert (valid | np.isnan(values)).all()


def test_prediction_archive_is_available(repository):
    dates = repository.list_prediction_dates()

    assert dates
    assert dates[0].isoformat() == "2024-01-01"
    assert dates[-1].isoformat() == "2024-12-31"
