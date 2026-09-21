import type {
  EventSummary,
  FieldResponse,
  IndicatorsResponse,
  ProfileResponse,
  StatusResponse,
  ValidationResponse,
} from "@/types/ocean";

const API_URL = (process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000").replace(/\/$/, "");

async function get<T>(path: string): Promise<T> {
  const response = await fetch(`${API_URL}${path}`, { cache: "no-store" });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `API request failed (${response.status})`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  status: () => get<StatusResponse>("/api/status/latest"),
  readiness: (date?: string) => get<import("@/types/ocean").ReadinessResponse>(`/api/readiness${date ? `?requested_date=${date}` : ""}`),
  dates: () => get<{ dates: string[]; mode: string }>("/api/dates"),
  field: (date: string, depth: number) =>
    get<FieldResponse>(`/api/fields/${date}?depth=${encodeURIComponent(depth)}&layer=temperature`),
  profile: (date: string, lat: number, lon: number) =>
    get<ProfileResponse>(`/api/profile/${date}?lat=${encodeURIComponent(lat)}&lon=${encodeURIComponent(lon)}`),
  indicators: (date: string) => get<IndicatorsResponse>(`/api/indicators/${date}`),
  events: () => get<{ events: EventSummary[]; mode: string }>("/api/events"),
  event: (id: string) => get<import("@/types/ocean").EventDetail>(`/api/events/${encodeURIComponent(id)}?depth=125`),
  validation: () => get<ValidationResponse>("/api/validation"),
};

export { API_URL };
