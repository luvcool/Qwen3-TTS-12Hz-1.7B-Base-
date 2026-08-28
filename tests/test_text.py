import unittest

from qwen3_korean_guard.text.normalizer import normalize_numbers, normalize_north_korean_spelling
from qwen3_korean_guard.text.dictionary import PronunciationDictionary
from qwen3_korean_guard.text.pipeline import KoreanTextPipeline
from qwen3_korean_guard.text.g2p import KoreanG2P


class TextTests(unittest.TestCase):
    def test_counter_numbers(self):
        self.assertEqual(normalize_numbers("3개와 3분"), "세 개와 삼 분")
        self.assertEqual(normalize_numbers("4명"), "네 명")
        self.assertEqual(normalize_numbers("3개가 남았다"), "세 개가 남았다")
        self.assertEqual(normalize_numbers("버전 3.14"), "버전 3.14")

    def test_north_korean_is_explicit(self):
        self.assertEqual(normalize_north_korean_spelling("녀자가 료리를 한다"), "여자가 요리를 한다")
        self.assertEqual(normalize_north_korean_spelling("뉴스와 뉴욕"), "뉴스와 뉴욕")

    def test_dictionary_longest_first(self):
        d = PronunciationDictionary({"Qwen3": "큐웬 쓰리", "Qwen3-TTS": "큐웬 쓰리 티티에스"})
        out, replacements = d.apply("Qwen3-TTS와 Qwen3")
        self.assertEqual(out, "큐웬 쓰리 티티에스와 큐웬 쓰리")
        self.assertEqual(len(replacements), 2)

    def test_pipeline_without_g2p_keeps_tts_as_expected(self):
        p = KoreanTextPipeline(PronunciationDictionary({"H3": "에이치 쓰리"}), KoreanG2P(enabled=False))
        r = p.prepare("H3 모델 3개")
        self.assertEqual(r.tts_text, "에이치 쓰리 모델 세 개")
        self.assertEqual(r.expected_pronunciation, r.tts_text)


if __name__ == "__main__":
    unittest.main()
