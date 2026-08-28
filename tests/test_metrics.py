import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

from qwen3_korean_guard.qc.audio import analyze_audio, audio_quality_score
from qwen3_korean_guard.qc.text_metrics import cer, tail_match


class MetricsTests(unittest.TestCase):
    def test_text_metrics(self):
        self.assertEqual(cer("안녕하세요", "안녕하세요"), 0.0)
        self.assertTrue(tail_match("끝이야", "네가 또 죽으면 끝이야"))
        self.assertFalse(tail_match("끝이야", "네가 또 죽으면 끝"))

    def test_audio_metrics(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "tone.wav"
            sr = 24000
            t = np.arange(sr, dtype=np.float32) / sr
            y = 0.08 * np.sin(2 * np.pi * 180 * t)
            sf.write(p, y, sr)
            m = analyze_audio(str(p))
            self.assertGreater(m.duration_sec, 0.9)
            self.assertGreater(audio_quality_score(m), 0.7)
            self.assertIsNotNone(m.pitch_hz)


if __name__ == "__main__":
    unittest.main()
