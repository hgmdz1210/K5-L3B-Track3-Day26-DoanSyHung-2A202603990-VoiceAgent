"""Bonus C: đo latency mỗi lượt (thuần Python, không cần Pipecat hay mạng)."""

from __future__ import annotations

import pytest

from voice_agent.latency import LatencyTracker, latencies_from_records, percentile, summarize


def test_tracker_measures_stop_to_bot_start():
    t = LatencyTracker()
    t.user_stopped(10.0)
    assert t.bot_started(10.8) == pytest.approx(0.8)
    assert t.bot_started(11.0) is None  # đã xoá trạng thái chờ


def test_bot_start_without_user_stop_is_ignored():
    # Câu chào lúc vừa kết nối: bot nói mà người dùng chưa nói gì.
    assert LatencyTracker().bot_started(5.0) is None


def test_latest_user_stop_wins():
    # Người dùng ngập ngừng: hai lần ngừng nói trước khi bot trả lời.
    t = LatencyTracker()
    t.user_stopped(1.0)
    t.user_stopped(3.0)
    assert t.bot_started(3.5) == pytest.approx(0.5)


def test_percentile_nearest_rank():
    assert percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], 90) == 9
    assert percentile([0.7], 90) == 0.7


def test_summarize():
    s = summarize([1.0, 2.0, 3.0])
    assert s == {"count": 3, "mean": pytest.approx(2.0), "p90": 3.0, "max": 3.0}
    with pytest.raises(ValueError):
        summarize([])


def test_latencies_from_records_skips_other_roles():
    rows = [
        {"role": "user", "text": "hi"},
        {"role": "latency", "text": "0.900", "latency_s": 0.9},
    ]
    assert latencies_from_records(rows) == [0.9]
