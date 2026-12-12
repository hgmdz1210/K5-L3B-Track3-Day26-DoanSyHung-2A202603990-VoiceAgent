"""Observer Pipecat ghi latency mỗi lượt vào transcript JSONL (bonus C).

Latency = từ lúc người dùng THẬT SỰ ngừng nói đến lúc bot bắt đầu phát âm thanh.

- Lúc ngừng nói lấy từ ``VADUserStoppedSpeakingFrame``: VAD chỉ xác nhận sau khi đã im
  lặng ``stop_secs`` giây, nên thời điểm ngừng nói = ``frame.timestamp - frame.stop_secs``.
  Vì vậy số đo gồm cả thời gian chờ VAD và smart-turn, và đổi ``VAD_STOP_SECS`` sẽ thấy ngay.
  (``UserStoppedSpeakingFrame`` chỉ phát khi lượt nói đã kết thúc, sẽ giấu phần chờ đó.)
- Lúc bot nói lấy từ ``BotStartedSpeakingFrame`` (transport output bắt đầu phát).
"""

from __future__ import annotations

import time
from collections.abc import Callable

from loguru import logger
from pipecat.frames.frames import BotStartedSpeakingFrame, VADUserStoppedSpeakingFrame
from pipecat.observers.base_observer import BaseObserver

from .latency import LATENCY_ROLE, LatencyTracker
from .transcript import TranscriptLogger


class LatencyObserver(BaseObserver):
    def __init__(self, transcript: TranscriptLogger, clock: Callable[[], float] = time.time):
        # Chỉ cần lần push đầu của mỗi frame; _seen chặn thêm trường hợp bị gọi lặp.
        super().__init__(observe_every_push=False)
        self._transcript = transcript
        self._clock = clock  # giờ hệ thống, cùng hệ với VADUserStoppedSpeakingFrame.timestamp
        self._tracker = LatencyTracker()
        self._seen: set[int] = set()

    async def on_push_frame(self, data) -> None:
        frame = data.frame
        if not isinstance(frame, VADUserStoppedSpeakingFrame | BotStartedSpeakingFrame):
            return
        if frame.id in self._seen:
            return
        self._seen.add(frame.id)

        if isinstance(frame, VADUserStoppedSpeakingFrame):
            self._tracker.user_stopped(frame.timestamp - frame.stop_secs)
            return
        latency = self._tracker.bot_started(self._clock())
        if latency is None:
            return
        logger.info("latency={:.3f}s", latency)
        self._transcript.write(LATENCY_ROLE, f"{latency:.3f}", latency_s=round(latency, 3))
