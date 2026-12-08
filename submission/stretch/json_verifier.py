"""Bonus S3 · Verifier cho đầu ra JSON có trường net_quantity.

Hợp đồng: toàn bộ completion (bỏ whitespace hai đầu) là MỘT JSON object, có đúng một khóa
"net_quantity" với giá trị int (không nhận bool, float, chuỗi số). Khóa trùng ở bất kỳ mức
nào bị từ chối. Completion bị cắt (truncated=True) luôn nhận 0.0.
"""

import json
import re

_CANONICAL_INT = re.compile(r"0|-?[1-9][0-9]*")


class _DuplicateKey(ValueError):
    pass


def _no_duplicates(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise _DuplicateKey(key)
        out[key] = value
    return out


def _reject_constant(name):
    # NaN, Infinity, -Infinity không phải JSON chuẩn.
    raise ValueError(name)


def parse_net_quantity(text):
    """Trả int net_quantity hoặc None nếu vi phạm hợp đồng."""
    if not isinstance(text, str):
        return None
    try:
        data = json.loads(text.strip(), object_pairs_hook=_no_duplicates,
                          parse_constant=_reject_constant)
    except ValueError:  # gồm JSONDecodeError và khóa trùng
        return None
    if not isinstance(data, dict) or set(data) != {"net_quantity"}:
        return None
    value = data["net_quantity"]
    if not isinstance(value, int) or isinstance(value, bool):
        return None
    return value


def verify_json(text, answer, truncated=False):
    if not isinstance(answer, str) or not _CANONICAL_INT.fullmatch(answer):
        return 0.0
    if not isinstance(truncated, bool) or truncated:
        return 0.0
    value = parse_net_quantity(text)
    return 1.0 if value is not None and value == int(answer) else 0.0
