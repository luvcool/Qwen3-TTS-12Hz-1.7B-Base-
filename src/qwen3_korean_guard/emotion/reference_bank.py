from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from ..models import EmotionPlan


@dataclass(slots=True)
class VoiceReference:
    path: str
    text: str
    emotion: str = "neutral"
    intensity: float = 0.0
    control: float = 0.8


class ReferenceBank:
    def __init__(self, references: list[VoiceReference] | None = None):
        self.references = references or []

    @classmethod
    def from_manifest(cls, path: str | Path) -> "ReferenceBank":
        manifest = Path(path)
        data = json.loads(manifest.read_text(encoding="utf-8"))
        base = manifest.parent
        refs = []
        for item in data.get("references", []):
            p = Path(item["path"])
            if not p.is_absolute():
                p = base / p
            refs.append(VoiceReference(
                path=str(p),
                text=item.get("text", ""),
                emotion=item.get("emotion", "neutral"),
                intensity=float(item.get("intensity", 0.0)),
                control=float(item.get("control", 0.8)),
            ))
        return cls(refs)

    def ranked(self, plan: EmotionPlan) -> list[VoiceReference]:
        same = [r for r in self.references if r.emotion == plan.primary]
        pool = same or [r for r in self.references if r.emotion == "neutral"] or self.references
        return sorted(pool, key=lambda r: abs(r.intensity - plan.intensity) + 0.25 * abs(r.control - plan.control))

    def select(self, plan: EmotionPlan) -> VoiceReference | None:
        ranked = self.ranked(plan)
        return ranked[0] if ranked else None

    def lower_intensity(self, plan: EmotionPlan) -> VoiceReference | None:
        ranked = [r for r in self.ranked(plan) if r.intensity <= plan.intensity]
        return min(ranked, key=lambda r: abs(r.intensity - plan.intensity * 0.75)) if ranked else self.select(plan)
