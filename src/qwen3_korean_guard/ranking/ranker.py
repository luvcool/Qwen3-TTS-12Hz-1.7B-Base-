from __future__ import annotations

from ..models import CandidateResult


class CandidateRanker:
    def __init__(self, weights: dict[str, float]):
        self.weights = weights

    def score(self, candidate: CandidateResult) -> float:
        q = candidate.qc
        metrics = {
            "pronunciation": q.pronunciation,
            "speaker": q.speaker_similarity,
            "audio_quality": q.audio_quality,
            "emotion": q.emotion_match,
            "prosody": q.prosody,
            "duration": q.duration,
        }
        active = {k: v for k, v in metrics.items() if v is not None and self.weights.get(k, 0) > 0}
        denom = sum(self.weights[k] for k in active) or 1.0
        score = sum(float(active[k]) * self.weights[k] for k in active) / denom
        if q.tail_cut:
            score -= 0.20
        if q.clipping:
            score -= 0.15
        candidate.score = max(0.0, min(1.0, score))
        return candidate.score

    def choose(self, candidates: list[CandidateResult]) -> CandidateResult:
        if not candidates:
            raise ValueError("No candidates to rank")
        for candidate in candidates:
            self.score(candidate)
        passing = [c for c in candidates if c.qc.passed]
        return max(passing or candidates, key=lambda c: c.score)
