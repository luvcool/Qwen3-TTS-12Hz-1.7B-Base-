from __future__ import annotations

from pathlib import Path
from typing import Protocol


class GenerationBackend(Protocol):
    def generate(self, **kwargs) -> Path: ...


class CandidateGenerator:
    def __init__(self, backend: GenerationBackend):
        self.backend = backend

    def generate_many(
        self,
        *,
        text: str,
        language: str,
        ref_audio: str,
        ref_text: str,
        out_dir: str | Path,
        count: int = 3,
        retry_index: int = 0,
        seed_base: int = 3407,
        generation_kwargs: dict | None = None,
    ) -> list[tuple[Path, int]]:
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        results: list[tuple[Path, int]] = []
        for idx in range(count):
            seed = seed_base + retry_index * 1009 + idx * 97
            path = out / f"candidate_r{retry_index}_{idx + 1:02d}_s{seed}.wav"
            generated = self.backend.generate(
                text=text,
                language=language,
                ref_audio=ref_audio,
                ref_text=ref_text,
                output_path=path,
                seed=seed,
                generation_kwargs=generation_kwargs,
            )
            results.append((generated, seed))
        return results
