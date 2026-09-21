"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { api } from "@/lib/api";
import type { EventDetail } from "@/types/ocean";

export default function EventPage({ params }: { params: { id: string } }) {
  const title = params.id.replace(/[-_]/g, " ").replace(/\b\w/g, (char) => char.toUpperCase());
  const [detail, setDetail] = useState<EventDetail | null>(null); const [error, setError] = useState("");
  useEffect(() => { api.event(params.id).then(setDetail).catch((reason: Error) => setError(reason.message)); }, [params.id]);
  return <div className="page"><Link className="tag" href="/events">← All events</Link><div className="eyebrow" style={{ marginTop: 45 }}>Event replay / {params.id}</div><h1>{title} through the subsurface lens.</h1><p className="lede">Retrospective case-study evidence from the verified product. This view does not claim an advance forecast.</p>{error && <div className="error-box">{error}</div>}{detail && <><div className="metric-grid section"><div className="metric-card"><span className="metric-label">Depth layer</span><strong className="metric-value">{detail.depth} m</strong></div><div className="metric-card"><span className="metric-label">Replay days</span><strong className="metric-value">{detail.timeline.length}</strong></div><div className="metric-card"><span className="metric-label">Start</span><strong className="metric-value">{detail.timeline[0]?.date}</strong></div><div className="metric-card"><span className="metric-label">End</span><strong className="metric-value">{detail.timeline.at(-1)?.date}</strong></div></div><section className="section panel"><div className="panel-title"><h2>Regional timeline at {detail.depth} m</h2><span className="tag">Prediction vs reference</span></div><div className="list">{detail.timeline.map((item) => <div className="list-row" key={item.date}><span>{item.date}</span><strong>{item.prediction_mean_c?.toFixed(2)}°C / {item.reference_mean_c?.toFixed(2)}°C <small style={{ color: "var(--muted)" }}> · RMSE {item.rmse_c?.toFixed(2)}°C</small></strong></div>)}</div></section></>}</div>;
}
