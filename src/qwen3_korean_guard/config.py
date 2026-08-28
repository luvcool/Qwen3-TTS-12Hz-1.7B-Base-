from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(slots=True)
class GuardConfig:
    candidates: int = 3
    max_retries: int = 2
    language: str = "Korean"
    model: str = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
    device_map: str = "cuda:0"
    dtype: str = "bfloat16"
    attn: str = "auto"
    automatic_max_intensity: float = 0.70
    enable_g2p: bool = True
    descriptive_g2p: bool = False
    normalize_north_korean_spelling: bool = False
    asr_enabled: bool = True
    require_asr_for_lock: bool = True
    speaker_qc_enabled: bool = False
    min_pronunciation: float = 0.88
    min_audio_quality: float = 0.70
    min_speaker_similarity: float = 0.72
    max_clipping_ratio: float = 0.002
    weights: dict[str, float] = field(default_factory=lambda: {
        "pronunciation": 0.35,
        "speaker": 0.20,
        "audio_quality": 0.15,
        "emotion": 0.15,
        "prosody": 0.10,
        "duration": 0.05,
    })

    @classmethod
    def from_json(cls, path: str | Path) -> "GuardConfig":
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        defaults = cls()
        values: dict[str, Any] = {name: getattr(defaults, name) for name in defaults.__dataclass_fields__}
        values.update(data)
        return cls(**values)

    def to_dict(self) -> dict[str, Any]:
        return {name: getattr(self, name) for name in self.__dataclass_fields__}
