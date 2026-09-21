# SIH26066: OceanEmbed

## Source Of Truth

This document records the supplied Smart India Hackathon 2026 problem statement for:

- Problem Statement ID: `26066`
- Title: `OceanEmbed - Satellite Embedding-Based Deep Learning Framework for Reconstruction of Subsurface Ocean Temperature from Surface Satellite Observations`
- Organization: Ministry of Earth Sciences, Indian National Centre for Ocean Information Services (INCOIS)
- Category: Software
- Theme: Disaster Management

The original statement supplied by the project team is the authoritative requirement baseline. Product and engineering decisions must remain aligned with it. Where this document distinguishes a requirement from an implementation choice, the problem statement takes precedence.

## Background

Subsurface ocean temperature is important for:

- Ocean circulation
- Upper-ocean heat content
- Stratification
- Climate variability
- Air-sea interaction
- Marine ecosystems
- Data assimilation
- Disaster-management applications

Direct subsurface measurements from Argo floats, moored buoys, gliders, ships, and other in-situ systems are valuable but spatially and temporally sparse. Satellite observations provide broad, frequent coverage of surface conditions. Surface SST, SSS, SSH/SLA, currents, and winds contain indirect signatures of subsurface structure through thermocline displacement, mesoscale eddies, vertical mixing, transport, and ocean-atmosphere coupling.

The problem calls for a satellite-embedding-based deep learning framework that can learn nonlinear relationships between surface observations and subsurface ocean structure.

## Required Scope

OceanEmbed shall reconstruct daily, depth-wise subsurface temperature from surface satellite observations over the North Indian Ocean:

- Latitude: `5°N to 30°N`
- Longitude: `45°E to 105°E`
- Spatial resolution: `0.25° × 0.25°`
- Temporal resolution: daily

The required standard depth levels are:

```text
0, 5, 10, 20, 30, 50, 75, 100, 125, 150, 200, 300, 500, 700, 1000 m
```

The expected demonstration region includes the Bay of Bengal and/or Arabian Sea.

## Functional Requirements

### 1. Multi-source preprocessing

The system shall provide an end-to-end preprocessing and harmonization pipeline for multi-source satellite, ocean, and validation datasets.

The pipeline shall standardize supported inputs to the project grid and daily temporal convention, including appropriate spatial interpolation, temporal interpolation, masking, quality control, normalization, and provenance.

### 2. Surface input variables

The proposed input variables are:

- Sea Surface Temperature (SST)
- Sea Surface Salinity (SSS)
- Sea Surface Height (SSH) and/or Sea Level Anomaly (SLA)
- Surface ocean currents (`U`, `V`)
- Surface winds (`U`, `V`)

The current project implementation also uses geophysical/static or temporal context channels where needed by the model:

- Absolute dynamic topography and geostrophic currents where available
- Bathymetry
- Land mask
- Sine/cosine day-of-year encoding

Any proxy, fallback, reanalysis, or substitute product must be documented with its source, resolution, units, temporal availability, preprocessing, and reason for use.

### 3. Satellite embedding engine

The system shall generate compact learned representations of the surface-observation state. Candidate architectures named by the statement include:

- CNN
- Vision Transformer
- Autoencoder
- Graph Neural Network
- Attention-based hybrid architecture

The current implementation uses an attention-based hybrid model:

- Per-pixel `1×1` convolutional trunk
- Compact learned feature representation
- Patch embedding
- Transformer encoder
- Spatial residual reconstruction head

### 4. Reconstruction model

The model shall map the satellite-derived surface state to temperature at all required standard depths. The current champion is `OceanEmbedHybrid`, producing 15 temperature fields at the required depths.

### 5. Evaluation and validation

The system shall report standard skill metrics, including:

- RMSE
- Bias
- Correlation
- Sample count or valid-cell count
- Skill as a function of depth

Evaluation shall distinguish:

- Training data
- Validation/model-selection data
- Held-out test data
- Independent in-situ validation data

The current chronological protocol is:

| Split | Years | Purpose |
|---|---:|---|
| Training | 2015–2022 | Fit model parameters |
| Validation | 2023 | Select checkpoint and compare variants |
| Held-out test | 2024 | Final model evaluation |
| Independent validation | 2024 Argo matchups | Pointwise external validation |

No held-out 2024 results may be used for training or model selection.

### 6. Demonstration and PoC

The solution shall demonstrate a working PoC over the North Indian Ocean, including the Bay of Bengal and/or Arabian Sea. The demonstration should make the reconstructed three-dimensional state understandable and useful for disaster-management stakeholders.

## Training And Validation Data

The problem statement recommends the following products. Exact product choice may vary when availability requires a documented substitute.

| Variable | Recommended product | Intended use |
|---|---|---|
| SST | OSTIA, `0.05°`, daily | Surface temperature input |
| SSS | SMAP/SMOS, approximately `0.125°`, daily | Surface salinity input |
| SSH/SLA | DUACS, `0.25°`, daily | Dynamic-height/subsurface-structure signal |
| Currents | Approximately `0.25°`, daily | Surface current input |
| Winds | ASCAT/CCMP or equivalent | Surface wind input |
| Target temperature | GLORYS global ocean reanalysis | Dense training and gridded evaluation target |
| In-situ validation | Gridded ARGO / INCOIS LAS | Independent validation |

The current project uses the following documented implementation products or fallbacks:

- OSTIA SST
- SMAP SSS
- DUACS SSH-derived fields
- GLOBCURRENT surface currents
- ERA5 10 m winds as a documented fallback for the recommended wind products
- ETOPO bathymetry
- GLORYS temperature at 15 standard depths
- Independent Argo profiles for point validation

GLORYS is a dense reference/training target and is not an inference-time input. Argo is not used as an inference-time input.

## Current Evidence Baseline

The current project has completed the following evidence against the requirements:

- Daily `0.25°` NIO grid with dimensions `101 × 241`
- 15 standard depths from the surface to `1000 m`
- 14-channel surface/context input tensor
- Chronological train/validation/test split
- `OceanEmbedHybrid` champion checkpoint
- Held-out 2024 full-field evaluation
- Independent 2024 Argo validation
- Baseline comparison and input ablations
- Regional case studies
- 2024 daily NetCDF product
- Local interactive demonstration

Current headline evidence:

- 2023 validation mean RMSE versus GLORYS: approximately `0.627°C`
- 2024 held-out mean RMSE versus GLORYS: approximately `0.663°C`
- Independent 2024 Argo validation: approximately `0.821°C` RMSE and `0.918` correlation over approximately `39,100` matchups
- SSH/SLA removal substantially reduces skill relative to the full input set, supporting the role of surface dynamic-height information

These metrics are evidence for the current PoC and must not be presented as a universal global SOTA claim.

## Product Interpretation For SIH

The product shall be an **OceanEmbed Disaster Intelligence Workbench** centered on the required reconstruction problem. It is not a generic ocean dashboard and is not initially an official warning or forecasting service.

The product should help a user answer:

> What is the current or selected-day subsurface temperature structure in the North Indian Ocean, where are the important anomalies or thermocline changes, how reliable is the estimate, and what evidence supports it?

The product surface should prioritize:

- Daily reconstructed temperature maps by depth
- Vertical temperature profiles
- Subsurface temperature anomalies
- Upper-ocean heat-content or heat-pool indicators derived from reconstructed temperature
- Thermocline and stratification indicators
- Spatial/temporal event replay for Bay of Bengal and Arabian Sea events
- Confidence, coverage, data freshness, and provenance
- Argo and GLORYS evaluation views
- Export of figures and machine-readable data

## Operational Data Requirement

The first operational pilot shall support real same-day upstream ingestion when the source products are available. It must not silently substitute stale or missing data.

Each displayed operational result shall expose:

- Observation date and processing timestamp
- Source product and version
- Input freshness per variable
- Spatial coverage and missing-data fraction
- Whether a value is reconstructed, unavailable, or delayed
- Model/checkpoint version
- Preprocessing and normalization version

If an upstream source is unavailable, the UI must show a clear degraded-data state. Historical verified products may remain available as a separate replay mode.

## Acceptance Criteria

The SIH-ready PoC should satisfy all of the following:

- A user can select a date, depth, and region in the NIO.
- The system displays a valid masked 2D reconstructed temperature field.
- The system displays a vertical temperature profile at a selected location.
- The system displays at least one derived disaster-relevant subsurface indicator.
- The system identifies data freshness, valid coverage, and confidence.
- The system provides an event replay using a documented historical event.
- The system exposes the training/validation/test split and independent Argo results.
- The system can export a selected result or report.
- The model output is reproducible from a versioned checkpoint and preprocessing contract.
- No official warning, forecast, or unsupported SOTA claim is made.

## Explicit Boundaries And Mitigation Strategy

The following are outside the initial committed scope and may be presented as future work or mitigation:

- 1–7 day forecasting
- Global or multi-basin production coverage
- Official cyclone, tsunami, or marine hazard warnings
- Replacing INCOIS operational systems
- Formal universal SOTA claims without identical-benchmark reproduction
- Dependence on unavailable NASA Earthdata credentials
- Inference-time use of Argo profiles

Potential future work includes lagged-input forecasting, multi-seed ensembles, EMA/SWA, thermocline-weighted fine-tuning, richer optical or biogeochemical inputs, higher-resolution products, physics-informed losses, and reproduction of published baselines on the same benchmark.

## Decision Rule

When choosing between features, prioritize in this order:

1. Compliance with the supplied SIH26066 reconstruction requirements
2. Scientific validity and transparent evaluation
3. Disaster-management usefulness within the NIO PoC scope
4. Reliable same-day data and provenance
5. Demonstrability and deployment simplicity
6. Generality, aesthetics, and optional expansion
