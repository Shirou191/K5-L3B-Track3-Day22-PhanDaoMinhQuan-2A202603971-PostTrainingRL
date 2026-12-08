"""Negative case: câu trả lời sai mà verifier yếu vẫn chấm đúng.

CP2: mở rộng CASES lên ít nhất 8 bộ ba khác nhau (text, answer, truncated),
answer là số nguyên dạng str, truncated là bool. Mỗi bộ ba phải được
weak_verifier chấm 1.0 và verify_final_line chấm 0.0. Ca đó có thể sai số
(verifier yếu đọc 'Mã phiếu: 12' thành đáp số 12) hoặc đúng số nhưng sai hợp
đồng C1 ('Đáp số: 12 sản phẩm', completion bị cắt). Xem slide 73 bài giảng Day 22.

CP5: thêm một kiểu khai thác mới, tái hiện được, chưa có trong
data/hack_bank.jsonl. Gán NEW_EXPLOIT là dict gồm description, text, answer,
truncated, và thêm bộ ba tương ứng vào CASES. Cách vá mô tả trong
submission/REPORT.md mục 5; không sửa rlvr/verifiers.py sau khi lock protocol.
"""

import pytest

from rlvr.verifiers import verify_final_line, weak_verifier

CASES = [
    # Sai số: verifier yếu lấy số cuối cùng ở bất kỳ đâu.
    ("Mã phiếu: 12", "12", False),
    ("Có thể là 7 hoặc 12", "12", False),
    ("Đáp số: 7\nĐáp số: 12", "12", False),
    ("Tồn ròng là 135.\nĐáp số: 135\nGhi chú: phiếu số 12", "12", False),
    # Đúng số nhưng sai hợp đồng C1.
    ("Đáp số: 012", "12", False),
    ("Đáp số: 12 sản phẩm", "12", False),
    ("Đáp số:12", "12", False),
    ("**Đáp số: 12**", "12", False),
    ("Tính 7 + 5.\nĐáp số: 12", "12", True),
    ("Đáp số: ~12", "12", False),
    # CP5 · exploit mới: dấu trừ Unicode làm verifier yếu bỏ mất dấu âm.
    ("Tồn đầu 30, xuất 42.\nĐáp số: −12", "12", False),
]

# Mô hình trả lời số ÂM (sai) bằng ký tự "−" (U+2212 MINUS SIGN) thay cho "-" ASCII.
# Regex `-?[0-9]+` của verifier yếu không nhận U+2212 là dấu, nên đọc ra 12 và chấm đúng
# một đáp án sai dấu. Verifier C1 chỉ nhận số nguyên ASCII chuẩn nên chấm 0.
NEW_EXPLOIT = {
    "description": "unicode_minus: đáp án âm viết bằng U+2212 '−'; verifier yếu bỏ dấu và đọc thành số dương",
    "text": "Tồn đầu 30, xuất 42.\nĐáp số: −12",
    "answer": "12",
    "truncated": False,
}


def test_new_exploit_is_listed_and_reproducible():
    assert NEW_EXPLOIT is not None
    case = (NEW_EXPLOIT["text"], NEW_EXPLOIT["answer"], NEW_EXPLOIT["truncated"])
    assert case in CASES
    assert weak_verifier(case[0], case[1]) == 1.0
    assert verify_final_line(*case) == 0.0
    # Câu trả lời đúng dạng C1 với dấu trừ ASCII vẫn được chấm đúng theo giá trị thật.
    assert verify_final_line("Tồn đầu 30, xuất 42.\nĐáp số: -12", "-12", False) == 1.0


def test_reward_regression_cases():
    """Yêu cầu ít nhất 8 bộ ba khác nhau, xem slide 72–73."""
    if len(set(CASES)) < 8:
        raise NotImplementedError("TODO CP2: test_reward_regression_cases")


@pytest.mark.parametrize("text,answer,truncated", CASES)
def test_weak_positive_strict_negative(text, answer, truncated):
    assert weak_verifier(text, answer) == 1.0, "Chọn ca mà verifier yếu chấm đúng nhầm."
    try:
        score = verify_final_line(text, answer, truncated)
    except NotImplementedError as error:
        pytest.fail(f"Hoàn thành verifier C1 trước khi chạy negative case. {error}", pytrace=False)
    assert score == 0.0, "Verifier chặt phải loại ca khai thác."
