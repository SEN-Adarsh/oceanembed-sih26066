export type Confidence = "high" | "medium" | "low" | "unavailable";
export type ArtifactStatus = "ready" | "degraded" | "stale" | "blocked";

export interface Manifest {
  date: string;
  mode: "historical" | "operational";
  status: ArtifactStatus;
  source_status: string;
  operational: boolean;
  observation_date: string | null;
  processed_at: string | null;
  model_version: string;
  preprocessing_version: string;
  message: string | null;
  depths_m: number[];
  grid: Record<string, number>;
}

export interface StatusResponse {
  status: ArtifactStatus;
  source_status: string;
  operational: boolean;
  historical_replay_available: boolean;
  observation_date: string | null;
  processed_at: string | null;
  model_version: string;
  preprocessing_version: string;
  message: string;
}

export interface ReadinessChannel {
  channel: string;
  source: string;
  path: string | null;
  status: string;
  first_date?: string | null;
  latest_date: string | null;
  coverage: number;
  exists?: boolean;
}

export interface ReadinessResponse {
  target_date: string;
  status: "ready" | "blocked";
  can_run_full_model: boolean;
  blockers: string[];
  latest_common_dynamic_date: string | null;
  message: string;
  channels: Record<string, ReadinessChannel>;
  contract: string[];
}

export interface FieldResponse {
  date: string;
  mode: "historical" | "operational";
  field: string;
  depth: number;
  units: string;
  lat: number[];
  lon: number[];
  values: (number | null)[][];
  valid: boolean[][];
  confidence: Confidence;
  manifest: Manifest;
}

export interface ProfileResponse {
  date: string;
  mode: "historical" | "operational";
  lat: number;
  lon: number;
  requested_lat: number;
  requested_lon: number;
  depths_m: number[];
  temperature: (number | null)[];
  valid: boolean[];
  reference_temperature: (number | null)[] | null;
  reference_valid: boolean[] | null;
  profile_rmse_c: number | null;
  reference_source: string | null;
  units: string;
  confidence: Confidence;
  manifest: Manifest;
}

export interface IndicatorsResponse {
  date: string;
  mode: "historical" | "operational";
  status: ArtifactStatus;
  units: string;
  depths_m: number[];
  mean_temperature: (number | null)[];
  thermocline_depth_m: number | null;
  stratification_proxy: number | null;
  confidence: Confidence;
  valid_fraction_by_depth: number[];
  manifest: Manifest;
}

export interface EventSummary {
  id: string;
  name: string;
  mode: "historical";
  status: "ready";
  summary: Record<string, unknown>;
}

export interface EventDetail {
  id: string;
  mode: "historical";
  status: "ready";
  depth: number;
  lat: number[];
  lon: number[];
  snapshots: { date: string; prediction: (number | null)[][]; reference: (number | null)[][] }[];
  timeline: { date: string; day_of_year: number; prediction_mean_c: number | null; reference_mean_c: number | null; rmse_c: number | null }[];
}

export interface ValidationResponse {
  status: string;
  historical: boolean;
  operational: boolean;
  results: Record<string, any>;
}
