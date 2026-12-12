"""Bonus D: xử lý im lặng — lần đầu hỏi lại, lần sau chào và kết thúc."""

from __future__ import annotations

from voice_agent.idle import IdleAction, IdlePolicy
from voice_agent.prompts import IDLE_GOODBYE, IDLE_PROMPT


def test_prompt_then_goodbye():
    p = IdlePolicy()
    assert [p.on_idle(), p.on_idle(), p.on_idle()] == [
        IdleAction.PROMPT,
        IdleAction.GOODBYE,
        IdleAction.GOODBYE,
    ]


def test_reset_after_user_speaks():
    # Người dùng trả lời sau câu hỏi lại: lần im lặng sau phải hỏi lại, không chào kết thúc.
    p = IdlePolicy()
    p.on_idle()
    p.reset()
    assert p.on_idle() is IdleAction.PROMPT


def test_idle_messages_cover_vietnamese():
    assert IDLE_PROMPT["vi"] and IDLE_GOODBYE["vi"]
