from __future__ import annotations


class SpeechBrainSpeakerVerifier:
    """Optional ECAPA-TDNN verifier. Kept lazy because it is a heavy extra."""

    def __init__(self, source: str = "speechbrain/spkrec-ecapa-voxceleb", savedir: str | None = None):
        self.source = source
        self.savedir = savedir
        self._verifier = None

    def _load(self):
        if self._verifier is None:
            from speechbrain.inference.speaker import SpeakerRecognition
            kwargs = {"source": self.source}
            if self.savedir:
                kwargs["savedir"] = self.savedir
            self._verifier = SpeakerRecognition.from_hparams(**kwargs)
        return self._verifier

    def similarity(self, reference: str, candidate: str) -> float:
        verifier = self._load()
        score, _prediction = verifier.verify_files(reference, candidate)
        return float(score.squeeze().item())
