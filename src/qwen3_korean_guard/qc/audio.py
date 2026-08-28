from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import soundfile as sf


@dataclass(slots=True)
class AudioMetrics:
    duration_sec: float
    rms: float
    peak: float
    clipping_ratio: float
    silence_ratio: float
    pitch_hz: float | None


def _pitch_autocorr(y: np.ndarray, sr: int) -> float | None:
    if y.size < int(sr * 0.08):
        return None
    y = y.astype(np.float64)
    y = y - np.mean(y)
    if np.max(np.abs(y)) < 1e-4:
        return None
    max_samples = min(y.size, sr * 3)
    y = y[:max_samples]
    corr = np.correlate(y, y, mode="full")[len(y)-1:]
    lo = max(1, int(sr / 400))
    hi = min(len(corr) - 1, int(sr / 70))
    if hi <= lo:
        return None
    lag = lo + int(np.argmax(corr[lo:hi]))
    return float(sr / lag) if lag > 0 else None


def analyze_audio(path: str) -> AudioMetrics:
    y, sr = sf.read(path, always_2d=False)
    if y.ndim > 1:
        y = np.mean(y, axis=1)
    y = np.asarray(y, dtype=np.float32)
    if y.size == 0:
        return AudioMetrics(0.0, 0.0, 0.0, 0.0, 1.0, None)
    abs_y = np.abs(y)
    rms = float(np.sqrt(np.mean(np.square(y))))
    peak = float(np.max(abs_y))
    clipping = float(np.mean(abs_y >= 0.999))
    # Frame-based silence using -42 dBFS-ish amplitude threshold.
    silence = float(np.mean(abs_y < 0.008))
    pitch = _pitch_autocorr(y, int(sr))
    return AudioMetrics(float(len(y) / sr), rms, peak, clipping, silence, pitch)


def audio_quality_score(m: AudioMetrics, max_clipping_ratio: float = 0.002) -> float:
    if m.duration_sec <= 0.05:
        return 0.0
    clipping_penalty = min(1.0, m.clipping_ratio / max(max_clipping_ratio, 1e-9))
    silence_penalty = max(0.0, min(1.0, (m.silence_ratio - 0.72) / 0.28))
    low_level_penalty = 1.0 if m.rms < 0.003 else 0.0
    return max(0.0, 1.0 - 0.55 * clipping_penalty - 0.30 * silence_penalty - 0.15 * low_level_penalty)
