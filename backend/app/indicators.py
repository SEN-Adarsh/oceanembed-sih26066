"""Numerical indicators derived from temperature fields and profiles."""

import numpy as np


def temperature_anomaly(values: np.ndarray, climatology: np.ndarray) -> np.ndarray:
    data = np.asarray(values, dtype=float)
    baseline = np.asarray(climatology, dtype=float)
    if baseline.ndim == 1 and data.ndim >= 1 and baseline.shape[0] == data.shape[0]:
        baseline = baseline.reshape((baseline.shape[0],) + (1,) * (data.ndim - 1))
    return np.where(np.isfinite(data) & np.isfinite(baseline), data - baseline, np.nan)


def thermocline_depth(profile: np.ndarray, depths: np.ndarray) -> float:
    values = np.asarray(profile, dtype=float)
    depth_values = np.asarray(depths, dtype=float)
    valid = np.isfinite(values) & np.isfinite(depth_values)
    if valid.sum() < 2:
        return float("nan")
    indices = np.flatnonzero(valid)
    gradient = np.abs(np.diff(values[indices]) / np.diff(depth_values[indices]))
    return float(depth_values[indices[int(np.argmax(gradient))]])


def stratification_proxy(profile: np.ndarray, depths: np.ndarray) -> float:
    values = np.asarray(profile, dtype=float)
    depth_values = np.asarray(depths, dtype=float)
    if values.shape != depth_values.shape or not np.isfinite(values).all():
        return float("nan")
    span = depth_values[-1] - depth_values[0]
    return float((values[0] - values[-1]) / span) if span > 0 else float("nan")


def confidence_layer(valid: np.ndarray) -> str:
    mask = np.asarray(valid, dtype=bool)
    fraction = float(mask.mean()) if mask.size else 0.0
    if fraction >= 0.9:
        return "high"
    if fraction >= 0.5:
        return "medium"
    return "low"
