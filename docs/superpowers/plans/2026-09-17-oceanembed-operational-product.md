# OceanEmbed Operational Product Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a deployable OceanEmbed disaster-intelligence product with an artifact-backed FastAPI service, a Vercel-ready Next.js frontend, and a real-ingestion contract that preserves scientific provenance.

**Architecture:** Keep the existing PyTorch/research pipeline intact. Add a Python backend that serves immutable historical artifacts and operational metadata, a worker contract for same-day ingestion, and a separate TypeScript frontend that consumes compact JSON/PNG/NetCDF-facing endpoints. Historical 2024 replay is always available; operational data is explicitly marked ready, degraded, stale, or blocked.

**Tech Stack:** FastAPI, Pydantic, NumPy, xarray/netCDF4-compatible artifacts, Python; Next.js, React, TypeScript, CSS; pytest and TypeScript build checks.

**Spec:** `PROBLEM_STATEMENT.md` plus the approved architectural design in the conversation.

## Global Constraints

- Preserve the SIH26066 scope: NIO `5–30°N`, `45–105°E`, daily `0.25°`, 15 standard depths.
- Keep `OceanEmbedHybrid` as the current inference model; do not silently retrain or change the checkpoint contract.
- Never present a historical replay artifact as live operational data.
- Never silently replace missing upstream inputs with zeros or stale fields.
- Every operational result exposes observation date, processing time, source status, model version, and preprocessing version.
- Do not place PyTorch, checkpoints, or the 293 MB NetCDF product in the Vercel frontend bundle.
- Prefer ASCII source files and explicit error states.

---

### Task 1: Backend domain contract and artifact repository

**Files:**
- Create: `backend/requirements.txt`
- Create: `backend/app/__init__.py`
- Create: `backend/app/config.py`
- Create: `backend/app/models.py`
- Create: `backend/app/artifacts.py`
- Create: `backend/tests/test_artifacts.py`

**Interfaces:**
- Produces `ArtifactStatus`, `ArtifactManifest`, `FieldResponse`, and `ProfileResponse` Pydantic models.
- Produces `ArtifactRepository.list_dates()`, `get_manifest(date, mode)`, `load_field(date, depth, layer, mode)`, and `load_profile(date, lat, lon, mode)`.

- [ ] **Step 1: Write failing tests** for manifest status parsing, valid depth rejection, and deterministic repository metadata.
- [ ] **Step 2: Run `pytest backend/tests/test_artifacts.py -q` and confirm the imports/functions are missing.**
- [ ] **Step 3: Implement the typed models and repository against `Datasets/training`, `results/product`, `results/casestudy`, and `results/*.json`.
- [ ] **Step 4: Use `depth_valid` and finite values for all field/profile responses; never expose invalid land/deep cells as valid values.**
- [ ] **Step 5: Run the focused tests and confirm they pass.**

### Task 2: Indicators and API endpoints

**Files:**
- Create: `backend/app/indicators.py`
- Create: `backend/app/main.py`
- Create: `backend/tests/test_indicators.py`
- Create: `backend/tests/test_api.py`

**Interfaces:**
- Produces `temperature_anomaly()`, `thermocline_depth()`, `stratification_proxy()`, and `confidence_layer()`.
- Produces FastAPI routes `/health`, `/api/dates`, `/api/status/latest`, `/api/fields/{date}`, `/api/profile/{date}`, `/api/indicators/{date}`, `/api/validation`, and `/api/events`.

- [ ] **Step 1: Write failing unit tests** for anomaly dimensions, thermocline gradient selection, confidence categories, and invalid depth/coordinate responses.
- [ ] **Step 2: Run the focused tests and confirm the indicator/API behavior fails before implementation.**
- [ ] **Step 3: Implement indicators using the fixed 15-depth temperature contract and explicit unavailable values.**
- [ ] **Step 4: Implement the FastAPI app with CORS configuration and JSON-safe NumPy conversion.**
- [ ] **Step 5: Add historical replay manifests and event definitions without labeling them operational.**
- [ ] **Step 6: Run `pytest backend/tests -q` and verify all API tests pass.**

### Task 3: Operational ingestion contract and status worker

**Files:**
- Create: `backend/app/ingestion.py`
- Create: `backend/app/provenance.py`
- Create: `worker/__init__.py`
- Create: `worker/run_daily.py`
- Create: `backend/tests/test_ingestion.py`

**Interfaces:**
- Produces `SourceObservation`, `SourceAdapter`, `QualityReport`, `DailyRunStatus`, and `DailyArtifactManifest`.
- `run_daily(date, adapters, output_dir) -> DailyRunStatus` is idempotent and never overwrites a valid artifact with a failed run.

- [ ] **Step 1: Write failing tests** for ready/degraded/blocked status calculation, stale-source detection, and failed-run preservation.
- [ ] **Step 2: Run tests and confirm the contract is missing.**
- [ ] **Step 3: Implement adapter protocols and a local adapter that reads a canonical `.npz` or `.nc` field for development.**
- [ ] **Step 4: Implement provenance JSON with source dates, download times, coverage, units, preprocessing version, and checkpoint version.**
- [ ] **Step 5: Implement worker orchestration with atomic temporary output and final publish.**
- [ ] **Step 6: Run focused ingestion tests.**

### Task 4: Next.js frontend foundation and API client

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/tsconfig.json`
- Create: `frontend/next.config.ts`
- Create: `frontend/app/layout.tsx`
- Create: `frontend/app/page.tsx`
- Create: `frontend/app/globals.css`
- Create: `frontend/lib/api.ts`
- Create: `frontend/types/ocean.ts`

**Interfaces:**
- `api.ts` consumes `NEXT_PUBLIC_API_URL` and returns typed API payloads.
- Routes consume the backend endpoints without bundling model/data files.

- [ ] **Step 1: Create a minimal Next.js app with strict TypeScript and a production build script.**
- [ ] **Step 2: Add typed API interfaces for status, dates, fields, profiles, indicators, validation, and events.**
- [ ] **Step 3: Build an overview page that renders operational status and links to the analysis workflows.**
- [ ] **Step 4: Add responsive product styling with explicit ready/degraded/stale/blocked states.**
- [ ] **Step 5: Run `npm install` and `npm run build` from `frontend`.**

### Task 5: Ocean-state, events, validation, operations, and about pages

**Files:**
- Create: `frontend/app/ocean-state/page.tsx`
- Create: `frontend/app/events/page.tsx`
- Create: `frontend/app/events/[id]/page.tsx`
- Create: `frontend/app/validation/page.tsx`
- Create: `frontend/app/operations/page.tsx`
- Create: `frontend/app/about/page.tsx`
- Create: `frontend/components/FieldMap.tsx`
- Create: `frontend/components/ProfileChart.tsx`
- Create: `frontend/components/StatusBadge.tsx`
- Create: `frontend/components/MetricCard.tsx`

**Interfaces:**
- Ocean-state page consumes field/profile/indicator responses.
- Event page consumes event summary payloads and historical artifacts.
- Validation page consumes local evaluation JSON exposed through the API.

- [ ] **Step 1: Add a map component using a browser-safe canvas/SVG or lightweight plotting implementation; keep the first version dependency-light.**
- [ ] **Step 2: Add date/depth/layer controls and render valid masked fields with legends.**
- [ ] **Step 3: Add point profile and regional indicator cards.**
- [ ] **Step 4: Add event replay cards and before/during/after views.**
- [ ] **Step 5: Add validation, operations, provenance, and limitations pages.**
- [ ] **Step 6: Run a production frontend build and inspect all route compile errors.**

### Task 6: Integration verification and deployment metadata

**Files:**
- Create: `backend/README.md`
- Create: `frontend/README.md`
- Create: `docker-compose.yml`
- Create: `.env.example`
- Create: `vercel.json`
- Modify: `PROBLEM_STATEMENT.md` only if implementation facts need updating.

- [ ] **Step 1: Add local run commands for FastAPI and Next.js.**
- [ ] **Step 2: Add a compose configuration for the API and frontend development services without including large data files.**
- [ ] **Step 3: Verify the API health endpoint and frontend build against the local API URL.**
- [ ] **Step 4: Verify historical replay is labeled correctly and operational status is visible.**
- [ ] **Step 5: Run the complete backend test suite and frontend production build.**

## Self-Review

- SIH grid, depths, model contract, evaluation, independent validation, operational provenance, and explicit scope boundaries are covered by Tasks 1–6.
- No task requires Vercel to execute PyTorch or host large artifacts.
- Historical replay and operational mode remain separate.
- Missing-data behavior is tested before the UI is built.
- The first vertical slice is useful even before all live source adapters are connected.
