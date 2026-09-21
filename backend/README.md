# OceanEmbed API

Artifact-backed FastAPI service for the OceanEmbed product.

## Local Run

From the repository root:

```powershell
python -m uvicorn backend.app.main:app --reload --port 8000
```

Open `http://127.0.0.1:8000/docs` for the API explorer.

The service reads the existing local artifacts under `Datasets/training` and `results`. Set `OCEANEMBED_ROOT` when running from another directory.

Historical replay is available immediately. Operational status remains `blocked` until a same-day worker publishes a validated artifact and provenance manifest.

## Render Free

Create a Render Web Service from this repository. Render uses the root
`Dockerfile` and `.dockerignore`; the image contains only the compact API
artifacts required by the historical prototype.

The included `render.yaml` sets the free plan, Singapore region, Dockerfile,
health check, and `OCEANEMBED_ROOT=/app`. Render's free web services sleep
after inactivity, so the first request after a quiet period may take around a
minute to wake the service.

This deployment serves the generated historical product. It does not yet run
per-request PyTorch inference from `hybrid_checkpoint_best.pt`; operational
ingestion and checkpoint inference remain explicitly separate future work.
