from __future__ import annotations

from dataclasses import replace

from ..models import EmotionPlan

DEFAULT_LIMITS = {
    "neutral": 0.15,
    "joy": 0.75,
    "sadness": 0.75,
    "anger": 0.70,
    "fear": 0.70,
    "surprise": 0.75,
    "tenderness": 0.65,
    "longing": 0.70,
    "contempt": 0.60,
    "disgust": 0.60,
    "hurt": 0.72,
    "anxiety": 0.68,
    "determination": 0.70,
    "menace": 0.60,
    "crying": 0.65,
    "restrained_crying": 0.60,
}


class EmotionPlanner:
    def __init__(self, automatic_max: float = 0.70, max_scene_delta: float = 0.18):
        self.automatic_max = automatic_max
        self.max_scene_delta = max_scene_delta

    def clamp(self, plan: EmotionPlan, *, override: bool = False) -> EmotionPlan:
        if override:
            return replace(plan, intensity=max(0.0, min(1.0, plan.intensity)), control=max(0.0, min(1.0, plan.control)))
        limit = min(self.automatic_max, DEFAULT_LIMITS.get(plan.primary, self.automatic_max))
        intensity = max(0.0, min(limit, plan.intensity))
        control = max(0.0, min(1.0, plan.control))
        crying = max(0.0, min(DEFAULT_LIMITS["crying"], plan.crying))
        return replace(plan, intensity=intensity, control=control, crying=crying, shout=False if intensity < 0.72 else plan.shout)

    def guard_transition(self, previous: EmotionPlan | None, current: EmotionPlan) -> EmotionPlan:
        if previous is None:
            return current
        high = previous.intensity + self.max_scene_delta
        low = max(0.0, previous.intensity - self.max_scene_delta * 1.5)
        return replace(current, intensity=max(low, min(high, current.intensity)))
