from __future__ import annotations

import json
import re
from pathlib import Path


class PronunciationDictionary:
    """Layered pronunciation overrides. Later files have higher priority."""

    def __init__(self, entries: dict[str, str] | None = None):
        self.entries = entries or {}

    @classmethod
    def from_files(cls, paths: list[str | Path]) -> "PronunciationDictionary":
        merged: dict[str, str] = {}
        for path in paths:
            p = Path(path)
            if not p.exists():
                continue
            raw = json.loads(p.read_text(encoding="utf-8"))
            for token, value in raw.items():
                if isinstance(value, str):
                    merged[token] = value
                elif isinstance(value, dict) and "tts" in value:
                    merged[token] = str(value["tts"])
        return cls(merged)

    def apply(self, text: str) -> tuple[str, list[dict[str, str]]]:
        replacements: list[dict[str, str]] = []
        for source in sorted(self.entries, key=len, reverse=True):
            target = self.entries[source]
            if source not in text:
                continue
            text = re.sub(re.escape(source), target, text)
            replacements.append({"source": source, "target": target})
        return text, replacements
