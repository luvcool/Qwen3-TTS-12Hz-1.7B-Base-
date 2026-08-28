import json
import unittest
from contextlib import redirect_stdout
from io import StringIO

from qwen3_korean_guard.cli import build_parser, cmd_prepare


class CliTests(unittest.TestCase):
    def test_parser_prepare(self):
        parser = build_parser()
        ns = parser.parse_args(["prepare", "--text", "H3 모델 3개"] )
        self.assertEqual(ns.command, "prepare")


if __name__ == "__main__":
    unittest.main()
