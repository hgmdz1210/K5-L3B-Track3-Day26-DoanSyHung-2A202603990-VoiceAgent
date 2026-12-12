"""Đo latency mỗi lượt: từ lúc người dùng ngừng nói đến lúc bot bắt đầu nói (bonus C).

Module thuần Python, không import Pipecat, để test offline. Observer trong
``latency_observer.py`` gọi ``LatencyTracker``; lệnh ``voice-agent latency`` đọc kết quả
từ transcript JSONL bằng ``latencies_from_records`` rồi ``summarize``.
"""

from __future__ import annotations

import math
from collections.abc import Iterable

LATENCY_ROLE = "latency"


class LatencyTracker:
    """Ghép mỗi lần bot bắt đầu nói với lần người dùng ngừng nói gần nhất."""

    def __init__(self) -> None:
        self._pending_stop: float | None = None

    def user_stopped(self, ts: float) -> None:
        # Ngập ngừng rồi nói tiếp: lần ngừng sau ghi đè lần trước.
        self._pending_stop = ts

    def bot_started(self, ts: float) -> float | None:
        """Latency (giây) của lượt vừa xong, hoặc None nếu bot nói mà không có lượt chờ."""
        if self._pending_stop is None:
            return None
        latency = ts - self._pending_stop
        self._pending_stop = None
        return latency if latency >= 0 else None


def percentile(values: list[float], pct: float) -> float:
    """Nearest-rank: phần tử thứ ceil(pct/100 * n) của dãy đã sắp xếp."""
    ordered = sorted(values)
    rank = math.ceil(pct * len(ordered) / 100)
    return ordered[max(rank, 1) - 1]


def summarize(latencies: list[float]) -> dict[str, float]:
    if not latencies:
        raise ValueError("Không có số đo latency nào")
    return {
        "count": len(latencies),
        "mean": sum(latencies) / len(latencies),
        "p90": percentile(latencies, 90),
        "max": max(latencies),
    }


def latencies_from_records(records: Iterable[dict]) -> list[float]:
    return [float(r["latency_s"]) for r in records if r.get("role") == LATENCY_ROLE]
