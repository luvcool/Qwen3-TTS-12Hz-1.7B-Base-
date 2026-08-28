from __future__ import annotations

import re


def _levenshtein(a: list[str], b: list[str]) -> int:
    if len(a) < len(b):
        a, b = b, a
    previous = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        current = [i]
        for j, cb in enumerate(b, 1):
            current.append(min(current[-1] + 1, previous[j] + 1, previous[j - 1] + (ca != cb)))
        previous = current
    return previous[-1]


def compact(text: str) -> str:
    return re.sub(r"[^0-9A-Za-z가-힣]+", "", text).lower()


def cer(expected: str, actual: str) -> float:
    a, b = list(compact(expected)), list(compact(actual))
    return _levenshtein(a, b) / max(1, len(a))


def wer(expected: str, actual: str) -> float:
    tokenize = lambda s: re.findall(r"[0-9A-Za-z가-힣]+", s.lower())
    a, b = tokenize(expected), tokenize(actual)
    return _levenshtein(a, b) / max(1, len(a))


def tail_match(expected: str, actual: str, chars: int = 2) -> bool:
    a, b = compact(expected), compact(actual)
    if not a:
        return True
    return a[-min(chars, len(a)):] in b[-max(6, chars):]
