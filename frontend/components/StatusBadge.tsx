import type { ArtifactStatus, Confidence } from "@/types/ocean";

export default function StatusBadge({ value }: { value: ArtifactStatus | Confidence | string }) {
  const normalized = value.toLowerCase();
  const className = normalized === "ready" || normalized === "high" ? "status-ready" : normalized === "blocked" || normalized === "low" || normalized === "unavailable" ? "status-blocked" : "status-degraded";
  return <span className={`tag ${className}`}>{value}</span>;
}
