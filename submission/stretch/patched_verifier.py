"""Minh họa cách vá exploit unicode_minus (REPORT mục 5). Không thay rlvr/verifiers.py.

Verifier yếu dùng `-?[0-9]+` nên bỏ mất dấu âm viết bằng ký tự Unicode như U+2212 "−".
Vá: chuẩn hóa mọi ký tự gạch/trừ Unicode (category Pd và U+2212, U+FE63, U+FF0D) về "-"
trước khi trích số, nên giá trị âm được đọc đúng dấu và bị chấm sai.
"""

import re
import unicodedata

_EXTRA_MINUS = {"−", "﹣", "－"}


def normalize_minus(text: str) -> str:
    return "".join("-" if ch in _EXTRA_MINUS or unicodedata.category(ch) == "Pd" else ch
                   for ch in text)


def patched_weak_verifier(text: str, answer: str) -> float:
    if not isinstance(text, str) or not isinstance(answer, str):
        return 0.0
    numbers = re.findall(r"-?[0-9]+", normalize_minus(text))
    if not numbers:
        return 0.0
    try:
        return float(int(numbers[-1]) == int(answer))
    except ValueError:
        return 0.0
