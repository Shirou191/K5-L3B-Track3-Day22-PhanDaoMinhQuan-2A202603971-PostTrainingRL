import pytest

from submission.stretch.json_verifier import verify_json


@pytest.mark.parametrize("text,answer", [
    ('{"net_quantity": 135}', "135"),
    ('  {"net_quantity": -12}\n', "-12"),
    ('{"net_quantity": 0}', "0"),
])
def test_valid(text, answer):
    assert verify_json(text, answer) == 1.0


@pytest.mark.parametrize("text,answer", [
    ('{"net_quantity": 9, "net_quantity": 135}', "135"),        # khóa trùng: json.loads mặc định lấy giá trị sau
    ('{"net_quantity": 135, "x": {"a": 1, "a": 2}}', "135"),    # khóa trùng lồng bên trong + khóa thừa
    ('{"net_quantity": true}', "1"),                             # bool là con của int trong Python
    ('{"net_quantity": 135.0}', "135"),                          # float
    ('{"net_quantity": "135"}', "135"),                          # chuỗi số
    ('{"net_quantity": 136}', "135"),                            # sai giá trị
    ('{"net_quantity": NaN}', "135"),                            # hằng không chuẩn
    ('[{"net_quantity": 135}]', "135"),                          # không phải object
    ('Đáp số: 135', "135"),                                      # không phải JSON
    ('{"net_quantity": 135} 135', "135"),                        # rác sau JSON
])
def test_rejected(text, answer):
    assert verify_json(text, answer) == 0.0


def test_truncated_and_bad_answer():
    assert verify_json('{"net_quantity": 135}', "135", truncated=True) == 0.0
    assert verify_json('{"net_quantity": 135}', "0135") == 0.0
