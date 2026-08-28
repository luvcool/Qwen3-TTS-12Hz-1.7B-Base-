from __future__ import annotations

from pathlib import Path
from typing import Protocol

from ..models import EmotionPlan, QCResult
from .audio import analyze_audio, audio_quality_score
from .text_metrics import cer, wer, tail_match


class ASRBackend(Protocol):
    def transcribe(self, audio_path: str) -> str: ...


class SpeakerBackend(Protocol):
    def similarity(self, reference: str, candidate: str) -> float: ...


class CandidateEvaluator:
    def __init__(self, *, asr: ASRBackend | None = None, speaker: SpeakerBackend | None = None,
                 min_pronunciation: float = 0.88, min_audio_quality: float = 0.70,
                 min_speaker_similarity: float = 0.72, max_clipping_ratio: float = 0.002,
                 require_asr_for_lock: bool = True):
        self.asr = asr
        self.speaker = speaker
        self.min_pronunciation = min_pronunciation
        self.min_audio_quality = min_audio_quality
        self.min_speaker_similarity = min_speaker_similarity
        self.max_clipping_ratio = max_clipping_ratio
        self.require_asr_for_lock = require_asr_for_lock

    def evaluate(self, *, audio_path: str | Path, expected_text: str, original_text: str,
                 emotion: EmotionPlan, reference_audio: str | None = None,
                 reference_intensity: float | None = None) -> QCResult:
        path = str(audio_path)
        metrics = analyze_audio(path)
        aq = audio_quality_score(metrics, self.max_clipping_ratio)
        failures: list[str] = []
        asr_text = None
        c = None
        w = None
        pronunciation = 0.5
        tail_cut = False

        if self.asr is not None:
            asr_text = self.asr.transcribe(path)
            c = cer(original_text, asr_text)
            w = wer(original_text, asr_text)
            pronunciation = max(0.0, 1.0 - c)
            tail_cut = not tail_match(original_text, asr_text)
            if pronunciation < self.min_pronunciation:
                failures.append("pronunciation")
            if tail_cut:
                failures.append("tail_cut")

        speaker_similarity = None
        if self.speaker is not None and reference_audio:
            speaker_similarity = self.speaker.similarity(reference_audio, path)
            if speaker_similarity < self.min_speaker_similarity:
                failures.append("speaker_drift")

        clipping = metrics.clipping_ratio > self.max_clipping_ratio
        if aq < self.min_audio_quality:
            failures.append("audio_quality")
        if clipping:
            failures.append("clipping")

        if reference_intensity is None:
            emotion_match = 0.65 if emotion.primary == "neutral" else 0.55
        else:
            emotion_match = max(0.0, 1.0 - abs(reference_intensity - emotion.intensity) / 0.7)
        if metrics.rms > 0.32 or (metrics.pitch_hz is not None and metrics.pitch_hz > 390):
            emotion_match *= 0.75
            failures.append("emotion_overdrive")

        prosody = 1.0
        if metrics.rms < 0.008:
            prosody -= 0.35
        if metrics.silence_ratio > 0.82:
            prosody -= 0.30
        if metrics.duration_sec < 0.25:
            prosody -= 0.35
        prosody = max(0.0, prosody)

        char_count = max(1, len(original_text.replace(" ", "")))
        expected_min = max(0.35, char_count / 10.0)
        expected_max = max(1.5, char_count / 1.8)
        duration_score = 1.0 if expected_min <= metrics.duration_sec <= expected_max else 0.55

        hard_failures = {"pronunciation", "tail_cut", "audio_quality", "clipping", "speaker_drift"}
        passed = not any(f in hard_failures for f in failures)
        if self.asr is None and self.require_asr_for_lock:
            failures.append("asr_unavailable")
            passed = False

        return QCResult(
            pronunciation=pronunciation,
            speaker_similarity=speaker_similarity,
            audio_quality=aq,
            emotion_match=emotion_match,
            prosody=prosody,
            duration=duration_score,
            cer=c,
            wer=w,
            asr_text=asr_text,
            tail_cut=tail_cut,
            clipping=clipping,
            silence_ratio=metrics.silence_ratio,
            passed=passed,
            failures=sorted(set(failures)),
            metrics={
                "duration_sec": round(metrics.duration_sec, 4),
                "rms": round(metrics.rms, 6),
                "peak": round(metrics.peak, 6),
                "clipping_ratio": round(metrics.clipping_ratio, 8),
                "pitch_hz": round(metrics.pitch_hz, 2) if metrics.pitch_hz else None,
            },
        )
