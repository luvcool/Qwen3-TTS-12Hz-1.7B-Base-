import sys
import tempfile
import types
import unittest
from pathlib import Path

import numpy as np

from qwen3_korean_guard.generation.qwen_backend import QwenBaseBackend


class FakeModel:
    last_kwargs = None

    @classmethod
    def from_pretrained(cls, model_id, **kwargs):
        cls.last_kwargs = {"model_id": model_id, **kwargs}
        return cls()

    def generate_voice_clone(self, **kwargs):
        self.clone_kwargs = kwargs
        sr = 24000
        t = np.arange(sr // 2, dtype=np.float32) / sr
        return [0.05 * np.sin(2 * np.pi * 180 * t)], sr


class QwenBackendTests(unittest.TestCase):
    def test_official_base_call_shape_and_wav_write(self):
        fake_module = types.ModuleType("qwen_tts")
        fake_module.Qwen3TTSModel = FakeModel
        old = sys.modules.get("qwen_tts")
        sys.modules["qwen_tts"] = fake_module
        try:
            backend = QwenBaseBackend("local-model", device_map="cpu", dtype="float32")
            with tempfile.TemporaryDirectory() as td:
                out = backend.generate(
                    text="안녕하세요",
                    language="Korean",
                    ref_audio="ref.wav",
                    ref_text="참고 문장",
                    output_path=Path(td) / "out.wav",
                    seed=1234,
                )
                self.assertTrue(out.exists())
                self.assertEqual(FakeModel.last_kwargs["model_id"], "local-model")
                self.assertEqual(backend._model.clone_kwargs["language"], "Korean")
                self.assertEqual(backend._model.clone_kwargs["ref_text"], "참고 문장")
        finally:
            if old is None:
                sys.modules.pop("qwen_tts", None)
            else:
                sys.modules["qwen_tts"] = old


if __name__ == "__main__":
    unittest.main()
