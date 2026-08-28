from __future__ import annotations

from pathlib import Path
from typing import Any


class QwenBaseBackend:
    """Thin lazy wrapper around official qwen-tts Base voice cloning API."""

    def __init__(self, model: str, device_map: str = "cuda:0", dtype: str = "bfloat16", attn: str = "auto"):
        self.model_id = model
        self.device_map = device_map
        self.dtype = dtype
        self.attn = attn
        self._model = None

    def _load(self):
        if self._model is not None:
            return self._model
        import torch
        from qwen_tts import Qwen3TTSModel

        dtype_map = {
            "bfloat16": torch.bfloat16,
            "bf16": torch.bfloat16,
            "float16": torch.float16,
            "fp16": torch.float16,
            "float32": torch.float32,
            "fp32": torch.float32,
        }
        kwargs: dict[str, Any] = {"device_map": self.device_map}
        if self.dtype.lower() != "auto":
            kwargs["dtype"] = dtype_map[self.dtype.lower()]
        if self.attn.lower() != "auto":
            kwargs["attn_implementation"] = self.attn
        self._model = Qwen3TTSModel.from_pretrained(self.model_id, **kwargs)
        return self._model

    def generate(
        self,
        *,
        text: str,
        language: str,
        ref_audio: str,
        ref_text: str,
        output_path: str | Path,
        seed: int,
        x_vector_only_mode: bool = False,
        generation_kwargs: dict[str, Any] | None = None,
    ) -> Path:
        import numpy as np
        import soundfile as sf
        import torch

        model = self._load()
        torch.manual_seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)
        np.random.seed(seed % (2**32 - 1))
        kwargs = generation_kwargs or {}
        wavs, sample_rate = model.generate_voice_clone(
            text=text,
            language=language,
            ref_audio=ref_audio,
            ref_text=ref_text,
            x_vector_only_mode=x_vector_only_mode,
            **kwargs,
        )
        if not wavs:
            raise RuntimeError("Qwen3-TTS returned no audio")
        out = Path(output_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(out), wavs[0], sample_rate)
        return out
