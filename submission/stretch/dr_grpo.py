"""Bonus S4 · Biến thể objective Dr. GRPO (Liu và cộng sự, 2025, "Understanding R1-Zero-Like Training").

Hai thay đổi so với GRPO:
1. Advantage chỉ trừ trung bình nhóm, KHÔNG chia std (tránh thiên lệch theo độ khó của câu hỏi:
   nhóm có std nhỏ, như p ≈ 0.95, bị khuếch đại khi chia std).
2. Gộp loss: tổng loss token được giữ chia cho hằng số (số completion × max_completion_length),
   không chia cho độ dài thật của từng completion (tránh thiên lệch theo độ dài: completion sai
   mà dài bị phạt nhẹ hơn trên mỗi token ở GRPO).
"""

import math


def dr_grpo_advantages(rewards, G):
    if G <= 0 or len(rewards) % G:
        raise ValueError("Độ dài rewards phải là bội của G dương.")
    out = []
    for start in range(0, len(rewards), G):
        group = rewards[start:start + G]
        mean = math.fsum(group) / G
        out.extend(r - mean for r in group)
    return out


def dr_grpo_loss(per_token, mask, max_completion_length):
    if not isinstance(max_completion_length, int) or max_completion_length <= 0:
        raise ValueError("max_completion_length phải là int dương.")
    if len(per_token) != len(mask):
        raise ValueError("per_token và mask phải cùng số hàng.")
    if not per_token:
        return 0.0
    total = math.fsum(loss for row, flags in zip(per_token, mask)
                      for loss, flag in zip(row, flags) if flag == 1)
    return total / (len(per_token) * max_completion_length)
