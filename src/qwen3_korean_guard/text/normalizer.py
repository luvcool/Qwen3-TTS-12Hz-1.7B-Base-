from __future__ import annotations

import re
import unicodedata

_COUNTER_NATIVE = {1: "한", 2: "두", 3: "세", 4: "네", 20: "스무"}
_NATIVE_COUNTERS = {"개", "명", "마리", "살", "시", "잔", "대", "권", "장", "번"}
_SINO_DIGITS = "영일이삼사오육칠팔구"
_SINO_UNITS = [(10000, "만"), (1000, "천"), (100, "백"), (10, "십")]


def sino_number(n: int) -> str:
    if n == 0:
        return "영"
    if n < 0:
        return "마이너스 " + sino_number(-n)
    if n >= 100000000:
        return str(n)
    parts: list[str] = []
    remainder = n
    for unit_value, unit_name in _SINO_UNITS:
        q, remainder = divmod(remainder, unit_value)
        if q:
            if unit_value == 10000:
                parts.append(("" if q == 1 else sino_number(q)) + unit_name)
            else:
                parts.append(("" if q == 1 else _SINO_DIGITS[q]) + unit_name)
    if remainder:
        parts.append(_SINO_DIGITS[remainder])
    return "".join(parts)


def native_counter_number(n: int) -> str:
    if n in _COUNTER_NATIVE:
        return _COUNTER_NATIVE[n]
    tens = {10: "열", 20: "스무", 30: "서른", 40: "마흔", 50: "쉰", 60: "예순", 70: "일흔", 80: "여든", 90: "아흔"}
    if n in tens:
        return tens[n]
    if 10 < n < 100:
        t = n // 10 * 10
        o = n % 10
        return tens[t] + (_COUNTER_NATIVE.get(o, {5:"다섯",6:"여섯",7:"일곱",8:"여덟",9:"아홉"}.get(o, "")))
    return sino_number(n)


def normalize_numbers(text: str) -> str:
    def replace_counter(match: re.Match[str]) -> str:
        n = int(match.group(1))
        counter = match.group(2)
        if counter in _NATIVE_COUNTERS and 1 <= n < 100:
            spoken = native_counter_number(n)
        else:
            spoken = sino_number(n)
        return f"{spoken} {counter}"

    text = re.sub(r"(?<!\d)(\d{1,4})\s*(개|명|마리|살|시|잔|대|권|장|번|분|초|월|년|층)(?![A-Za-z0-9])", replace_counter, text)

    def replace_standalone(match: re.Match[str]) -> str:
        return sino_number(int(match.group(0)))

    return re.sub(r"(?<![\w.])\d{1,8}(?![\w.])", replace_standalone, text)


_NORTH_KOREAN_WORDS = {
    "녀자": "여자", "량심": "양심", "료리": "요리", "리론": "이론", "리유": "이유",
    "력사": "역사", "련애": "연애", "령도": "영도", "례의": "예의", "로동": "노동",
    "로인": "노인", "륜리": "윤리", "률동": "율동", "류학": "유학", "룡궁": "용궁",
}


def normalize_north_korean_spelling(text: str) -> str:
    for source, target in _NORTH_KOREAN_WORDS.items():
        text = text.replace(source, target)
    return text


def basic_normalize(text: str, north_korean: bool = False) -> str:
    text = unicodedata.normalize("NFC", text)
    text = text.replace("…", "...")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\s*\n\s*", "\n", text).strip()
    text = normalize_numbers(text)
    if north_korean:
        text = normalize_north_korean_spelling(text)
    return text
