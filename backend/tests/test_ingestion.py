from datetime import date, datetime, timedelta, timezone

from backend.app.ingestion import (
    SourceObservation,
    assess_sources,
    run_daily,
)


def observation(name="sst", *, available=True, coverage=1.0, age_hours=0):
    now = datetime.now(timezone.utc)
    return SourceObservation(
        source=name,
        observation_date=date(2024, 1, 2),
        retrieved_at=now - timedelta(hours=age_hours),
        available=available,
        coverage=coverage,
        units="degree_Celsius",
    )


def test_source_statuses_cover_ready_degraded_and_blocked():
    assert assess_sources([observation()]).status == "ready"
    assert assess_sources([observation(coverage=0.8)]).status == "degraded"
    assert assess_sources([observation(available=False)]).status == "blocked"


def test_stale_source_is_reported_as_degraded():
    report = assess_sources([observation(age_hours=72)])

    assert report.status == "degraded"
    assert report.stale_sources == ["sst"]


def test_failed_run_preserves_existing_valid_manifest(tmp_path):
    output = tmp_path / "daily"
    output.mkdir()
    existing = output / "2024-01-02.json"
    existing.write_text('{"status":"ready","run_id":"old"}', encoding="utf-8")

    result = run_daily(
        date(2024, 1, 2),
        adapters=[lambda _: observation(available=False)],
        output_dir=output,
    )

    assert result.status == "blocked"
    assert result.preserved_artifact is True
    assert existing.read_text(encoding="utf-8") == '{"status":"ready","run_id":"old"}'
