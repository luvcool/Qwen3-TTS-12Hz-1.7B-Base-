from __future__ import annotations

import json
import shutil
from dataclasses import asdict
from pathlib import Path

from .config import GuardConfig
from .emotion import EmotionPlanner, ReferenceBank, VoiceReference
from .generation import CandidateGenerator, QwenBaseBackend
from .models import CandidateResult, EmotionPlan
from .qc import CandidateEvaluator, FasterWhisperASR, SpeechBrainSpeakerVerifier
from .ranking import CandidateRanker
from .text import KoreanG2P, KoreanTextPipeline, PronunciationDictionary


class KoreanDramaGuard:
    def __init__(
        self,
        config: GuardConfig | None = None,
        *,
        dictionary_paths: list[str | Path] | None = None,
        reference_bank: ReferenceBank | None = None,
        backend=None,
        asr=None,
        speaker_verifier=None,
    ):
        self.config = config or GuardConfig()
        dictionary = PronunciationDictionary.from_files(dictionary_paths or [])
        g2p = KoreanG2P(self.config.enable_g2p, self.config.descriptive_g2p)
        self.text = KoreanTextPipeline(dictionary, g2p, north_korean=self.config.normalize_north_korean_spelling)
        self.emotion = EmotionPlanner(self.config.automatic_max_intensity)
        self.reference_bank = reference_bank or ReferenceBank()
        self.backend = backend or QwenBaseBackend(
            self.config.model, self.config.device_map, self.config.dtype, self.config.attn
        )
        self.generator = CandidateGenerator(self.backend)
        if asr is None and self.config.asr_enabled:
            asr = FasterWhisperASR()
        if speaker_verifier is None and self.config.speaker_qc_enabled:
            speaker_verifier = SpeechBrainSpeakerVerifier()
        self.evaluator = CandidateEvaluator(
            asr=asr,
            speaker=speaker_verifier,
            min_pronunciation=self.config.min_pronunciation,
            min_audio_quality=self.config.min_audio_quality,
            min_speaker_similarity=self.config.min_speaker_similarity,
            max_clipping_ratio=self.config.max_clipping_ratio,
            require_asr_for_lock=self.config.require_asr_for_lock,
        )
        self.ranker = CandidateRanker(self.config.weights)

    def prepare_text(self, text: str):
        return self.text.prepare(text)

    def _resolve_reference(
        self,
        plan: EmotionPlan,
        retry_index: int,
        failures: set[str],
        fallback_audio: str,
        fallback_text: str,
    ) -> VoiceReference:
        if not self.reference_bank.references:
            return VoiceReference(fallback_audio, fallback_text, plan.primary, plan.intensity, plan.control)
        if "emotion_overdrive" in failures:
            selected = self.reference_bank.lower_intensity(plan)
        else:
            ranked = self.reference_bank.ranked(plan)
            selected = ranked[min(retry_index, len(ranked) - 1)] if ranked else None
        return selected or VoiceReference(fallback_audio, fallback_text, plan.primary, plan.intensity, plan.control)

    @staticmethod
    def _retry_kwargs(failures: set[str]) -> dict:
        kwargs: dict = {}
        if "pronunciation" in failures or "tail_cut" in failures:
            kwargs.update({"temperature": 0.75, "top_p": 0.90})
        if "speaker_drift" in failures:
            kwargs.update({"temperature": 0.70, "top_p": 0.88})
        return kwargs

    def synthesize(
        self,
        *,
        text: str,
        ref_audio: str,
        ref_text: str,
        output_dir: str | Path,
        emotion: EmotionPlan | None = None,
        previous_emotion: EmotionPlan | None = None,
        emotion_override: bool = False,
    ) -> dict:
        prepared = self.prepare_text(text)
        plan = self.emotion.clamp(emotion or EmotionPlan(), override=emotion_override)
        plan = self.emotion.guard_transition(previous_emotion, plan)
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        all_candidates: list[CandidateResult] = []
        failures: set[str] = set()
        best: CandidateResult | None = None

        for retry in range(self.config.max_retries + 1):
            ref = self._resolve_reference(plan, retry, failures, ref_audio, ref_text)
            retry_dir = output_dir / "candidates" / f"retry_{retry}"
            generated = self.generator.generate_many(
                text=prepared.tts_text,
                language=self.config.language,
                ref_audio=ref.path,
                ref_text=ref.text,
                out_dir=retry_dir,
                count=self.config.candidates,
                retry_index=retry,
                generation_kwargs=self._retry_kwargs(failures),
            )
            round_candidates: list[CandidateResult] = []
            for path, seed in generated:
                qc = self.evaluator.evaluate(
                    audio_path=path,
                    expected_text=prepared.expected_pronunciation,
                    original_text=prepared.tts_text,
                    emotion=plan,
                    reference_audio=ref.path,
                    reference_intensity=ref.intensity,
                )
                candidate = CandidateResult(path=path, seed=seed, qc=qc, retry_index=retry, reference_audio=ref.path)
                self.ranker.score(candidate)
                round_candidates.append(candidate)
                all_candidates.append(candidate)
            best = self.ranker.choose(round_candidates)
            if best.qc.passed:
                break
            failures = set(best.qc.failures)

        if best is None:
            raise RuntimeError("No audio candidate was generated")

        final_path = output_dir / "final.wav"
        shutil.copy2(best.path, final_path)
        report = {
            "version": "1.0.0",
            "status": "LOCKED" if best.qc.passed else "BEST_EFFORT",
            "prepared_text": prepared.to_dict(),
            "emotion": plan.to_dict(),
            "qc_capabilities": {"asr": self.evaluator.asr is not None, "speaker": self.evaluator.speaker is not None},
            "selected": {**best.to_dict(), "path": str(final_path)},
            "candidates": [c.to_dict() for c in all_candidates],
        }
        (output_dir / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        return report
