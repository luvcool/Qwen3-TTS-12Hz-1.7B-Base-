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


class FakeCuda:
    @staticmethod
    def is_available():
        return False

    @staticmethod
    def manual_seed_all(_seed):
        return None


def make_fake_torch():
    module = types.ModuleType("torch")
    module.bfloat16 = object()
    module.float16 = object()
    module.float32 = object()
    module.cuda = FakeCuda()
    module.manual_seed = lambda _seed: None
    return module


class QwenBackendTests(unittest.TestCase):
    def test_official_base_call_shape_and_wav_write(self):
        fake_qwen = types.ModuleType("qwen_tts")
        fake_qwen.Qwen3TTSModel = FakeModel
        old_qwen = sys.modules.get("qwen_tts")
        old_torch = sys.modules.get("torch")
        sys.modules["qwen_tts"] = fake_qwen
        sys.modules["torch"] = make_fake_torch()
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
            if old_qwen is None:
                sys.modules.pop("qwen_tts", None)
            else:
                sys.modules["qwen_tts"] = old_qwen
            if old_torch is None:
                sys.modules.pop("torch", None)
            else:
                sys.modules["torch"] = old_torch


if __name__ == "__main__":
    unittest.main()
