from rlvr.verifiers import verify_final_line, weak_verifier
from student_tests.test_reward_regression import NEW_EXPLOIT
from submission.stretch.patched_verifier import patched_weak_verifier


def test_exploit_blocked_by_patch():
    text, answer = NEW_EXPLOIT["text"], NEW_EXPLOIT["answer"]
    assert weak_verifier(text, answer) == 1.0           # lỗ hổng
    assert patched_weak_verifier(text, answer) == 0.0   # đã vá: đọc ra -12 != 12
    assert patched_weak_verifier(text, "-12") == 1.0     # giá trị thật -12 được nhận đúng


def test_correct_answers_still_accepted():
    for text, answer in (("Tồn đầu 30, nhập 12, xuất 30.\nĐáp số: 12", "12"),
                         ("Đáp số: -12", "-12"),
                         ("Đáp số: 0", "0")):
        assert patched_weak_verifier(text, answer) == 1.0
        assert verify_final_line(text, answer, False) == 1.0
