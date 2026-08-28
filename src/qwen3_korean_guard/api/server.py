from __future__ import annotations

from functools import lru_cache

from ..config import GuardConfig
from ..pipeline import KoreanDramaGuard


@lru_cache(maxsize=1)
def _guard() -> KoreanDramaGuard:
    cfg = GuardConfig()
    cfg.asr_enabled = False  # /prepare must stay lightweight; synthesis endpoint can be added with explicit runtime config.
    return KoreanDramaGuard(cfg)


def create_app():
    from fastapi import FastAPI
    from pydantic import BaseModel

    app = FastAPI(title="Qwen3-TTS Korean Drama Guard", version="1.0.0")

    class PrepareRequest(BaseModel):
        text: str

    @app.get("/health")
    def health():
        return {"ok": True, "version": "1.0.0"}

    @app.post("/prepare")
    def prepare(req: PrepareRequest):
        return _guard().prepare_text(req.text).to_dict()

    return app


app = create_app()
