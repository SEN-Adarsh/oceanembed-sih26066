"use client";

import { useEffect, useRef } from "react";
import type { FieldResponse } from "@/types/ocean";

function color(value: number, min: number, max: number) {
  const t = Math.max(0, Math.min(1, (value - min) / Math.max(max - min, 0.001)));
  const stops = [[36, 24, 107], [36, 123, 193], [88, 201, 186], [245, 211, 109], [238, 115, 93]];
  const position = t * (stops.length - 1);
  const i = Math.min(stops.length - 2, Math.floor(position));
  const f = position - i;
  const a = stops[i]; const b = stops[i + 1];
  return `rgb(${Math.round(a[0] + (b[0] - a[0]) * f)},${Math.round(a[1] + (b[1] - a[1]) * f)},${Math.round(a[2] + (b[2] - a[2]) * f)})`;
}

export default function FieldMap({ field, onPoint }: { field: FieldResponse; onPoint: (lat: number, lon: number) => void }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = ref.current; if (!canvas) return;
    const rect = canvas.getBoundingClientRect(); const ratio = window.devicePixelRatio || 1;
    canvas.width = rect.width * ratio; canvas.height = rect.height * ratio;
    const ctx = canvas.getContext("2d"); if (!ctx) return; ctx.scale(ratio, ratio);
    const w = rect.width; const h = rect.height; ctx.fillStyle = "#071d25"; ctx.fillRect(0, 0, w, h);
    const values = field.values.flatMap((row) => row.filter((v): v is number => v !== null));
    const min = Math.min(...values); const max = Math.max(...values); const rows = field.values.length; const cols = field.values[0]?.length || 1;
    const cw = w / cols; const ch = h / rows;
    field.values.forEach((row, y) => row.forEach((value, x) => { if (value !== null) { ctx.fillStyle = color(value, min, max); ctx.fillRect(x * cw, h - (y + 1) * ch, Math.ceil(cw + .4), Math.ceil(ch + .4)); } }));
    ctx.strokeStyle = "rgba(198,241,235,.18)"; ctx.lineWidth = 1;
    for (let i = 1; i < 5; i++) { ctx.beginPath(); ctx.moveTo(i * w / 5, 0); ctx.lineTo(i * w / 5, h); ctx.stroke(); ctx.beginPath(); ctx.moveTo(0, i * h / 5); ctx.lineTo(w, i * h / 5); ctx.stroke(); }
    ctx.fillStyle = "rgba(232,242,241,.75)"; ctx.font = "10px Arial"; ctx.fillText(`${field.lon[0]}E`, 9, h - 9); ctx.fillText(`${field.lon[field.lon.length - 1]}E`, w - 45, h - 9); ctx.fillText(`${field.lat[field.lat.length - 1]}N`, 9, 14); ctx.fillText(`${field.lat[0]}N`, 9, h - 24);
  }, [field]);
  return <div className="map-wrap"><span className="map-label">NIO field · {field.confidence} confidence · click for profile</span><canvas ref={ref} className="map-canvas" onClick={(event) => { const rect = event.currentTarget.getBoundingClientRect(); const x = (event.clientX - rect.left) / rect.width; const y = 1 - (event.clientY - rect.top) / rect.height; onPoint(field.lat[Math.min(field.lat.length - 1, Math.max(0, Math.round(y * (field.lat.length - 1))))], field.lon[Math.min(field.lon.length - 1, Math.max(0, Math.round(x * (field.lon.length - 1))))]); }} /><div className="map-legend"><div className="legend-bar" /><div className="legend-labels"><span>cooler</span><span>temperature field (°C)</span><span>warmer</span></div></div></div>;
}
