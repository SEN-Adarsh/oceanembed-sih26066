from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_health_and_dates_are_json_safe():
    health = client.get("/health")
    dates = client.get("/api/dates")

    assert health.status_code == 200
    assert health.json()["status"] == "ok"
    assert dates.status_code == 200
    assert "2024-01-01" in dates.json()["prediction_dates"]
    assert dates.json()["latest_prediction_date"] == "2024-12-31"


def test_field_rejects_invalid_depth_and_profile_coordinates():
    field = client.get("/api/fields/2024-01-01", params={"depth": 15})
    profile = client.get(
        "/api/profile/2024-01-01", params={"lat": 4.0, "lon": 70.0}
    )

    assert field.status_code == 400
    assert profile.status_code == 400


def test_reference_only_date_cannot_be_presented_as_oceanembed_prediction():
    field = client.get("/api/fields/2023-07-31", params={"depth": 125})
    profile = client.get("/api/profile/2023-07-31", params={"lat": 18, "lon": 88})

    assert field.status_code == 404
    assert profile.status_code == 404


def test_historical_endpoints_expose_explicit_operational_boundaries():
    status = client.get("/api/status/latest")
    indicators = client.get("/api/indicators/2024-01-01")
    validation = client.get("/api/validation")
    events = client.get("/api/events")

    assert status.status_code == 200
    assert status.json()["status"] == "blocked"
    assert status.json()["historical_replay_available"] is True
    assert indicators.status_code == 200
    assert indicators.json()["mode"] == "historical"
    assert validation.status_code == 200
    assert events.status_code == 200


def test_historical_field_does_not_mislabel_reference_target_as_prediction():
    field = client.get("/api/fields/2024-01-01", params={"depth": 125})
    reference = client.get(
        "/api/fields/2024-01-01",
        params={"depth": 125, "layer": "reference_temperature"},
    )

    assert field.status_code == 200
    assert field.json()["field"] == "temperature"
    assert "OceanEmbed" in field.json()["manifest"]["source_status"]
    assert reference.status_code == 200
    assert reference.json()["field"] == "reference_temperature"
    assert "GLORYS" in reference.json()["manifest"]["source_status"]


def test_event_detail_exposes_real_case_study_timeline():
    response = client.get("/api/events/remal", params={"depth": 125})

    assert response.status_code == 200
    payload = response.json()
    assert payload["id"] == "remal"
    assert payload["mode"] == "historical"
    assert len(payload["timeline"]) == 30
    assert payload["timeline"][0]["rmse_c"] is not None
    assert len(payload["snapshots"]) == 3


def test_profile_exposes_prediction_reference_and_rmse():
    response = client.get(
        "/api/profile/2024-05-31",
        params={"lat": 18, "lon": 88},
    )

    assert response.status_code == 200
    payload = response.json()
    assert len(payload["temperature"]) == 15
    assert len(payload["reference_temperature"]) == 15
    assert payload["reference_source"] == "GLORYS_reference_target"
    assert payload["profile_rmse_c"] is not None
