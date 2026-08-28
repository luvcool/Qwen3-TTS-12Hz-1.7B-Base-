from __future__ import annotations

from .dictionary import PronunciationDictionary
from .g2p import KoreanG2P
from .normalizer import basic_normalize
from ..models import PreparedText


class KoreanTextPipeline:
    def __init__(self, dictionary: PronunciationDictionary | None = None, g2p: KoreanG2P | None = None, *, north_korean: bool = False):
        self.dictionary = dictionary or PronunciationDictionary()
        self.g2p = g2p or KoreanG2P(enabled=False)
        self.north_korean = north_korean

    def prepare(self, text: str) -> PreparedText:
        normalized = basic_normalize(text, north_korean=self.north_korean)
        tts_text, replacements = self.dictionary.apply(normalized)
        expected, warning = self.g2p.convert(tts_text)
        warnings = [warning] if warning else []
        return PreparedText(
            original_text=text,
            normalized_text=normalized,
            tts_text=tts_text,
            expected_pronunciation=expected,
            replacements=replacements,
            warnings=warnings,
        )
