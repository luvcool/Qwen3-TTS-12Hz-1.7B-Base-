import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

from qwen3_korean_guard.config import GuardConfig
from qwen3_korean_guard.models import EmotionPlan
from qwen3_korean_guard.pipeline import KoreanDramaGuard


class FakeBackend:
    def generate(self, *, output_path, seed, **kwargs):
        p = Path(output_path)
        p.parent.mkdir(parents=True, exist_ok=True)
        sr = 24000
        t = np.arange(sr, dtype=np.float32) / sr
        y = 0.07 * np.sin(2 * np.pi * (170 + seed % 20) * t)
        sf.write(p, y, sr)
        return p


class RetryASR:
    def transcribe(self, audio_path: str) -> str:
        if "retry_0" in audio_path:
            return "네가 또 죽으면 끝"
        return "네가 또 죽으면 끝이야"


class PipelineTests(unittest.TestCase):
    def test_retry_and_lock(self):
        cfg = GuardConfig(candidates=2, max_retries=1, asr_enabled=False, require_asr_for_lock=True, speaker_qc_enabled=False)
        guard = KoreanDramaGuard(cfg, backend=FakeBackend(), asr=RetryASR())
        with tempfile.TemporaryDirectory() as td:
            report = guard.synthesize(
                text="네가 또 죽으면 끝이야",
                ref_audio="unused.wav",
                ref_text="참고 음성",
                output_dir=td,
                emotion=EmotionPlan(primary="anger", intensity=0.5, control=0.8),
            )
            self.assertEqual(report["status"], "LOCKED")
            self.assertEqual(report["selected"]["retry_index"], 1)
            self.assertTrue(Path(td, "final.wav").exists())
            self.assertTrue(Path(td, "report.json").exists())


if __name__ == "__main__":
    unittest.main()
