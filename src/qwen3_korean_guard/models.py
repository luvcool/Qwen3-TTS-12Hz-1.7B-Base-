from __future__ import annotations

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class PreparedText:
    original_text: str
    normalized_text: str
    tts_text: str
    expected_pronunciation: str
    replacements: list[dict[str, str]] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class EmotionPlan:
    primary: str = "neutral"
    secondary: str | None = None
    intensity: float = 0.0
    control: float = 0.8
    arousal: float | None = None
    valence: float | None = None
    crying: float = 0.0
    breathiness: float = 0.0
    shout: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class QCResult:
    pronunciation: float = 0.0
    speaker_similarity: float | None = None
    audio_quality: float = 0.0
    emotion_match: float = 0.0
    prosody: float = 0.0
    duration: float = 0.0
    cer: float | None = None
    wer: float | None = None
    asr_text: str | None = None
    tail_cut: bool = False
    clipping: bool = False
    silence_ratio: float | None = None
    passed: bool = False
    failures: list[str] = field(default_factory=list)
    metrics: dict[str, float | int | str | bool | None] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(slots=True)
class CandidateResult:
    path: Path
    seed: int
    qc: QCResult
    score: float = 0.0
    retry_index: int = 0
    reference_audio: str | None = None

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["path"] = str(self.path)
        return result
