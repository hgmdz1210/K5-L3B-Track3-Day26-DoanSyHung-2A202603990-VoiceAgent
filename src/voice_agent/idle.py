"""Xử lý im lặng (bonus D): hỏi lại trước, im tiếp thì chào và kết thúc phiên.

Thuần Python để test offline; ``bot.py`` nối nó với event ``on_user_turn_idle`` của
Pipecat (bật khi ``IDLE_TIMEOUT_SECS`` > 0).
"""

from __future__ import annotations

from enum import Enum


class IdleAction(Enum):
    PROMPT = "prompt"
    GOODBYE = "goodbye"


class IdlePolicy:
    def __init__(self, max_prompts: int = 1):
        self._max_prompts = max_prompts
        self._idle_count = 0

    def on_idle(self) -> IdleAction:
        self._idle_count += 1
        return IdleAction.PROMPT if self._idle_count <= self._max_prompts else IdleAction.GOODBYE

    def reset(self) -> None:
        """Người dùng vừa nói: lần im lặng sau lại bắt đầu từ câu hỏi lại."""
        self._idle_count = 0
