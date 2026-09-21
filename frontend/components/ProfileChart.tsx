"use client";

import { useEffect, useRef } from "react";
import type { ProfileResponse } from "@/types/ocean";

export default function ProfileChart({ profile }: { profile: ProfileResponse }) {
  const ref = useRef<HTMLCanvasElement>(null);
  useEffect(() => {
    const canvas = ref.current;
    if (!canvas) return;
    const rect = canvas.getBoundingClientRect();
    const ratio = window.devicePixelRatio || 1;
    canvas.width = rect.width * ratio;
    canvas.height = rect.height * ratio;
    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.scale(ratio, ratio);

    const w = rect.width;
    const h = rect.height;
    const margin = { top: 34, right: 20, bottom: 38, left: 58 };
    const plotW = w - margin.left - margin.right;
    const plotH = h - margin.top - margin.bottom;
    ctx.fillStyle = "#071d25";
    ctx.fillRect(0, 0, w, h);
    const prediction = profile.temperature
      .map((value, i) => value === null ? null : [value, profile.depths_m[i]] as const)
      .filter((point): point is readonly [number, number] => point !== null);
    const reference = (profile.reference_temperature ?? [])
      .map((value, i) => value === null ? null : [value, profile.depths_m[i]] as const)
      .filter((point): point is readonly [number, number] => point !== null);
    const all = [...prediction, ...reference];
    if (!all.length) return;
    const min = Math.floor(Math.min(...all.map((point) => point[0])) - 1);
    const max = Math.ceil(Math.max(...all.map((point) => point[0])) + 1);
    const maxDepth = 1000;
    const x = (value: number) => margin.left + ((value - min) / Math.max(max - min, 1)) * plotW;
    const y = (depth: number) => margin.top + (depth / maxDepth) * plotH;

    ctx.font = "10px Arial";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    ctx.strokeStyle = "rgba(141,190,183,.2)";
    ctx.fillStyle = "#8ca8a8";
    [0, 100, 200, 500, 700, 1000].forEach((depth) => {
      const position = y(depth);
      ctx.beginPath(); ctx.moveTo(margin.left, position); ctx.lineTo(w - margin.right, position); ctx.stroke();
      ctx.fillText(`${depth} m`, margin.left - 8, position);
    });
    ctx.textAlign = "center";
    ctx.textBaseline = "top";
    for (let value = min; value <= max; value += 2) {
      const position = x(value);
      ctx.beginPath(); ctx.moveTo(position, margin.top); ctx.lineTo(position, h - margin.bottom); ctx.stroke();
      ctx.fillText(`${value}°`, position, h - margin.bottom + 9);
    }
    ctx.strokeStyle = "rgba(232,242,241,.65)";
    ctx.strokeRect(margin.left, margin.top, plotW, plotH);
    ctx.fillStyle = "#e8f2f1";
    ctx.font = "11px Arial";
    ctx.textAlign = "center";
    ctx.fillText("Temperature (°C)", margin.left + plotW / 2, 10);
    ctx.save();
    ctx.translate(13, margin.top + plotH / 2);
    ctx.rotate(-Math.PI / 2);
    ctx.fillText("Depth (m)", 0, 0);
    ctx.restore();

    const draw = (points: readonly (readonly [number, number])[], stroke: string, dash: number[]) => {
      if (!points.length) return;
      ctx.strokeStyle = stroke; ctx.fillStyle = stroke; ctx.lineWidth = 2; ctx.setLineDash(dash); ctx.beginPath();
      points.forEach(([value, depth], i) => i ? ctx.lineTo(x(value), y(depth)) : ctx.moveTo(x(value), y(depth)));
      ctx.stroke(); ctx.setLineDash([]);
      points.forEach(([value, depth]) => { ctx.beginPath(); ctx.arc(x(value), y(depth), 3, 0, Math.PI * 2); ctx.fill(); });
    };
    draw(reference, "#f1b96b", [5, 3]);
    draw(prediction, "#78ded0", []);
    ctx.textAlign = "left"; ctx.textBaseline = "top"; ctx.font = "10px Arial";
    ctx.fillStyle = "#f1b96b"; ctx.fillText("GLORYS reference", margin.left + 8, margin.top + 8);
    ctx.fillStyle = "#78ded0"; ctx.fillText("OceanEmbed prediction", margin.left + 118, margin.top + 8);
  }, [profile]);
  return <canvas className="profile-chart" ref={ref} aria-label={`Temperature profile at ${profile.lat}N ${profile.lon}E`} />;
}
