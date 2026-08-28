import unittest
from pathlib import Path

from qwen3_korean_guard.models import CandidateResult, QCResult
from qwen3_korean_guard.ranking import CandidateRanker


class RankingTests(unittest.TestCase):
    def test_choose_passing_candidate(self):
        ranker = CandidateRanker({"pronunciation": 0.5, "speaker": 0.0, "audio_quality": 0.5, "emotion": 0.0, "prosody": 0.0, "duration": 0.0})
        bad = CandidateResult(Path("bad.wav"), 1, QCResult(pronunciation=0.99, audio_quality=0.99, passed=False, tail_cut=True))
        good = CandidateResult(Path("good.wav"), 2, QCResult(pronunciation=0.90, audio_quality=0.90, passed=True))
        self.assertIs(ranker.choose([bad, good]), good)


if __name__ == "__main__":
    unittest.main()
