from __future__ import annotations


class KoreanG2P:
    def __init__(self, enabled: bool = True, descriptive: bool = False):
        self.enabled = enabled
        self.descriptive = descriptive
        self._g2p = None

    @property
    def available(self) -> bool:
        if not self.enabled:
            return False
        if self._g2p is not None:
            return True
        try:
            from g2pk import G2p
            self._g2p = G2p()
            return True
        except Exception:
            return False

    def convert(self, text: str) -> tuple[str, str | None]:
        if not self.enabled:
            return text, "g2p_disabled"
        if not self.available:
            return text, "g2pk_unavailable"
        try:
            return self._g2p(text, descriptive=self.descriptive), None
        except TypeError:
            return self._g2p(text), None
