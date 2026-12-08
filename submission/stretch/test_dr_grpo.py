"""Ví dụ tính tay cho Dr. GRPO, đối chiếu với GRPO/DAPO của rlvr/objectives.py."""

import pytest

from rlvr.objectives import aggregate_loss, group_advantages
from submission.stretch.dr_grpo import dr_grpo_advantages, dr_grpo_loss


def test_advantage_hand_calc():
    # Nhóm [1, 0, 0, 0]: mean = 0.25 -> Dr. GRPO: [0.75, -0.25, -0.25, -0.25].
    assert dr_grpo_advantages([1, 0, 0, 0], 4) == [0.75, -0.25, -0.25, -0.25]
    # GRPO chia std mẫu = 0.5 -> [1.5, -0.5, -0.5, -0.5] (xấp xỉ, có eps = 1e-4).
    grpo, _ = group_advantages([1, 0, 0, 0], 4)
    assert grpo == pytest.approx([1.5, -0.5, -0.5, -0.5], abs=1e-3)


def test_advantage_not_amplified_for_easy_group():
    # Nhóm dễ 7/8 đúng: std mẫu ≈ 0.354 nên GRPO khuếch đại advantage của mẫu sai lên ≈ -2.47,
    # Dr. GRPO giữ đúng chênh lệch reward: -0.875.
    rewards = [1] * 7 + [0]
    assert dr_grpo_advantages(rewards, 8)[-1] == pytest.approx(-0.875)
    grpo, _ = group_advantages(rewards, 8)
    assert grpo[-1] == pytest.approx(-0.875 / (0.125 ** 0.5 + 1e-4))


def test_loss_hand_calc():
    # Completion ngắn (1 token, loss -1) và completion dài (3 token, loss 1 mỗi token).
    tokens, mask = [[-1], [1, 1, 1]], [[1], [1, 1, 1]]
    # GRPO: mean(-1, 1) = 0.0 ; DAPO: (−1 + 3) / 4 = 0.5 ;
    # Dr. GRPO với max_len = 4: (−1 + 3) / (2 × 4) = 0.25.
    assert aggregate_loss(tokens, mask, "grpo") == 0.0
    assert aggregate_loss(tokens, mask, "dapo") == 0.5
    assert dr_grpo_loss(tokens, mask, 4) == 0.25


def test_loss_masks_and_empty():
    assert dr_grpo_loss([[3, 5], []], [[1, 0], []], 2) == 0.75
    assert dr_grpo_loss([], [], 128) == 0.0
