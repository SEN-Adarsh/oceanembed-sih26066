export default function MetricCard({ label, value, detail }: { label: string; value: string; detail?: string }) {
  return <div className="metric-card"><span className="metric-label">{label}</span><strong className="metric-value">{value}</strong>{detail && <div className="metric-detail">{detail}</div>}</div>;
}
