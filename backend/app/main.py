"""FastAPI application for historical replay and operational status."""

from datetime import date, datetime, timedelta, timezone
from typing import Any

import numpy as np
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .artifacts import ArtifactNotFound, ArtifactRepository, InvalidArtifactRequest
from .config import Settings
from .indicators import confidence_layer, stratification_proxy, thermocline_depth
from .readiness import audit_readiness


def _json_safe(value: Any) -> Any:
    if isinstance(value, np.ndarray):
        return [_json_safe(item) for item in value.tolist()]
    if isinstance(value, (np.floating, np.integer)):
        return value.item()
    if isinstance(value, float) and not np.isfinite(value):
        return None
    if isinstance(value, dict):
        return {key: _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return value


settings = Settings.from_env()
repository = ArtifactRepository(settings)
app = FastAPI(title="OceanEmbed API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET"],
    allow_headers=["*"],
)


def _artifact_error(error: Exception) -> HTTPException:
    if isinstance(error, ArtifactNotFound):
        return HTTPException(status_code=404, detail=str(error))
    return HTTPException(status_code=400, detail=str(error))


@app.get("/health")
def health() -> dict[str, Any]:
    return {
        "status": "ok",
        "service": "oceanembed-api",
        "artifact_store": "available",
        "historical_replay": True,
        "operational_status": "blocked",
    }


@app.get("/api/dates")
def dates() -> dict[str, Any]:
    prediction_dates = repository.list_prediction_dates()
    reference_dates = repository.list_dates()
    return {
        "dates": [item.isoformat() for item in prediction_dates],
        "prediction_dates": [item.isoformat() for item in prediction_dates],
        "reference_dates": [item.isoformat() for item in reference_dates],
        "latest_prediction_date": prediction_dates[-1].isoformat() if prediction_dates else None,
        "latest_reference_date": reference_dates[-1].isoformat() if reference_dates else None,
        "mode": "historical",
    }


@app.get("/api/status/latest")
def latest_status() -> dict[str, Any]:
    return {
        **repository.latest_operational_status().model_dump(mode="json"),
        "historical_replay_available": True,
    }


@app.get("/api/readiness")
def readiness(requested_date: str | None = None) -> dict[str, Any]:
    target = date.fromisoformat(requested_date) if requested_date else None
    return audit_readiness(settings.root_dir, target)


@app.get("/api/fields/{requested_date}")
def field(
    requested_date: str,
    depth: float = Query(0.0),
    layer: str = Query("temperature"),
) -> dict[str, Any]:
    try:
        return repository.load_field(requested_date, depth, layer).model_dump(mode="json")
    except (ArtifactNotFound, InvalidArtifactRequest) as error:
        raise _artifact_error(error) from error


@app.get("/api/profile/{requested_date}")
def profile(
    requested_date: str,
    lat: float = Query(...),
    lon: float = Query(...),
) -> dict[str, Any]:
    try:
        return repository.load_profile(requested_date, lat, lon).model_dump(mode="json")
    except (ArtifactNotFound, InvalidArtifactRequest) as error:
        raise _artifact_error(error) from error


@app.get("/api/indicators/{requested_date}")
def indicators(requested_date: str) -> dict[str, Any]:
    try:
        values, valid, manifest = repository.raw_temperature(requested_date)
    except (ArtifactNotFound, InvalidArtifactRequest) as error:
        raise _artifact_error(error) from error
    profile_valid = valid.reshape(valid.shape[0], -1).mean(axis=1)
    mean_profile = np.nanmean(values.reshape(values.shape[0], -1), axis=1)
    return _json_safe(
        {
            "date": manifest.date,
            "mode": manifest.mode,
            "status": manifest.status,
            "units": "degree_Celsius",
            "depths_m": repository.depths,
            "mean_temperature": mean_profile,
            "thermocline_depth_m": thermocline_depth(mean_profile, np.asarray(repository.depths)),
            "stratification_proxy": stratification_proxy(mean_profile, np.asarray(repository.depths)),
            "confidence": confidence_layer(profile_valid >= 0.5),
            "valid_fraction_by_depth": profile_valid,
            "manifest": manifest.model_dump(mode="json"),
        }
    )


@app.get("/api/validation")
def validation() -> dict[str, Any]:
    sources = [settings.results_dir / "eval_glorys_2024.json", settings.results_dir / "eval_argo_model.json"]
    payload: dict[str, Any] = {"status": "available", "historical": True, "operational": False, "results": {}}
    for source in sources:
        if source.exists():
            import json

            payload["results"][source.stem] = json.loads(source.read_text(encoding="utf-8"))
    return payload


@app.get("/api/events")
def events() -> dict[str, Any]:
    source = settings.results_dir / "casestudy" / "casestudy_summary.json"
    if not source.exists():
        return {"events": [], "mode": "historical", "status": "unavailable"}
    import json

    summary = json.loads(source.read_text(encoding="utf-8"))
    return {
        "events": [
            {
                "id": event_id,
                "name": event_id.replace("_", " ").title(),
                "mode": "historical",
                "status": "ready",
                "summary": details,
            }
            for event_id, details in summary.items()
        ]
    }


@app.get("/api/events/{event_id}")
def event_detail(event_id: str, depth: float = Query(125.0)) -> dict[str, Any]:
    """Return a compact timeline and map slices for a stored case study."""
    source = settings.results_dir / "casestudy" / f"{event_id}.npz"
    if not source.exists():
        raise HTTPException(status_code=404, detail=f"event {event_id!r} is unavailable")
    try:
        depth_index = repository.depths.index(float(depth))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=f"depth must be one of {repository.depths}") from error
    data = np.load(source)
    depths = np.asarray(data["depths"], dtype=float)
    if depth_index >= len(depths):
        raise HTTPException(status_code=400, detail="event does not contain the requested depth")
    prediction = np.asarray(data["pred"][:, depth_index], dtype=float)
    reference = np.asarray(data["truth"][:, depth_index], dtype=float)
    days = np.asarray(data["days"], dtype=int)
    timeline = []
    for index, day_index in enumerate(days):
        pred = prediction[index]
        truth = reference[index]
        valid = np.isfinite(pred) & np.isfinite(truth)
        timeline.append({
            "date": (date(2024, 1, 1) + timedelta(days=int(day_index))).isoformat(),
            "day_of_year": int(day_index),
            "prediction_mean_c": float(np.nanmean(pred)),
            "reference_mean_c": float(np.nanmean(truth)),
            "rmse_c": float(np.sqrt(np.mean((pred[valid] - truth[valid]) ** 2))) if valid.any() else None,
        })
    selected = [0, len(days) // 2, len(days) - 1]
    return _json_safe({
        "id": event_id,
        "mode": "historical",
        "status": "ready",
        "depth": float(depths[depth_index]),
        "lat": np.asarray(data["lat"]).tolist(),
        "lon": np.asarray(data["lon"]).tolist(),
        "snapshots": [
            {"date": timeline[i]["date"], "prediction": prediction[i], "reference": reference[i]}
            for i in selected
        ],
        "timeline": timeline,
    })
